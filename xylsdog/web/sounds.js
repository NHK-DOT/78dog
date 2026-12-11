import jumpUrl from './audio/wilhelm.mp3?url';
import resetUrl from './audio/okay.mp3?url';

// Browsers allow the audio context to start after a keyboard or pointer gesture.
export function actionSounds() {
  let context, samples, playing, sequence = 0;
  let enabled = true;
  function unlock() {
    if (!enabled || !window.AudioContext) return;
    context ??= new AudioContext();
    if (context.state === 'suspended') context.resume().catch(() => {});
    if (!samples) {
      samples = Object.fromEntries(Object.entries({jump: jumpUrl, reset: resetUrl}).map(([name, url]) =>
        [name, fetch(url).then(r => r.arrayBuffer()).then(b => context.decodeAudioData(b)).catch(() => null)]));
    }
  }
  window.addEventListener('pointerdown', unlock, {capture:true});
  window.addEventListener('pointerup', unlock, {capture:true});
  window.addEventListener('keydown', unlock, {capture:true});
  return {
    async play(name) {
      const id = ++sequence;
      playing?.stop();
      if (!enabled || !samples) return;
      const buffer = await samples[name];
      if (!buffer || id !== sequence || context.state !== 'running') return;
      const gain = context.createGain();
      gain.gain.value = name === 'jump' ? .52 : .78;
      const source = context.createBufferSource();
      source.buffer = buffer;
      source.connect(gain).connect(context.destination);
      source.onended = () => { source.disconnect(); gain.disconnect(); if (playing === source) playing = null; };
      playing = source;
      source.start();
    },
    toggle() {
      enabled = !enabled;
      if (enabled) unlock();
      else { sequence++; playing?.stop(); }
      return enabled;
    }
  };
}
