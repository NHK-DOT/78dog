"""Refine a searched gantry actor in the SuperMimic world model, then collect again."""

import argparse
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
from torch import nn
from agents.supermimic import TaskState, WorldModel
from gantry_clearance import Gantry
from train_gantry_clearance import features, targets


WIDTH = 47  # 41 physical terms, followed by world XYZ lower and upper extrema


class EnvelopeDynamics:
    spec = SimpleNamespace(delta_dim=WIDTH)
    model_input_dim = WIDTH+16

    def model_input(self,s,a):
        return torch.cat((s.physical,a),-1)

    def model_target(self,s,target):
        return target.physical-s.physical

    def integrate(self,s,a,delta):
        return s.physical+delta

    def advance(self,s,a,physical):
        return TaskState(physical,a,s.command,s.context)


class GantryActor(nn.Module):
    def __init__(self,initial,robot):
        super().__init__()
        self.register_buffer("prior",torch.as_tensor(initial,dtype=torch.float32))
        self.adjust=nn.Parameter(torch.zeros_like(self.prior))
        self.entry, self.exit = robot.entry, robot.exit
        self.ceiling, self.centre = robot.ceiling, robot.centre
        self.register_buffer("scale",torch.tensor([[0,0,0,0,0,0,.04,.025,.04],
                                                  [.001,.001,.001,.001,.001,.001,.04,.03,.04]]))

    def weights(self):
        return self.prior + self.scale*self.adjust.tanh()

    def forward(self,s):
        p=s.physical
        x,y,_,heading=p[:,:4].unbind(-1)
        near=torch.sigmoid(((p[:,44]-self.entry+1.8)/.18).clamp(-20,20))
        near=near*torch.sigmoid(((self.exit+.38-p[:,41])/.035).clamp(-25,25))
        blend=torch.stack((1-near,near),-1)
        weights=self.weights()
        hf,tf,kf,hr,tr,kr=(blend @ weights[:,:6]).clamp(-1.55,1.55).unbind(-1)
        q=torch.stack((hf,tf,kf,-hf,tf,kf,-hr,-tr,kr,hr,-tr,kr),-1)
        drive=((2.30-x)/.08).clamp(0.,1.)
        v=(blend @ weights[:,6])*drive*(1+weights[1,7]*(self.ceiling-p[:,46]).clamp_max(0.)).clamp(.03,1.)
        yaw=-weights[0,8]*(y-self.centre)-weights[1,8]*heading+weights[0,7]*near
        w=torch.stack((v-yaw,v+yaw,v-yaw,v+yaw),-1).clamp(-9,9)*drive[:,None]
        return torch.cat((q,w),-1)


def capture(r,w,poses,seed):
    rng=np.random.default_rng(seed)
    records=[]
    for offset,yaw,start in poses:
        r.reset_trial(offset,yaw,start)
        for i in range(1000):
            lo,hi=r.envelope(exact=True)
            pre=np.r_[r.physical(),lo,hi]
            q,wheel=targets(w,features(r,(lo,hi)))
            if i%8==0:
                noise=rng.normal(0,np.r_[np.full(12,.006),np.full(4,.06)])
            action=np.clip(np.r_[q,wheel]+noise, np.r_[np.full(12,-1.55),np.full(4,-9.)],
                           np.r_[np.full(12,1.55),np.full(4,9.)])
            r.drive_targets(action[:12],action[12:])
            after=np.r_[r.physical(),*r.envelope(exact=True)]
            records.append((pre,action,after))
            if after[12]>-.25 or abs(after[1]-r.centre)>.48 or np.any(r.data.warning.number):
                break
    return tuple(np.stack(v) for v in zip(*records))


def state(p):
    empty=p[:,:0]
    return TaskState(p,empty,empty,empty)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial",type=Path,required=True)
    parser.add_argument("--checkpoint",type=Path,required=True)
    args=parser.parse_args()
    torch.manual_seed(128)
    initial=torch.load(args.initial,weights_only=True,map_location="cpu")["weights"].numpy()
    r=Gantry()
    actor=GantryActor(initial,r).cuda()
    model=WorldModel(EnvelopeDynamics(),(128,128)).cuda()
    standing_angles=torch.as_tensor(r.stand-r.leg_targets,dtype=torch.float32,device="cuda")
    total=0
    poses=[(0.,0.,-.05),(0.,0.,-.30),(.012,-.012,-.28),(-.01,.012,-.18)]
    for epoch in range(2):
        w=actor.weights().detach().cpu().numpy()
        current,actions,next_=capture(r,w,poses,128+epoch)
        p,a,n=(torch.tensor(v,dtype=torch.float32,device="cuda") for v in (current,actions,next_))
        total+=len(p)
        model.requires_grad_(True)
        model.update_stats(state(p),a,state(n))
        net_opt=torch.optim.Adam(model.net.parameters(),lr=.001)
        inputs=model.input_norm(model.task.model_input(state(p),a))
        labels=model.output_norm(model.task.model_target(state(p),state(n)))
        for _ in range(650):
            ids=torch.randint(len(p),(128,),device="cuda")
            error=(model.net(inputs[ids])-labels[ids]).square().mean()
            net_opt.zero_grad(); error.backward(); net_opt.step()
        model.requires_grad_(False)
        opt=torch.optim.Adam(actor.parameters(),lr=.004)
        for _ in range(80):
            ids=torch.randint(len(p),(64,),device="cuda")
            start=p[ids]
            s=state(start)
            loss=start.new_tensor(0.)
            for step in range(8):
                s=model(s,actor(s))
                v=s.physical
                overlap=torch.sigmoid((v[:,44]-r.entry)*60)*torch.sigmoid((r.exit-v[:,41])*60)
                gap=(v[:,46]-r.ceiling+.008).clamp_min(0.)
                side=(v[:,45]-r.side_max+.008).clamp_min(0.)+(r.side_min-v[:,42]+.008).clamp_min(0.)
                outside=torch.sigmoid((v[:,41]-r.exit-.38)*45)
                standing=(v[:,13:25]-standing_angles).abs().mean(-1)
                motion=v[:,4:10].square().mean(-1)
                loss+=((50*gap+30*side)*overlap + 3*abs(v[:,1]-r.centre) -
                       2*(v[:,0]-start[:,0])*(1-outside) + outside*(standing+motion) +
                       2*(v[:,12]+.9).clamp_min(0)).mean()/8
            opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(actor.parameters(),.1);opt.step()
        print(f"CUDA round {epoch+1}: {len(p)} transitions, model MSE {error.item():.4f}",flush=True)
    weights=actor.weights().detach().cpu()
    assert torch.isfinite(weights).all()
    torch.save(dict(weights=weights,actor=actor.state_dict(),world_model=model.state_dict(),
                    transitions=total,horizon=8,model_updates=1300,actor_updates=160,
                    policy="gantry_envelope_sm_v2"),args.checkpoint)


if __name__=="__main__":
    main()
