import { renderHook } from "@testing-library/react";

import styles from "../articleClips.module.css";
import { useArticleClips } from "../useArticleClips";

const originalObserver = window.IntersectionObserver;

function setup() {
  const article = document.createElement("article");
  article.innerHTML = `
    <span data-clip="balance and escapement">
      <video controls playsinline muted preload="none">
        <source src="/assets/video/moonwatch-beat.av1.mp4" type='video/mp4; codecs="av01.0.04M.08"'>
        <source src="/assets/video/moonwatch-beat.mp4" type="video/mp4">
      </video>
    </span>
    <video src="/assets/video/patch-bay-chiller.mp4" controls></video>
  `;
  const [clip, other] = article.querySelectorAll("video");
  const observer: IntersectionObserver = {
    root: null,
    rootMargin: "0px",
    scrollMargin: "0px",
    thresholds: [0.25],
    observe: jest.fn(),
    unobserve: jest.fn(),
    disconnect: jest.fn(),
    takeRecords: () => [],
  };
  let notify: IntersectionObserverCallback;
  Object.defineProperty(window, "IntersectionObserver", {
    configurable: true,
    writable: true,
    value: jest.fn((callback: IntersectionObserverCallback) => {
      notify = callback;
      return observer;
    }),
  });

  const motion = Object.assign(new EventTarget(), {
    matches: false,
    media: "(prefers-reduced-motion: reduce)",
    onchange: null,
    addListener: jest.fn(),
    removeListener: jest.fn(),
  });
  jest.spyOn(window, "matchMedia").mockReturnValue(motion);
  const play = jest.spyOn(clip, "play").mockImplementation(async () => {
    Object.defineProperty(clip, "paused", { configurable: true, value: false });
    clip.dispatchEvent(new Event("play"));
  });
  jest.spyOn(clip, "pause").mockImplementation(() => {
    Object.defineProperty(clip, "paused", { configurable: true, value: true });
    clip.dispatchEvent(new Event("pause"));
  });

  const root = { current: article };
  const html = article.innerHTML;
  const hook = renderHook((active) => useArticleClips(root, html, active), {
    initialProps: true,
  });
  function scrollTo(ratio: number) {
    const entry: IntersectionObserverEntry = {
      boundingClientRect: clip.getBoundingClientRect(),
      intersectionRect: clip.getBoundingClientRect(),
      rootBounds: null,
      time: 0,
      target: clip,
      isIntersecting: ratio > 0,
      intersectionRatio: ratio,
    };
    notify([entry], observer);
  }
  const button = article.querySelector("button")!;
  return {
    article,
    clip,
    other,
    hook,
    motion,
    play,
    scrollTo,
    observer,
    button,
  };
}

afterEach(() => {
  window.IntersectionObserver = originalObserver;
  jest.restoreAllMocks();
});

it("keeps the poster through play until a frame is presented", () => {
  const { clip, hook, scrollTo } = setup();
  const box = clip.parentElement!;
  hook.rerender(false);
  const request = jest.fn().mockReturnValue(9);
  clip.requestVideoFrameCallback = request;
  clip.cancelVideoFrameCallback = jest.fn();
  hook.rerender(true);
  scrollTo(1);
  clip.dispatchEvent(new Event("loadeddata"));
  expect(box).toHaveClass(styles.pending);
  request.mock.calls[0][0]();
  expect(box).not.toHaveClass(styles.pending);

  hook.rerender(false);
  hook.rerender(true);
  expect(box).toHaveClass(styles.pending);
  hook.unmount();
  expect(clip.cancelVideoFrameCallback).toHaveBeenCalledWith(9);
  expect(box).not.toHaveClass(styles.pending);
});

it("falls back to loadeddata without frame callbacks and keeps an existing frame", () => {
  const { clip, hook, scrollTo } = setup();
  const box = clip.parentElement!;
  scrollTo(1);
  expect(box).toHaveClass(styles.pending);
  clip.dispatchEvent(new Event("loadeddata"));
  expect(box).not.toHaveClass(styles.pending);
  hook.rerender(false);
  Object.defineProperty(clip, "readyState", {
    value: HTMLMediaElement.HAVE_CURRENT_DATA,
  });
  hook.rerender(true);
  expect(box).not.toHaveClass(styles.pending);
});

it("loops only the silent clips in view and preserves a reader's pause", () => {
  const { article, clip, other, scrollTo, observer, hook, button } = setup();
  expect(observer.observe).toHaveBeenCalledTimes(1);
  expect(observer.observe).toHaveBeenCalledWith(clip);
  expect(other.muted).toBe(false);
  expect(other.loop).toBe(false);
  expect(other.controls).toBe(true);

  scrollTo(0);
  expect(clip.paused).toBe(true);
  scrollTo(0.5);
  expect(clip.muted && clip.loop).toBe(true);
  expect(clip.controls).toBe(false);
  expect(clip.paused).toBe(false);
  scrollTo(0);
  expect(clip.paused).toBe(true);
  scrollTo(1);
  expect(clip.paused).toBe(false);

  button.click();
  scrollTo(0);
  scrollTo(1);
  expect(clip.paused).toBe(true);
  button.click();
  hook.rerender(false);
  expect(clip.paused).toBe(true);
  expect(observer.disconnect).toHaveBeenCalled();
  expect(clip.controls).toBe(true);
  expect(article.querySelector("button")).toBeNull();
  hook.rerender(true);
  expect(article.querySelectorAll("button")).toHaveLength(1);
  scrollTo(1);
  expect(clip.paused).toBe(false);
});

it("shows only a play or pause button and resumes from the paused frame", () => {
  const { article, clip, button, scrollTo } = setup();
  scrollTo(1);
  expect(button).toHaveAccessibleName(
    "Pause the balance and escapement animation"
  );
  clip.currentTime = 0.5;
  button.click();
  expect(button).toHaveAccessibleName(
    "Play the balance and escapement animation"
  );
  expect(article.querySelector('input[type="range"]')).toBeNull();
  expect(clip.controls).toBe(false);
  expect(clip.paused).toBe(true);
  button.click();
  expect(clip.currentTime).toBe(0.5);
  expect(clip.loop).toBe(true);
  expect(clip.paused).toBe(false);
});

it("stops for reduced motion and allows manual play if autoplay is blocked", async () => {
  const { clip, scrollTo, play, motion, button } = setup();
  play.mockRejectedValueOnce(new DOMException("Blocked", "NotAllowedError"));
  scrollTo(1);
  expect(clip.paused).toBe(true);
  button.click();
  expect(clip.paused).toBe(false);
  motion.matches = true;
  motion.dispatchEvent(new Event("change"));
  expect(clip.loop).toBe(false);
  expect(clip.paused).toBe(true);
  scrollTo(0);
  scrollTo(1);
  expect(clip.paused).toBe(true);
  button.click();
  expect(clip.paused).toBe(false);
  expect(clip.loop).toBe(false);
  motion.matches = false;
  motion.dispatchEvent(new Event("change"));
  expect(clip.loop).toBe(true);
});
