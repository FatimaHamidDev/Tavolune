import { useRef } from "react";
import { image, pointer, prefersReducedMotion, useFrames } from "../lib/motion";

// Loose ingredients that float at different depths. Bigger depth = closer = moves more.
// items: [picture, left %, top %, size in % of the width, depth]
export default function Bits({ items, className = "" }) {
  const root = useRef(), parts = useRef([]);
  const still = useRef(prefersReducedMotion());

  useFrames(root, () => {
    const box = root.current.getBoundingClientRect();
    const travel = still.current ? 0 : -box.top / window.innerHeight;
    const time = still.current ? 0 : performance.now() / 1000;
    parts.current.forEach((element, i) => {
      const depth = items[i][4];
      const x = -pointer.x * depth * 16;
      const y = -travel * depth * 190 - pointer.y * depth * 12 + Math.sin(time * 0.7 + i * 1.9) * 7 * depth;
      element.style.transform = `translate3d(${x}px, ${y}px, 0) rotate(${i * 50 + travel * depth * 70 + Math.sin(time * 0.4 + i) * 5}deg)`;
    });
  });

  return (
    <div ref={root} aria-hidden="true" className={`pointer-events-none absolute inset-0 ${className}`}>
      {items.map(([name, left, top, size], i) => (
        <img key={i} ref={element => { parts.current[i] = element; }} src={image(name)} alt="" className="absolute"
          style={{ left: `${left}%`, top: `${top}%`, width: `max(${size}%, ${size * 6}px)` }} />
      ))}
    </div>
  );
}
