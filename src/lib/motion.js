import { useEffect, useRef } from "react";

export const clamp = (value, min = 0, max = 1) => Math.min(max, Math.max(min, value));
export const smooth = (value, from, to) => {
  const t = clamp((value - from) / (to - from));
  return t * t * (3 - 2 * t);
};
export const image = name => `${import.meta.env.BASE_URL}img/${name}.webp`;
export const clip = name => `${import.meta.env.BASE_URL}spin/${name}.mp4`;
export const prefersReducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Pointer position from -1 to 1, shared by everything that tilts.
export const pointer = { x: 0, y: 0 };
if (typeof window !== "undefined") {
  window.addEventListener("pointermove", event => {
    if (event.pointerType === "touch") return;
    pointer.x = (event.clientX / window.innerWidth) * 2 - 1;
    pointer.y = (event.clientY / window.innerHeight) * 2 - 1;
  }, { passive: true });
}

// Runs draw(delta) on every frame, but only while the element is near the screen.
export function useFrames(ref, draw) {
  const latest = useRef(draw);
  useEffect(() => { latest.current = draw; });
  useEffect(() => {
    let id = 0, last = 0;
    const loop = now => {
      latest.current(clamp((now - last) / 1000, 0, 0.05)); // the first step can be slightly negative
      last = now;
      id = requestAnimationFrame(loop);
    };
    const observer = new IntersectionObserver(([entry]) => {
      cancelAnimationFrame(id);
      if (entry.isIntersecting) { last = performance.now(); id = requestAnimationFrame(loop); }
    }, { rootMargin: "20% 0px" });
    observer.observe(ref.current);
    return () => { cancelAnimationFrame(id); observer.disconnect(); };
  }, [ref]);
}

export function usePageTitle(title) {
  useEffect(() => { document.title = title; }, [title]);
}
