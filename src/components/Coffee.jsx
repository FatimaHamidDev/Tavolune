import { useRef } from "react";
import { Link } from "react-router-dom";
import { findDish } from "../data/menu";
import { image, prefersReducedMotion, useFrames } from "../lib/motion";
import Bits from "./Bits";
import DishLink from "./DishLink";

const beans = [["bean-1", 4, 12, 7, 0.9], ["bean-2", 46, 8, 5, 0.6], ["bean-3", 48, 78, 7, 1], ["bean-1", 2, 82, 6, 0.7], ["bean-2", 94, 10, 6, 0.8]];

export default function Coffee() {
  const root = useRef(), cup = useRef();
  useFrames(root, () => {
    const box = root.current.getBoundingClientRect();
    const away = prefersReducedMotion() ? 0 : (box.top + box.height / 2 - window.innerHeight / 2) / window.innerHeight;
    cup.current.style.transform = `translate3d(0, ${away * 40}px, 0) rotate(${away * -10}deg)`;
  });
  return (
    <section ref={root} className="relative overflow-hidden text-cream" style={{ background: "radial-gradient(circle at 28% 50%, #a9683c 0%, #734020 45%, #38190a 100%)" }}>
      <Bits items={beans} />
      <div className="relative mx-auto grid max-w-[1600px] items-center gap-x-12 gap-y-8 px-5 py-14 sm:px-10 md:grid-cols-2 lg:min-h-[86svh] lg:py-16">
        <img ref={cup} src={image("cup")} alt="A red cup of latte with a heart poured in the milk" loading="lazy" className="mx-auto w-full max-w-[48rem]" />
        <div>
          <h2 className="font-display uppercase leading-[0.92]" style={{ fontSize: "clamp(3.25rem, 7vw, 7.5rem)" }}>Coffee for the night shift</h2>
          <p className="mt-5 max-w-[30rem] text-lg sm:text-xl">We roast on Tuesdays, grind for each cup, and keep the machine hot until the last table goes home.</p>
          <div className="mt-7 flex flex-wrap gap-3">
            <Link to="/menu#coffee" className="solid">See all coffee</Link>
            <DishLink dish={findDish("moon-latte")} className="line-button">Inside the moon latte</DishLink>
          </div>
        </div>
      </div>
    </section>
  );
}
