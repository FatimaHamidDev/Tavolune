import { useRef } from "react";
import { Link } from "react-router-dom";
import { dishes, rupees, slug } from "../data/menu";
import { clamp, pointer, prefersReducedMotion, smooth, useFrames } from "../lib/motion";
import Bits from "./Bits";
import DishStage, { background, night } from "./DishStage";

const star = dishes[0];

// The section is taller than the screen and its inner part sticks. The scroll position first
// clears the name and then takes the burger apart.
export default function Hero() {
  const section = useRef(), stage = useRef(), name = useRef(), intro = useRef(), dark = useRef(), loose = useRef();
  const left = useRef(), right = useRef();
  const still = useRef(prefersReducedMotion());
  const entry = useRef(still.current ? 1 : 0);

  useFrames(section, delta => {
    const box = section.current.getBoundingClientRect();
    const height = window.innerHeight;
    const progress = clamp(-box.top / (box.height - height));

    entry.current = Math.min(1, entry.current + delta / 1.3); // the burger closes once when the page opens
    const opening = Math.pow(1 - entry.current, 3) * 0.7;
    stage.current.draw({
      apart: Math.max(opening, smooth(progress, 0.05, 0.68)), labels: smooth(progress, 0.6, 0.76), top: 60,
      lift: height * (window.innerWidth < 700 ? -0.03 : height > window.innerWidth ? -0.02 : 0.1), tiltX: still.current ? 0 : pointer.x, tiltY: still.current ? 0 : pointer.y
    });

    const gone = smooth(progress, 0.03, 0.26);
    name.current.style.transform = `translate3d(0, ${-gone * 22}vh, 0)`;
    name.current.style.opacity = 1 - gone;
    intro.current.style.opacity = 1 - gone;
    intro.current.style.visibility = gone > 0.9 ? "hidden" : "visible";
    loose.current.style.opacity = 1 - gone;
    dark.current.style.opacity = smooth(progress, 0.05, 0.5);

    const line = smooth(progress, 0.16, 0.3) * (1 - smooth(progress, 0.46, 0.58));
    [left, right].forEach((part, i) => {
      part.current.style.opacity = line;
      part.current.style.transform = `translate3d(${(1 - line) * (i ? 12 : -12)}vw, 0, 0)`;
    });
  });

  const big = "absolute top-[30svh] w-min font-display uppercase leading-[0.9] text-mustard opacity-0 max-lg:hidden";
  const size = { fontSize: "min(10.5vw, 11rem)" };
  return (
    <section ref={section} className="relative h-[230vh] bg-ember text-cream">
      <div className="sticky top-0 h-svh overflow-hidden" style={{ background: background(star.colors) }}>
        <div ref={dark} className="absolute inset-0 opacity-0" style={{ background: night(star.colors) }} />
        <h1 ref={name} className="absolute inset-x-0 top-[13svh] select-none text-center font-display uppercase leading-[0.9] text-mustard" style={{ fontSize: "min(25.6vw, 58svh)" }}>Tavolune</h1>
        <p ref={left} aria-hidden="true" className={`${big} left-10`} style={size}>{star.lines[0]}</p>
        <p ref={right} aria-hidden="true" className={`${big} right-10 text-right`} style={size}>{star.lines[1]}</p>
        <div ref={loose} className="absolute inset-0"><Bits items={star.bits} /></div>
        <DishStage ref={stage} dish={star} eager phone={0.55} />
        <ul className="sr-only">{star.layers.filter(l => l.length).map(([part, note]) => <li key={part}>{part}, {note}</li>)}</ul>
        <div ref={intro} className="absolute inset-x-0 bottom-0 z-10 flex items-end justify-between gap-6 px-5 pb-6 sm:px-10 sm:pb-9">
          <div className="lg:max-w-[12rem] xl:max-w-[19rem]">
            <p className="max-w-[24rem] text-lg font-semibold leading-snug sm:text-xl xl:text-2xl [@media(max-height:560px)]:hidden">Smashed burgers and strong coffee, served while the moon is up.</p>
            <div className="mt-4 flex flex-wrap gap-3">
              <Link to="/menu" className="solid">See the menu</Link>
              <Link to="/book" className="line-button">Book a table</Link>
            </div>
          </div>
          <div className="hidden text-right lg:block">
            <p className="font-display text-5xl uppercase leading-none text-mustard">{star.name}</p>
            <p className="mt-2 text-lg font-semibold">{star.short}, {rupees(star.price)}</p>
            <Link to={`/menu/${slug(star)}`} className="text-lg font-semibold underline underline-offset-4">Look inside</Link>
          </div>
        </div>
      </div>
    </section>
  );
}
