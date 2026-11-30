import loadMujoco from '@mujoco/mujoco';
import wasmUrl from '@mujoco/mujoco/mujoco.wasm?url';
import {createElement, ArrowUp, ArrowDown, ArrowLeft, ArrowRight, ArrowUpFromLine, ChevronUp,
  ChevronDown, RotateCcw, RotateCw, RotateCcwSquare, Keyboard, Gamepad2, Focus, CircuitBoard,
  Github} from 'lucide/dist/esm/lucide/src/lucide.js';
import {Robot} from './simulation.js';
import {makeView} from './view.js';

const $ = id => document.getElementById(id);
for (const [name, icon] of Object.entries({'circuit-board':CircuitBoard, github:Github, keyboard:Keyboard, focus:Focus})) {
  document.querySelector(`[data-lucide="${name}"]`).replaceChildren(createElement(icon));
}
const sections = {
  move: [['KeyW','前进',ArrowUp],['KeyS','后退',ArrowDown],['KeyA','左移',ArrowLeft],['KeyD','右移',ArrowRight]],
  attitude: [['KeyQ','左转',RotateCcw],['KeyE','右转',RotateCw],['ArrowUp','抬头',ChevronUp],['ArrowDown','抬尾',ChevronDown]],
  actions: [['Space','跳跃',ArrowUpFromLine],['KeyR','重置',RotateCcwSquare]]
};
const keyboardGuide = [['W / S','前进 / 后退'],['A / D','左移 / 右移'],['← / → · Q / E','左转 / 右转'],['↑ / ↓','抬头 / 抬尾'],['空格','跳跃'],['R','重置']];
const padGuide = [['左摇杆','前后 / 横移'],['右摇杆','转向 / 俯仰'],['A','跳跃'],['Menu','重置']];
const keyboardKeys = new Set(), pointers = new Map(), buttons = new Map();
const keyAlias = {ArrowLeft:'KeyQ', ArrowRight:'KeyE'};
let robot, view, jump = false, reset = false, gamepad = false, previousA = false, previousMenu = false;
function showGuide(pad) {
  $('guideTitle').textContent = pad ? 'Xbox 手柄' : '键盘操作';
  $('inputIcon').replaceChildren(createElement(pad ? Gamepad2 : Keyboard));
  $('guide').replaceChildren(...(pad ? padGuide : keyboardGuide).flatMap(([key, action]) => {
    const dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = key; dd.textContent = action;
    return [dt,dd];
  }));
}
showGuide(false);
function action(code) {
  if (code === 'Space') jump = true;
  if (code === 'KeyR') reset = true;
}
for (const [group, entries] of Object.entries(sections)) {
  for (const [code,label,icon] of entries) {
    const button = document.createElement('button');
    button.type = 'button'; button.title = label; button.setAttribute('aria-label',label);
    button.append(createElement(icon),document.createTextNode(label));
    if (code === 'Space') button.className = 'jump';
    button.onpointerdown = e => {
      e.preventDefault(); button.setPointerCapture(e.pointerId); pointers.set(e.pointerId,code); action(code);
    };
    button.onlostpointercapture = button.onpointerup = button.onpointercancel = e => pointers.delete(e.pointerId);
    button.onclick = e => { if (!e.detail) action(code); };
    buttons.set(code,button); $(group).append(button);
  }
}
for (const event of ['keydown','keyup']) window.addEventListener(event, e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const code = keyAlias[e.code] || e.code;
  if (!buttons.has(code)) return;
  e.preventDefault();
  if (event === 'keyup') keyboardKeys.delete(e.code);
  else if (!e.repeat) { keyboardKeys.add(e.code); action(code); }
});
function release() {
  keyboardKeys.clear(); pointers.clear(); jump = reset = false;
}
window.addEventListener('blur',release);
document.addEventListener('visibilitychange',release);
$('camera').onclick = () => view?.resetCamera();
function command() {
  const held = new Set([...Array.from(keyboardKeys, k => keyAlias[k] || k), ...pointers.values()]);
  for (const [code,button] of buttons) button.classList.toggle('active',held.has(code));
  const axes = [held.has('KeyW')-held.has('KeyS'), held.has('KeyA')-held.has('KeyD'),
    held.has('KeyQ')-held.has('KeyE'), held.has('ArrowUp')-held.has('ArrowDown')];
  const pad = Array.from(navigator.getGamepads?.() || []).find(p => p?.mapping === 'standard');
  if (Boolean(pad) !== gamepad) { gamepad = Boolean(pad); showGuide(gamepad); }
  const a = !!pad?.buttons[0]?.pressed, menu = !!pad?.buttons[9]?.pressed;
  if (pad && document.hasFocus()) {
    for (const [i,j] of [1,0,2,3].entries()) {
      const value = pad.axes[j] || 0;
      axes[i] -= Math.sign(value)*Math.max(0,(Math.abs(value)-.16)/.84);
    }
    if (a && !previousA) jump = true;
    if (menu && !previousMenu) reset = true;
  }
  previousA = a; previousMenu = menu;
  return axes.map((v,i) => Math.max(-1,Math.min(1,v))*robot.c.full[i]);
}

async function fetchOK(url) {
  const res = await fetch(url);
  if (!res.ok) throw Error(`资源加载失败 (${res.status})`);
  return res;
}
async function asset(name) {
  const buffer = await (await fetchOK('./generated/'+name)).arrayBuffer();
  const signature = new Uint8Array(buffer,0,2);
  if (signature[0] !== 31 || signature[1] !== 139) return buffer;
  return new Response(new Blob([buffer]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

function measurements() {
  const {forward,left,yaw,pitch} = robot.motion();
  for (const [id,value,digits] of [['forward',forward,2],['left',left,2],['yaw',yaw*180/Math.PI,1],['pitch',pitch*180/Math.PI,1]]) {
    $(id).textContent = (Math.abs(value) < .5*10**-digits ? 0 : value).toFixed(digits);
  }
  $('state').textContent = robot.phase;
  $('clock').textContent = robot.d.time.toFixed(2)+' s';
  $('contact').textContent = robot.contactMask().toString(2).replaceAll('0','').length;
  $('notice').textContent = robot.d.time < robot.messageUntil ? robot.message : '';
}
async function start() {
  const [mj, config, bytes, cad] = await Promise.all([
    loadMujoco({locateFile: () => wasmUrl}), fetchOK('./generated/robot.json').then(r => r.json()),
    asset('robot.mjb.gz'), asset('cad.bin.gz')
  ]);
  mj.FS.writeFile('/robot.mjb',new Uint8Array(bytes),{canOwn:true});
  const files = new mj.MjVFS();
  const model = mj.MjModel.from_binary_path('/robot.mjb', files);
  files.delete(); mj.FS.unlink('/robot.mjb');
  robot = new Robot(mj,model,config);
  view = makeView($('scene'),cad,config);
  release(); $('lamp').classList.add('live');
  let last = performance.now(), credit = 0, readout = 0;
  function frame(now) {
    const target = command();
    if (reset) { robot.reset(); credit = 0; }
    else if (jump) robot.requestJump(target);
    jump = reset = false;
    credit += Math.min(.064, (now-last)/1000);
    last = now;
    while (credit >= config.dt) { robot.step(target); credit -= config.dt; }
    if (now >= readout) { measurements(); readout = now + 65; }
    view.draw(robot);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
start().catch(err => {
  console.error(err);
  $('state').textContent = '加载失败';
  $('notice').textContent = err.message + ' · 请刷新重试';
});
