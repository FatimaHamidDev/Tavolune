import { forwardRef, useImperativeHandle, useRef } from "react";
import frames from "../data/frames.json";
import { smooth } from "../lib/motion";
import Dish from "./Dish";

// A dish with its ingredient labels. It fills its parent, so the same animation works for the
// whole screen on the home page and for the popup. The parent calls draw() on every frame:
//   apart   0 = closed, 1 = open          labels  how visible the labels are, 0 to 1
//   enter   0 = still rolling in, 1 = in place
//   lift    pixels to move the closed dish down     top  pixels to keep free above the open dish
// It returns the width of the closed dish, so the turning video can match it.
const DishStage = forwardRef(function DishStage({ dish, eager = false, wide = 0.6, tall = 0.96, phone = 0.84 }, ref) {
  // How much of its frame the closed dish fills, measured from the middle to its widest side.
  const { x: start, w: size } = frames[dish.id].whole;
  const reach = Math.max(50 - start, start + size - 50) / 50;
  const root = useRef(), holder = useRef(), plate = useRef(), labels = useRef([]);

  useImperativeHandle(ref, () => ({
    draw({ apart, labels: on = 0, enter = 1, lift = 0, top = 0, tiltX = 0, tiltY = 0 }) {
      const area = root.current.getBoundingClientRect();
      const narrow = area.width < 700;
      const width = Math.min(area.width * (narrow ? Math.min(1.18, 0.98 / reach) : area.height > area.width ? 0.94 : wide), area.height * (narrow ? phone : tall));
      holder.current.style.width = `${width}px`;

      const room = area.height * 0.92 - top;
      const open = plate.current.fit(room, narrow ? 0.62 : 0.66);
      const scale = (1 + (open - 1) * apart) * (0.6 + 0.4 * enter);
      const x = (narrow ? -apart * Math.max(0, Math.min(area.width * 0.23, (area.width - width * scale * reach) / 2)) : 0) + (1 - enter) * area.width * 0.3;
      const down = lift * (1 - apart) + (top / 2) * apart + (1 - enter) * area.height * 0.3;
      holder.current.style.transform = `translate(-50%, -50%) translate3d(${x}px, ${down}px, 0) rotate(${(1 - enter) * 30}deg) scale(${scale})`;
      plate.current.set({ apart, space: room / ((width / 1.1) * open), tiltX, tiltY });

      // From the top down, keep labels on the same side from sitting on top of each other.
      const lowest = [-Infinity, -Infinity];
      for (let i = dish.layers.length - 1; i >= 0; i--) {
        const element = labels.current[i];
        if (!element) continue;
        element.style.opacity = on;
        if (!on) continue;
        const spot = plate.current.box(i);
        const left = !narrow && i % 2 === 1;
        const y = Math.max(spot.top - area.top + spot.height / 2, lowest[+left] + element.offsetHeight + 4);
        lowest[+left] = y;
        const side = left ? spot.left - area.left - 10 : spot.right - area.left + (narrow ? 4 : 10);
        element.style.transform = `translate3d(${side + (1 - on) * (left ? -40 : 40)}px, ${y}px, 0) translate(${left ? "-100%" : "0"}, -50%)`;
        element.classList.toggle("is-left", left);
      }
      return width;
    }
  }), [dish, wide, tall, phone, reach]);

  return (
    <div ref={root} className="dish-stage absolute inset-0">
      <div ref={holder} className="absolute left-1/2 top-1/2 will-change-transform" style={{ aspectRatio: 1.1 }}>
        <Dish ref={plate} id={dish.id} eager={eager} />
      </div>
      <div aria-hidden="true" className="text-cream">
        {dish.layers.map(([name, note], i) => name && (
          <div key={i} ref={element => { labels.current[i] = element; }} className="layer-label"><i /><span><b>{name}</b><small>{note}</small></span></div>
        ))}
      </div>
    </div>
  );
});
export default DishStage;

export const background = ([bright, base, edge]) => `radial-gradient(circle at 50% 55%, ${bright} 0%, ${base} 45%, ${edge} 100%)`;
export const night = ([, , edge, dark]) => `radial-gradient(circle at 50% 50%, ${edge} 0%, ${dark} 75%)`;
// The labels wait until the layers have moved out of each other's way.
export const labelsAt = apart => smooth(apart, 0.8, 1);
