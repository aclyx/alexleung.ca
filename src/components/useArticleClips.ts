import { useEffect, useRef, type RefObject } from "react";

// Leave videos with sound, such as the Patch Bay demo, under reader control.
const clipSelector = 'video[src^="/assets/video/moonwatch-"]';
const threshold = 0.25;

export function useArticleClips(
  root: RefObject<HTMLElement | null>,
  html: string,
  active = true
) {
  const pausedByReader = useRef(new WeakSet<HTMLVideoElement>());

  useEffect(() => {
    if (
      !active ||
      !root.current ||
      !window.IntersectionObserver ||
      !window.matchMedia
    )
      return;
    const clips = root.current.querySelectorAll<HTMLVideoElement>(clipSelector);
    if (!clips.length) return;

    const paused = pausedByReader.current;
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    const visible = new Set<HTMLVideoElement>();
    const events = new AbortController();
    const { signal } = events;

    function shouldPlay(clip: HTMLVideoElement) {
      return visible.has(clip) && !document.hidden && !motion.matches;
    }

    function sync(clip: HTMLVideoElement) {
      clip.loop = !motion.matches;
      if (!shouldPlay(clip)) {
        if (!clip.paused) clip.pause();
      } else if (!paused.has(clip) && clip.paused) {
        // Browsers can block autoplay. Native controls still work.
        clip.play().catch(() => {});
      }
    }

    const observer = new IntersectionObserver(
      (entries) => {
        if (signal.aborted) return;
        for (const entry of entries) {
          const clip = entry.target;
          if (!(clip instanceof HTMLVideoElement)) continue;
          if (entry.isIntersecting && entry.intersectionRatio >= threshold)
            visible.add(clip);
          else visible.delete(clip);
          sync(clip);
        }
      },
      { threshold }
    );

    for (const clip of clips) {
      clip.muted = true;
      clip.addEventListener(
        "pause",
        () => {
          if (clip.paused && shouldPlay(clip)) paused.add(clip);
        },
        { signal }
      );
      clip.addEventListener("play", () => paused.delete(clip), { signal });
      observer.observe(clip);
    }
    const refresh = () => clips.forEach(sync);
    document.addEventListener("visibilitychange", refresh, { signal });
    motion.addEventListener("change", refresh, { signal });
    return () => {
      events.abort();
      observer.disconnect();
      for (const clip of clips) if (!clip.paused) clip.pause();
    };
  }, [root, html, active]);
}
