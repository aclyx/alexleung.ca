import { useEffect, useRef } from "react";

const notes = {
  enable: [392, 493.88, 587.33],
  open: [523.25, 659.25],
  close: [493.88, 329.63],
};

export function useDesktopSounds(onError: () => void) {
  const audio = useRef<AudioContext | null>(null);

  function mute() {
    const context = audio.current;
    audio.current = null;
    if (context && context.state !== "closed") void context.close();
  }
  useEffect(() => mute, []);

  async function play(sound: keyof typeof notes) {
    let context: AudioContext | null = null;
    try {
      context = audio.current ??= new AudioContext();
      if (context.state !== "running") await context.resume();
      if (context !== audio.current) return;
      const start = context.currentTime;
      const duration = sound === "enable" ? 0.65 : 0.28;
      for (const [index, frequency] of notes[sound].entries()) {
        const tone = context.createOscillator();
        const envelope = context.createGain();
        const at = start + index * 0.065;
        tone.frequency.value = frequency;
        envelope.gain.setValueAtTime(0, at);
        envelope.gain.linearRampToValueAtTime(0.14, at + 0.012);
        envelope.gain.exponentialRampToValueAtTime(0.0001, at + duration);
        tone.connect(envelope).connect(context.destination);
        tone.start(at);
        tone.stop(at + duration);
      }
    } catch {
      if (context === audio.current) {
        mute();
        onError();
      }
    }
  }
  return { play, mute };
}
