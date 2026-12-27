import { useRef } from "react";
import { image, prefersReducedMotion, useFrames } from "../lib/motion";
import { moonPath } from "../lib/moon";

// Two pictures of the same cup: one with plain coffee, one covered in milk.
// The milk picture is cut to the shape of the moon, so the milk shows its phase.
const CUP = { cx: 500, cy: 500, r: 300 };

export default function MoonLatte({ phase }) {
  const root = useRef(), shape = useRef(), shown = useRef(phase);
  useFrames(root, delta => {
    // Go to the new phase the short way round.
    const gap = ((phase - shown.current + 1.5) % 1) - 0.5;
    if (Math.abs(gap) < 0.0005) shown.current = phase;
    else shown.current = (shown.current + gap * (prefersReducedMotion() ? 1 : 1 - Math.exp(-delta * 3.5)) + 1) % 1;
    shape.current.setAttribute("d", moonPath(shown.current, CUP.cx, CUP.cy, CUP.r));
  });
  return (
    <svg ref={root} viewBox="0 0 1000 1000" className="h-auto w-full" aria-hidden="true">
      <defs>
        <filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="5" /></filter>
        <mask id="moon"><path ref={shape} fill="#fff" filter="url(#soft)" /></mask>
      </defs>
      <image href={image("moon-crema")} width="1000" height="1000" />
      <image href={image("moon-milk")} width="1000" height="1000" mask="url(#moon)" />
    </svg>
  );
}
