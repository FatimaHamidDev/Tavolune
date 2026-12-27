import { forwardRef, useImperativeHandle, useMemo, useRef } from "react";
import frames from "../data/frames.json";
import { clamp, image, smooth } from "../lib/motion";

const RATIO = 1.1; // every picture was rendered in a frame of 1100 x 1000
const place = f => ({ left: `${f.x}%`, top: `${f.y}%`, width: `${f.w}%` });

// A dish made of separate pictures, one per layer. The parent calls these on every frame:
//   set()   apart: 0 = closed, 1 = open     space: height for the open dish, in frame heights
//   fit()   a good size for the open dish, so tall and flat dishes both fill the screen
//   box()   where a layer is on the screen, used to place its label
// Transforms are written straight to the elements, because React state would be too slow here.
const Dish = forwardRef(function Dish({ id, eager = false }, ref) {
  const root = useRef(), whole = useRef(), layers = useRef([]);
  const data = frames[id];

  // Flat layers need less room than tall ones, so add up the real heights first.
  const heights = useMemo(() => data.layers.map(f => f.h / 100), [data]);
  const total = heights.reduce((sum, h) => sum + h, 0);

  useImperativeHandle(ref, () => ({
    set({ apart, space, tiltX = 0, tiltY = 0 }) {
      const size = root.current.offsetHeight;
      const count = data.layers.length;
      const gap = (space - total) / (count - 1); // negative means the layers overlap a little
      let bottom = 0.5 + space / 2;

      // Closed: show one picture of the whole dish, which has real shadows between the layers.
      whole.current.style.opacity = 1 - smooth(apart, 0, 0.06);
      whole.current.style.transform = `perspective(1400px) rotateX(${-tiltY * 5}deg) rotateY(${tiltX * 7}deg)`;

      data.layers.forEach((frame, i) => {
        const element = layers.current[i];
        const level = i - (count - 1) / 2;
        const x = 0.5 - (frame.x + frame.w / 2) / 100;               // to the middle
        const y = bottom - heights[i] / 2 - (frame.y + frame.h / 2) / 100; // to its own place
        bottom -= heights[i] + gap;
        // Ingredients that are hidden inside the dish appear once there is room for them.
        element.style.opacity = frame.inside ? smooth(apart, 0.18, 0.5) : smooth(apart, 0, 0.03);
        const grow = frame.inside ? 0.6 + 0.4 * smooth(apart, 0.18, 0.8) : 1;
        element.style.transform =
          `translate3d(${x * size * RATIO * apart + tiltX * level * 5 * apart}px, ${y * size * apart + tiltY * level * 3 * apart}px, 0) rotate(${(i % 2 ? 1 : -1) * 2.2 * apart + tiltX * 1.5}deg) scale(${grow})`;
      });
    },
    fit: (height, max) => clamp(height / (root.current.offsetHeight * total * 0.74), 0.3, max),
    box: i => layers.current[i]?.getBoundingClientRect()
  }), [data, heights, total]);

  return (
    <div ref={root} className="relative w-full" style={{ aspectRatio: RATIO }}>
      {data.layers.map((frame, i) => (
        <img key={frame.src} ref={element => { layers.current[i] = element; }} src={image(frame.src)} alt=""
          loading={eager ? "eager" : "lazy"} className="absolute will-change-transform" style={{ ...place(frame), opacity: 0 }} />
      ))}
      <img ref={whole} src={image(data.whole.src)} alt="" {...{ fetchpriority: eager ? "high" : "auto" }}
        className="absolute will-change-transform" style={place(data.whole)} />
    </div>
  );
});
export default Dish;
