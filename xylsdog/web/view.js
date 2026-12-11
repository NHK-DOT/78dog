import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

export function makeView(canvas, bytes, config) {
  const renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: false});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.6));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x050506);
  scene.fog = new THREE.FogExp2(0x050506, .115);
  const camera = new THREE.PerspectiveCamera(36, 1, .035, 32);
  camera.up.set(0, 0, 1);
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minDistance = .70;
  controls.maxDistance = 4;
  controls.maxPolarAngle = Math.PI*.48;
  const origin = new THREE.Vector3();
  const framing = () => Math.max(1.2, 1.32*canvas.clientHeight/canvas.clientWidth);
  let lastFraming = framing();
  function resetCamera() {
    controls.target.copy(origin);
    camera.position.copy(origin).addScaledVector(new THREE.Vector3(.98, 1.02, .59), framing());
    controls.update();
  }
  const sky = new THREE.HemisphereLight(0xfffdf7, 0x839189, 2.3);
  const sun = new THREE.DirectionalLight(0xfff6e4, 2.8);
  sun.position.set(-3, 3, 4);
  scene.add(sky, sun);
  const tile = document.createElement('canvas');
  tile.width = tile.height = 128;
  const pen = tile.getContext('2d');
  pen.fillStyle = '#0b0c0e'; pen.fillRect(0,0,128,128);
  pen.fillStyle = '#34363a'; pen.fillRect(0,0,2,128); pen.fillRect(0,0,128,2);
  const texture = new THREE.CanvasTexture(tile);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(120,120);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = Math.min(8,renderer.capabilities.getMaxAnisotropy());
  const grid = new THREE.Mesh(new THREE.PlaneGeometry(24,24), new THREE.MeshBasicMaterial({map:texture}));
  scene.add(grid);
  const shadowCanvas = document.createElement('canvas');
  shadowCanvas.width = shadowCanvas.height = 96;
  const ctx = shadowCanvas.getContext('2d');
  const shade = ctx.createRadialGradient(48, 48, 6, 48, 48, 48);
  shade.addColorStop(0, 'rgba(35,44,39,.37)');
  shade.addColorStop(1, 'rgba(35,44,39,0)');
  ctx.fillStyle = shade; ctx.fillRect(0, 0, 96, 96);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(.78, 1.05),
    new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(shadowCanvas), transparent:true, depthWrite:false}));
  scene.add(shadow);

  let offset = 0;
  const models = config.layout.map(([body, n, count]) => {
    const xyz = new Int16Array(bytes, offset, 3*n);
    offset += xyz.byteLength;
    // Some vertex blocks end on a 2-byte boundary, so copy before constructing a Uint32 view.
    const faces = new Uint32Array(bytes.slice(offset, offset+count*4)); offset += faces.byteLength;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(Float32Array.from(xyz, x => x*.001), 3));
    geometry.setIndex(new THREE.BufferAttribute(faces, 1));
    geometry.computeVertexNormals();
    const wheel = config.wheel_bodies.includes(body);
    const color = wheel ? 0x36383b : body === config.chassis ? 0x777b80 : 0x96999d;
    const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({color, roughness:.7, metalness:.24}));
    scene.add(mesh);
    return [body, mesh];
  });
  let width = 0, height = 0;
  const delta = new THREE.Vector3(), follow = new THREE.Vector3();
  resetCamera();
  return {
    resetCamera,
    draw(robot) {
      if (width !== canvas.clientWidth || height !== canvas.clientHeight) {
        width = canvas.clientWidth; height = canvas.clientHeight;
        const nextFraming = framing();
        camera.position.sub(controls.target).multiplyScalar(nextFraming/lastFraming).add(controls.target);
        lastFraming = nextFraming;
        renderer.setSize(width, height, false);
        camera.aspect = width/height;
        camera.updateProjectionMatrix();
      }
      const pos = robot.d.xpos, quat = robot.d.xquat;
      for (const [body, mesh] of models) {
        mesh.position.fromArray(pos, 3*body);
        const q = 4*body;
        mesh.quaternion.set(quat[q+1],quat[q+2],quat[q+3],quat[q]);
      }
      const i = config.chassis*3;
      follow.set(pos[i],pos[i+1],width < 620 ? .27 : .21);
      delta.copy(follow).sub(origin);
      controls.target.add(delta); camera.position.add(delta); origin.copy(follow);
      shadow.position.set(pos[i],pos[i+1],.002);
      shadow.rotation.z = Math.atan2(-robot.d.xmat[config.chassis*9+1],robot.d.xmat[config.chassis*9+4]);
      shadow.material.opacity = Math.min(1,.38/Math.max(.38,pos[i+2]));
      grid.position.set(Math.round(pos[i]/.2)*.2,Math.round(pos[i+1]/.2)*.2,0);
      controls.update();
      renderer.render(scene,camera);
    }
  };
}
