"""Fit and refine a continuous, geometry-conditioned policy in 78dog MuJoCo."""

import argparse
import csv
import multiprocessing as mp
from pathlib import Path
import numpy as np
import torch

from gantry_clearance import Gantry, Passage


# Each row predicts absolute joint targets and forward wheel speed at one
# geometry feature. Fitting is in physical units. Mirrored left/right legs
# share parameters; front and rear hips and knees can learn different values.
def features(robot, bounds):
    lo, hi = bounds
    # Smooth receptive fields around the frame and the stopping location.
    # Distances are observed in the map frame. No timer or phase latch.
    approach = np.clip((hi[0] - robot.entry + 1.8) / .18, -20, 20)
    # Keep space behind the tail for backwards motion during standing recovery.
    recovery = np.clip((robot.exit + .38 - lo[0]) / .035, -25, 25)
    close = (1/(1+np.exp(-approach))) * (1/(1+np.exp(-recovery)))
    drive = np.clip((2.30-robot.data.qpos[0])/.08, 0., 1.)
    return np.array([1-close, close, drive, robot.ceiling-hi[2],
                     robot.data.qpos[1]-robot.centre, robot.physical()[3]], dtype=float)


def targets(weights, obs):
    q = (weights[:,:6].T @ obs[:2]).clip(-1.55,1.55)
    hf,tf,kf,hr,tr,kr = q
    joints=np.array([hf,tf,kf,-hf,tf,kf,-hr,-tr,kr,hr,-tr,kr])
    speed=(weights[:,6] @ obs[:2])*obs[2]
    # Continuous velocity feedback. Learn how much forward travel is
    # appropriate while high and how strongly to correct yaw and lateral drift.
    speed*=np.clip(1+weights[1,7]*min(0.,obs[3]), .03, 1.)
    turn=-weights[0,8]*obs[4]-weights[1,8]*obs[5]+weights[0,7]*obs[1]
    wheels=np.clip(speed+np.array([-1,1,-1,1])*turn,-9,9)*obs[2]
    return joints,wheels


def rollout(robot, weights, offset, yaw, start_x, *, audit=False, seconds=23):
    robot.reset_trial(offset,yaw,start_x)
    evidence=Passage(robot)
    cost=0.
    for i in range(round(seconds/.02)):
        bounds=robot.envelope(exact=True)
        obs=features(robot,bounds)
        q,w=targets(weights,obs)
        robot.drive_targets(q,w,evidence if audit else None)
        if not audit:
            evidence(robot)
        p=robot.physical()
        near=bounds[1][0]>robot.entry-.12 and bounds[0][0]<robot.exit+.02
        cost+=.02*(max(0.,bounds[1][2]-robot.ceiling+.005)*35*near+
                   4*abs(obs[4])+2*abs(obs[5])+4*max(0.,-.93-p[12]))
        if evidence.rest*(.002 if audit else .02)>=1.0 or p[12]>-.25 or abs(obs[4])>.48 or np.any(robot.data.warning.number):
            break
    result=evidence.result(robot)
    if not audit:
        result["rest_s"]=round(evidence.rest*.02,4)
        result["passed"]=int(result["clear_exit"] and evidence.rest >= 50)
    score=(6*min(robot.data.qpos[0],2.65)-cost + 4*(evidence.exit_t is not None)
           + 3*min(result["rest_s"],1) + 8*result["passed"]
           - .05*evidence.hit_steps*(.1 if audit else 1)
           - 30*max(0.,-evidence.min_gap) - 25*max(0.,-evidence.min_side))
    score += 15 * result["clear_exit"] - 80 * max(0., .008 - evidence.min_gap)
    if evidence.exit_t is not None:
        score -= 3 * np.max(abs(robot.data.qpos[robot.leg_positions] - robot.stand))
    return score,result


def worker_return(job):
    candidate,offset,yaw,start=job
    return rollout(_worker_robot,candidate,offset,yaw,start)[0]


def train(robot, args):
    global _worker_robot
    _worker_robot=robot
    rng=np.random.default_rng(args.seed)
    mean=np.array([[0,.75,-1.5,0,.75,1.5,-.5,-.5,12.],
                   [.25,1.48,-.38,.42,1.48,-.08,4.2,4.,12.]])
    scale=np.array([[0,0,0,0,0,0,.55,.8,3.],
                    [.07,.025,.045,.065,.025,.045,.65,1.,1.]])
    if args.resume:
        mean=torch.load(args.resume,weights_only=True,map_location="cpu")["weights"].numpy()
        scale*=.42
    best_score=-np.inf
    pool=mp.get_context("fork").Pool(args.workers)
    for generation in range(args.generations):
        candidates=mean+scale*rng.normal(size=(args.population,*mean.shape))
        candidates[0]=mean
        if generation:
            candidates[1]=best
        starts=((0.,0.,-.30),) if not args.robust else ((0.,0.,-.30),(.025,-.03,-.31),(-.022,.026,-.27))
        jobs=[(candidate,*pose) for candidate in candidates for pose in starts]
        returns=np.reshape(pool.map(worker_return,jobs),(-1,len(starts)))
        scores=.70*returns.mean(1)+.30*returns.min(1)
        ranked=np.argsort(scores)[::-1]
        elite=candidates[ranked[:max(2,args.population//4)]]
        mean=.2*mean+.8*elite.mean(0)
        scale=np.maximum(scale*.68,elite.std(0))
        if scores[ranked[0]]>best_score:
            best=candidates[ranked[0]].copy()
            best_score=scores[ranked[0]]
        print(f"generation {generation+1}, best real-simulation return {best_score:.3f}",flush=True)
    pool.close()
    pool.join()
    torch.save(dict(weights=torch.tensor(best),seed=args.seed,training_returns=float(best_score),
                    policy="gantry_envelope_v1",population=args.population,generations=args.generations),args.checkpoint)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("train","evaluate"))
    parser.add_argument("--checkpoint",type=Path,required=True)
    parser.add_argument("--csv",type=Path)
    parser.add_argument("--seed",type=int,default=126)
    parser.add_argument("--population",type=int,default=8)
    parser.add_argument("--generations",type=int,default=4)
    parser.add_argument("--workers",type=int,default=5)
    parser.add_argument("--resume",type=Path)
    parser.add_argument("--robust",action="store_true")
    args=parser.parse_args()
    r=Gantry()
    if args.mode=="train":
        train(r,args)
        return
    if args.csv is None:
        parser.error("evaluate requires --csv")
    weights=torch.load(args.checkpoint,weights_only=True,map_location="cpu")["weights"].numpy()
    with args.csv.open("w",newline="") as stream:
        writer=None
        for offset,yaw,start in ((0.,0.,-.30),(-.015,.02,-.30),(.015,-.02,-.30),
                                 (-.03,.035,-.35),(.03,-.035,-.35),(0.,0.,-.05)):
            _,row=rollout(r,weights,offset,yaw,start,audit=True)
            row.update(offset_m=offset,yaw_rad=yaw,start_x_m=start)
            if writer is None:
                writer=csv.DictWriter(stream,fieldnames=row,lineterminator="\n")
                writer.writeheader()
            writer.writerow(row);stream.flush()
            print(row,flush=True)


if __name__=="__main__":
    main()
