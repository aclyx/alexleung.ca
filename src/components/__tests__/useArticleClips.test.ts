import { renderHook } from "@testing-library/react";

import { useArticleClips } from "../useArticleClips";

const originalObserver = window.IntersectionObserver;

function setup() {
  const article = document.createElement("article");
  article.innerHTML = `
    <video src="/assets/video/moonwatch-beat.mp4" controls playsinline></video>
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
  return { clip, other, hook, motion, play, scrollTo, observer };
}

afterEach(() => {
  window.IntersectionObserver = originalObserver;
  jest.restoreAllMocks();
});

it("loops only the silent clips in view and preserves a reader's pause", () => {
  const { clip, other, scrollTo, observer, hook } = setup();
  expect(observer.observe).toHaveBeenCalledTimes(1);
  expect(observer.observe).toHaveBeenCalledWith(clip);
  expect(other.muted).toBe(false);
  expect(other.loop).toBe(false);

  scrollTo(0);
  expect(clip.paused).toBe(true);
  scrollTo(0.5);
  expect(clip.muted && clip.loop && clip.controls).toBe(true);
  expect(clip.paused).toBe(false);
  scrollTo(0);
  expect(clip.paused).toBe(true);
  scrollTo(1);
  expect(clip.paused).toBe(false);

  clip.pause();
  scrollTo(0);
  scrollTo(1);
  expect(clip.paused).toBe(true);
  void clip.play();
  hook.rerender(false);
  expect(clip.paused).toBe(true);
  expect(observer.disconnect).toHaveBeenCalled();
  hook.rerender(true);
  scrollTo(1);
  expect(clip.paused).toBe(false);
});

it("stops for reduced motion and falls back to controls if autoplay is blocked", async () => {
  const { clip, scrollTo, play, motion } = setup();
  play.mockRejectedValueOnce(new DOMException("Blocked", "NotAllowedError"));
  scrollTo(1);
  expect(clip.paused).toBe(true);
  await clip.play();
  expect(clip.paused).toBe(false);
  motion.matches = true;
  motion.dispatchEvent(new Event("change"));
  expect(clip.loop).toBe(false);
  expect(clip.paused).toBe(true);
  scrollTo(0);
  scrollTo(1);
  expect(clip.paused).toBe(true);
  await clip.play();
  expect(clip.paused).toBe(false);
});
