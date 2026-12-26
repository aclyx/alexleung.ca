import { useEffect, useRef, type RefObject } from "react";

import styles from "./articleClips.module.css";

const clipSelector = "[data-clip] > video";
const threshold = 0.25;

function keepPosterUntilFirstFrame(
  clip: HTMLVideoElement,
  signal: AbortSignal
) {
  if (clip.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) return;
  const box = clip.parentElement!;
  box.classList.add(styles.pending);
  const reveal = () => box.classList.remove(styles.pending);

  if (typeof clip.requestVideoFrameCallback === "function") {
    const id = clip.requestVideoFrameCallback(reveal);
    signal.addEventListener("abort", () => clip.cancelVideoFrameCallback(id));
  } else {
    clip.addEventListener("loadeddata", reveal, { once: true, signal });
    clip.addEventListener("playing", reveal, { once: true, signal });
  }
  signal.addEventListener("abort", reveal);
}

function addPlaybackButton(clip: HTMLVideoElement, signal: AbortSignal) {
  const box = clip.parentElement!;
  const name = box.dataset.clip;
  const toggle = document.createElement("button");
  toggle.type = "button";

  function update() {
    const action = clip.paused ? "Play" : "Pause";
    toggle.setAttribute("aria-label", `${action} the ${name} animation`);
    toggle.classList.toggle(styles.playing, !clip.paused);
  }

  toggle.addEventListener(
    "click",
    () => {
      if (clip.paused) void clip.play().catch(update);
      else clip.pause();
    },
    { signal }
  );
  for (const event of ["play", "pause", "ended"])
    clip.addEventListener(event, update, { signal });

  update();
  box.classList.add(styles.clip);
  box.append(toggle);
  clip.controls = false;
  signal.addEventListener("abort", () => {
    toggle.remove();
    box.classList.remove(styles.clip);
    clip.controls = true;
  });
}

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
        // When autoplay is blocked the play button still works.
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
      keepPosterUntilFirstFrame(clip, signal);
      addPlaybackButton(clip, signal);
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
