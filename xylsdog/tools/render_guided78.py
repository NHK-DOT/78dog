"""Render all five measured trajectories side by side at 25 fps."""
from pathlib import Path
from functools import lru_cache
import json, subprocess, argparse
import torch
import numpy as np
import mujoco as mj
from PIL import Image, ImageDraw, ImageFont


names=["独木桥","梅花桩","轮胎阵","限高架","高墙"]
reasons={"bad_orientation":"倾倒","base_ground_contact":"机身触地","base_too_low":"机身过低",
    "out_of_bounds":"越界","nan_detection":"数值异常","strict_off_board_death":"踏空",
    "time_out":"超时","goal_reached":"到达终点"}
W,H=640,360
FPS=25

@lru_cache(None)
def font(size,bold=False):
    filename="/usr/share/fonts/opentype/noto/NotoSansCJK-"+("Bold" if bold else "Regular")+".ttc"
    return ImageFont.truetype(filename,size,index=2)

def write(d,xy,s,size=20,c="#F4F7FA",bold=False,anchor="lm"):
    d.text(xy,s,font=font(size,bold),fill=c,anchor=anchor)

class Renderer:
    def __init__(self, prefix):
        model=mj.MjModel.from_binary_path(str(prefix.with_suffix(".mjb")))
        model.vis.global_.offwidth=W
        model.vis.global_.offheight=H
        model.vis.global_.fovy=44.
        model.vis.quality.offsamples=2
        model.stat.extent=4.
        model.vis.map.znear=.008
        model.vis.map.zfar=20.
        model.vis.headlight.ambient[:]=.53
        model.vis.headlight.diffuse[:]=.68
        model.vis.headlight.specular[:]=.17
        self.m=model
        self.d=mj.MjData(model)
        self.r=mj.Renderer(model,H,W,max_geom=max(10000,model.ngeom+100))
        self.cam=mj.MjvCamera()
        self.cam.type=mj.mjtCamera.mjCAMERA_FREE
        self.cam.distance=1.9
        self.cam.azimuth=67.
        self.cam.elevation=-22.
        self.opt=mj.MjvOption()
        self.opt.geomgroup[:]=0
        self.opt.geomgroup[:3]=1
        self.opt.sitegroup[:]=0

    def frame(self,q,origin):
        self.d.qpos[:]=q
        mj.mj_kinematics(self.m,self.d)
        mj.mj_camlight(self.m,self.d)
        mj.mj_fwdPosition(self.m,self.d)
        self.cam.lookat[:]=(q[0]+.22,.7*q[1]+.3*origin[1],origin[2]+.24)
        self.r.update_scene(self.d,camera=self.cam,scene_option=self.opt)
        return Image.fromarray(self.r.render())

def compose(views,k,info,rows,qs,origin,speed):
    pic=Image.new("RGB",(W*3,H*2),"#101B25")
    d=ImageDraw.Draw(pic)
    done=passed=0
    for i,row in enumerate(rows):
        x,y=(i%3)*W,(i//3)*H
        pic.paste(views[i],(x,y))
        end=k>=row["steps"]
        done+=end
        passed+=int(end and row["passed"])
        color=("#58E1B2" if row["passed"] else "#FFB36F") if end else "#7AD9FF"
        state=reasons[row["reason"]] if end else "测试中"
        pos=float(qs[k,i,0]-origin[i,0])
        d.rectangle((x,y,x+W-1,y+39),fill="#172634")
        d.rectangle((x,y+H-35,x+W-1,y+H-1),fill="#12202D")
        write(d,(x+18,y+18),f"0{i+1}   {names[i]}",22,bold=True)
        write(d,(x+W-18,y+18),state,20,color,True,"rm")
        write(d,(x+18,y+H-19),f"{min(k,row['steps'])/50:05.2f} s",18)
        write(d,(x+W-18,y+H-19),f"{pos:.2f} / {row['target']:.2f} m",18,anchor="rm")
        d.rectangle((x+112,y+H-22,x+462,y+H-17),fill="#384C5B")
        d.rectangle((x+112,y+H-22,x+112+int(350*np.clip(pos/row["target"],0,1)),y+H-17),fill=color)
        d.line((x+W-1,y,x+W-1,y+H),fill="#41576A",width=2)
    x,y=2*W,H
    label = "SUPERMIMIC + S45" if info.get("residual") else ("SUPERMIMIC" if info["kind"] == "student" else "RLMoE")
    write(d,(x+28,y+37),"78DOG    /    " + label,19,"#74DCC9",True)
    write(d,(x+28,y+88),"RC2027  五赛道仿真",34,bold=True)
    write(d,(x+28,y+143),f"第 {info['iteration']:,} 轮" if info["kind"] == "student" else "教师对照",30,"#FFFFFF",True)
    write(d,(x+W-28,y+143),f"通过 {passed} / 5",27,"#58E1B2" if passed else "#FFB36F",True,"rm")
    d.line((x+28,y+180,x+W-28,y+180),fill="#41576A",width=2)
    write(d,(x+28,y+213),f"固定起点   /   L{info['level']}   /   {info['speed']:.2f} m/s   /   延迟 2 拍",20,"#CBD9E4")
    write(d,(x+28,y+253),"每项限时 26 秒，结束后保留末帧",19,"#CBD9E4")
    write(d,(x+28,y+310),f"{speed}    ·    仿真时间 {k/50:.2f} s    ·    已结束 {done} / 5",21,"#7AD9FF",True)
    return pic

def encode(r,prefix):
    info=json.loads(prefix.with_suffix(".json").read_text())
    rows=info["tracks"]
    if len(rows) != 5:
        raise ValueError("Expected five RC2027 lanes")
    cache=torch.load(prefix.with_suffix(".pt"),map_location="cpu",weights_only=True)
    qs,origin=cache["qs"].numpy(),cache["origin"].numpy()
    frames=len(qs)
    assert max(row["steps"] for row in rows)+1==frames
    output=prefix.with_suffix(".mp4")
    tmp=prefix.with_suffix(".partial.mp4")
    proc=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{3*W}x{2*H}","-framerate",str(FPS),"-i","pipe:0","-an","-c:v","h264_nvenc","-gpu","0","-cq","19","-preset","p3","-pix_fmt","yuv420p","-movflags","+faststart",str(tmp)],stdin=subprocess.PIPE)
    try:
        modes=[("原速",2,1)]
        if frames<151:
            modes.append(("慢放 0.25×",1,2))
        for label,stride,repeat in modes:
            steps=list(range(0,frames,stride))
            if steps[-1]!=frames-1:
                steps.append(frames-1)
            prev=-1
            views=[None]*5
            for k in steps:
                for i,row in enumerate(rows):
                    if prev < row["steps"]:
                        views[i]=r.frame(qs[k,i],origin[i])
                pic=compose(views,k,info,rows,qs,origin,label)
                if k==0 and stride==2:
                    pic.save(prefix.with_suffix(".jpg"),quality=91)
                for _ in range(repeat+(12 if k==0 else 0)):
                    proc.stdin.write(pic.tobytes())
                prev=k
            for _ in range(15):
                proc.stdin.write(pic.tobytes())
        for _ in range(FPS):
            proc.stdin.write(pic.tobytes())
        pic.save(prefix.with_suffix(".end.jpg"),quality=91)
    finally:
        proc.stdin.close()
        code=proc.wait()
    if code:
        raise RuntimeError(f"ffmpeg exit {code}")
    probe=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",str(tmp)])
    stream=json.loads(probe)["streams"][0]
    if (stream["width"],stream["height"]) != (3*W,2*H) or int(stream["nb_frames"]) < 45:
        raise RuntimeError("Unexpected MP4 geometry or duration")
    tmp.replace(output)
    print("VERIFIED",output,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path)
    prefix = parser.parse_args().prefix
    renderer = Renderer(prefix)
    try:
        encode(renderer, prefix)
    finally:
        renderer.r.close()
