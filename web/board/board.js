"use strict";
window.lucide?.createIcons();
const byId = id => document.getElementById(id);
const fmt = new Intl.NumberFormat("zh-CN");
const legNames = ["左前", "右前", "左后", "右后"];
const parts = ["髋关节", "大腿", "膝关节", "轮毂"];
const W = 280, H = 120;
let leg = 0, part = 3, mode = "height", state = null, grid = null, gridVersion = null, probe = null;
const raw = document.createElement("canvas");
raw.width = W; raw.height = H;
const palettes = {
  height: [[47,38,98],[51,103,147],[35,158,140],[133,199,94],[244,222,79]],
  lidar: [[230,240,244],[158,208,223],[89,170,197],[42,113,160],[17,64,108]],
  camera: [[250,239,219],[238,203,145],[230,157,83],[181,96,41],[113,51,31]]
};
function setText(id, value) { byId(id).textContent = value; }
function signed(n, digits) {
  if (!Number.isFinite(n)) return "—";
  const s = n.toFixed(digits);
  return s[0] === "-" || Number(s) === 0 ? s : "+" + s;
}
function mapValue(index) {
  const off = index * 12;
  return {z: grid.getFloat32(off, true), lidar: grid.getUint32(off + 4, true), camera: grid.getUint32(off + 8, true)};
}
function renderProbe() {
  if (!probe || !grid) { setText("probe", "网格坐标  —"); return; }
  const [x,y] = probe, cell = mapValue(y * W + x);
  const where = "x " + ((x + 0.5) * 0.05 - 7).toFixed(2) + " m · y " + ((y + 0.5) * 0.05 - 3).toFixed(2) + " m";
  setText("probe", where + (Number.isFinite(cell.z) ? "  |  高 " + cell.z.toFixed(3) + " m · 激光 " + cell.lidar + " · 深度 " + cell.camera : "  |  未观测"));
}
function renderMap() {
  const colors = palettes[mode];
  byId("gradient").style.background = "linear-gradient(to right," + colors.map(a=>"rgb("+a.join(",")+")").join(",") + ")";
  setText("legend-left", mode === "height" ? "0 m" : "1 次");
  setText("legend-right", mode === "height" ? "0.36 m+" : "1,000 次+ · 对数");
  const c = raw.getContext("2d"), pixels = c.createImageData(W,H);
  for (let i=0;i<W*H;i++) {
    let color = [228,233,229];
    if (grid) {
      const cell = mapValue(i);
      const v = mode === "height" ? cell.z : cell[mode];
      if (Number.isFinite(cell.z) && (mode === "height" || v > 0)) {
        const unit = mode === "height" ? v / 0.36 : Math.log10(v) / 3;
        const level = Math.min(1,Math.max(0,unit)) * (colors.length - 1);
        const a = Math.min(Math.floor(level), colors.length - 2), t = level - a;
        color = colors[a].map((n,j) => Math.round(n + (colors[a+1][j]-n)*t));
      }
    }
    const dest = ((H-1-Math.floor(i/W))*W+i%W)*4;
    pixels.data.set(color,dest); pixels.data[dest+3]=255;
  }
  c.putImageData(pixels,0,0);
  const ctx=byId("map-canvas").getContext("2d");
  ctx.imageSmoothingEnabled=false; ctx.drawImage(raw,0,0,560,240);
  const path=state?.path || [];
  ctx.beginPath();
  path.forEach(([x,y],i)=>{ const px=(x+7)*40, py=(3-y)*40; if(!i)ctx.moveTo(px,py); else ctx.lineTo(px,py); });
  ctx.strokeStyle="rgba(18,31,29,.7)";ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle="white";ctx.lineWidth=2;ctx.stroke();
  if(path.length){ const [x,y]=path[path.length-1];ctx.beginPath();ctx.arc((x+7)*40,(3-y)*40,3.5,0,2*Math.PI);ctx.fillStyle="white";ctx.fill();ctx.strokeStyle="#152b23";ctx.lineWidth=1;ctx.stroke(); }
  renderProbe();
}
byId("map-canvas").addEventListener("pointermove", e=>{
  const rect=e.currentTarget.getBoundingClientRect();
  probe=[Math.min(W-1,Math.max(0,Math.floor((e.clientX-rect.left)*W/rect.width))),
         Math.min(H-1,Math.max(0,H-1-Math.floor((e.clientY-rect.top)*H/rect.height)))];
  renderProbe();
});
byId("map-canvas").addEventListener("pointerleave", ()=>{probe=null;renderProbe();});
function drawCurve(rows) {
  const canvas=byId("curve"), scale=window.devicePixelRatio || 1;
  const width=canvas.clientWidth, height=canvas.clientHeight;
  canvas.width=Math.round(width*scale);canvas.height=Math.round(height*scale);
  const ctx=canvas.getContext("2d");ctx.scale(scale,scale);
  const x0=35,x1=width-39,y0=10,y1=height-18;
  ctx.font="10px monospace";ctx.textBaseline="middle";
  [y0,(y0+y1)/2,y1].forEach(y=>{ctx.beginPath();ctx.moveTo(x0,y);ctx.lineTo(x1,y);ctx.strokeStyle="#dee6df";ctx.stroke();});
  if(!rows?.length)return;
  [1,2].forEach((col,k)=>{
    const limit=Math.max(col === 1 ? 0.2 : 1, ...rows.map(row=>Math.abs(row[col])));
    ctx.strokeStyle=k?"#cf792c":"#007b6e";ctx.fillStyle=ctx.strokeStyle;
    ctx.textAlign=k?"left":"right";const labelX=k?x1+4:x0-3;
    ctx.fillText("+"+limit.toFixed(limit<10?1:0),labelX,y0);
    ctx.fillText("−"+limit.toFixed(limit<10?1:0),labelX,y1);
    ctx.beginPath();rows.forEach(([t,torque,rpm],i)=>{
      const x=x0+(20+t)/20*(x1-x0),y=(y1+y0)/2-(k?rpm:torque)/limit*(y1-y0)/2;
      if(i===0 || t-rows[i-1][0]>1)ctx.moveTo(x,y);else ctx.lineTo(x,y);
    });ctx.lineWidth=1.6;ctx.stroke();
  });
  ctx.fillStyle="#76847b";ctx.textAlign="left";ctx.fillText("−20 s",x0,height-5);
  ctx.textAlign="right";ctx.fillText("0 s",x1,height-5);
}
const body=byId("joint-rows");
parts.forEach((title,i)=>{
  const row=document.createElement("tr");
  row.innerHTML='<td><button type="button"></button></td><td>—</td><td>—</td>';
  row.querySelector("button").textContent=title;
  row.addEventListener("click",()=>{part=i;renderMotors();drawCurve([]);});
  body.append(row);
});
function renderMotors() {
  const motors=state?.motors;
  [...body.rows].forEach((row,i)=>{
    row.classList.toggle("selected",i===part);
    row.querySelector("button").setAttribute("aria-pressed",String(i===part));
    row.cells[1].textContent=signed(motors?.effort?.[leg*4+i],2);
    row.cells[2].textContent=signed(motors?.rpm?.[leg*4+i],1);
  });
  setText("curve-title",legNames[leg]+parts[part]);
}
for (const group of ["legs","map-modes"]) byId(group).addEventListener("click",e=>{
  const button=e.target.closest("button");if(!button)return;
  byId(group).querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b===button)));
  if(group==="legs"){leg=Number(button.dataset.leg);renderMotors();drawCurve([]);}
  else {mode=button.dataset.mode; renderMap();}
});
document.querySelectorAll(".expand").forEach(button=>button.addEventListener("click",()=>{
  if(document.fullscreenElement)document.exitFullscreen();else button.closest(".view").requestFullscreen();
}));
function updateNav(){
  const hash=location.hash || "#overview";
  document.querySelectorAll("nav a").forEach(a=>a.classList.toggle("active",a.getAttribute("href")===hash));
}
window.addEventListener("hashchange",updateNav);updateNav();
byId("download").addEventListener("click",()=>{
  if(!grid)return;
  const lines=["x_m,y_m,observed_top_z_m,lidar_hits,camera_hits"];
  for(let i=0;i<W*H;i++){
    const v=mapValue(i);
    if(Number.isFinite(v.z))lines.push([((i%W+.5)*.05-7).toFixed(3),((Math.floor(i/W)+.5)*.05-3).toFixed(3),v.z.toFixed(5),v.lidar,v.camera].join(","));
  }
  const url=URL.createObjectURL(new Blob([lines.join("\n")+"\n"],{type:"text/csv;charset=utf-8"}));
  const a=document.createElement("a");a.href=url;a.download="78dog-ramp-"+new Date().toISOString().replace(/[:.]/g,"-")+".csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
});
async function poll() {
  const queried=leg*4+part;
  try {
    const res=await fetch("/api/state?joint="+queried);if(!res.ok)throw Error();
    state=await res.json();
    byId("header-light").classList.toggle("on",state.live);
    setText("header-status",state.live?"数据在线":"等待更新");
    const s=state.status;
    if(Number.isFinite(s.sim_time)){
      const t=Math.floor(s.sim_time);
      setText("elapsed",String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0"));
      setText("pitch",signed(s.pitch,1));setText("lidar",fmt.format(s.lidar));setText("camera",fmt.format(s.camera));
      setText("phase",s.phase);
    }
    const m=state.map;
    if(typeof m.cells==="number"){
      setText("coverage",(100*m.cells/(W*H)).toFixed(1));setText("cells",fmt.format(m.cells));
      setText("sparse",fmt.format(m.sparse));setText("map-state",state.mapLive?"实时建图":"最后观测");
      if(m.seq!==gridVersion){
        const r=await fetch("/api/grid");if(r.ok){
          const buffer=await r.arrayBuffer();if(buffer.byteLength===W*H*12){
            grid=new DataView(buffer);gridVersion=m.seq;renderMap();byId("download").disabled=false;
          }
        }
      }
    }
    setText("motor-state",state.jointLive?"16 轴在线":"等待更新");
    renderMotors();if(queried===leg*4+part)drawCurve(state.history);
  } catch {
    byId("header-light").classList.remove("on");setText("header-status","连接中断");
    setText("map-state","最后观测");setText("motor-state","最后读数");gridVersion=null;
  } finally {setTimeout(poll,document.hidden?1400:480);}
}
function updateFrame(name) {
  const img=byId(name+"-frame"),container=img.parentNode;
  img.onload=()=>{container.classList.add("ready");setTimeout(next,document.hidden?1500:350);};
  img.onerror=()=>{container.classList.remove("ready");setTimeout(next,1200);};
  function next(){img.src="/frames/"+name+".jpg?t="+Date.now();}
  next();
}
renderMap();renderMotors();poll();updateFrame("mujoco");updateFrame("rviz");
