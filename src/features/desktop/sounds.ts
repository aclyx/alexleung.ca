import { useEffect, useRef } from "react";

const tones = {
  enable: {
    notes: [392, 493.88, 587.33],
    delay: 0.065,
    duration: 0.45,
    gain: 0.065,
  },
  welcome: {
    notes: [196, 293.66, 392, 493.88, 659.25],
    delay: 0.018,
    duration: 0.97,
    gain: 0.043,
  },
  open: { notes: [523.25, 659.25], delay: 0.044, duration: 0.11, gain: 0.055 },
  close: { notes: [493.88, 329.63], delay: 0.044, duration: 0.11, gain: 0.055 },
};

function crumple(context: AudioContext) {
  // Short, uneven bursts of filtered noise mimic paper folding in on itself.
  const rate = context.sampleRate;
  const buffer = context.createBuffer(1, Math.ceil(rate * 0.36), rate);
  const samples = buffer.getChannelData(0);
  const decay = Math.exp(-110 / rate);
  let level = 0;
  for (let i = 0; i < samples.length; i++) {
    if (Math.random() < 105 / rate) level = 0.08 + Math.random() * 0.17;
    samples[i] = (Math.random() * 2 - 1) * level * (1 - i / samples.length);
    level *= decay;
  }
  const source = context.createBufferSource();
  source.buffer = buffer;
  const filter = context.createBiquadFilter();
  filter.type = "bandpass";
  filter.frequency.value = 2600;
  source.connect(filter).connect(context.destination);
  source.start();
}

export function useDesktopSounds(onError: () => void) {
  const audio = useRef<AudioContext | null>(null);

  function mute() {
    const context = audio.current;
    audio.current = null;
    if (context && context.state !== "closed") void context.close();
  }
  useEffect(() => mute, []);

  async function play(
    sound: keyof typeof tones | "empty",
    signal?: AbortSignal
  ) {
    let context: AudioContext | null = null;
    try {
      context = audio.current ??= new AudioContext();
      if (context.state !== "running") await context.resume();
      // Autoplay can leave resume() pending until a later user gesture.
      if (signal?.aborted || context !== audio.current) return;
      if (sound === "empty") return crumple(context);
      const start = context.currentTime;
      const { notes, delay, duration, gain } = tones[sound];
      for (const [index, frequency] of notes.entries()) {
        const tone = context.createOscillator();
        const envelope = context.createGain();
        const at = start + index * delay;
        tone.frequency.value = frequency;
        envelope.gain.setValueAtTime(0, at);
        envelope.gain.linearRampToValueAtTime(gain, at + 0.012);
        envelope.gain.exponentialRampToValueAtTime(0.0001, at + duration);
        tone.connect(envelope).connect(context.destination);
        tone.start(at);
        tone.stop(at + duration);
      }
    } catch {
      // A blocked automatic chime shouldn't turn off user-initiated sounds.
      if (sound !== "welcome" && context === audio.current) {
        mute();
        onError();
      }
    }
  }
  return { play, mute };
}
