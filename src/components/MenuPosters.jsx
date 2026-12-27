import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { menu, rupees } from "../data/menu";
import { image } from "../lib/motion";
import DishLink from "./DishLink";
import { background } from "./DishStage";

// The menu as a row of posters, one colour per dish. On a computer the poster under the pointer
// grows. On phones and tablets they are tiles in a grid.
export default function MenuPosters() {
  const [tab, setTab] = useState(0);
  const [wide, setWide] = useState(0); // which poster is open on large screens
  const tabs = useRef([]);
  const group = menu[tab];

  const choose = next => { setTab(next); setWide(0); };
  const move = event => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const next = (tab + step + menu.length) % menu.length;
    choose(next);
    tabs.current[next].focus();
  };

  return (
    <section id="menu" aria-labelledby="menu-title" className="bg-cream pt-14 text-espresso sm:pt-24">
      <div className="mx-auto flex max-w-[1600px] flex-wrap items-end justify-between gap-x-10 gap-y-6 px-5 sm:px-10">
        <h2 id="menu-title" className="font-display uppercase leading-[0.92]" style={{ fontSize: "clamp(3.25rem, 5.6vw, 6.5rem)" }}>What are you having?</h2>
        <div role="tablist" aria-label="Menu sections" onKeyDown={move} className="-mx-5 flex max-w-[100vw] gap-2 overflow-x-auto px-5 pb-1 [scrollbar-width:none] sm:mx-0 sm:flex-wrap sm:px-0">
          {menu.map((item, i) => (
            <button key={item.title} ref={element => { tabs.current[i] = element; }} role="tab" id={`tab-${i}`} type="button" aria-selected={i === tab} aria-controls="posters"
              tabIndex={i === tab ? 0 : -1} onClick={() => choose(i)}
              className={`min-h-12 shrink-0 rounded-full border-2 border-espresso px-5 font-bold transition-colors ${i === tab ? "bg-espresso text-cream" : "hover:bg-espresso/10"}`}>{item.title}</button>
          ))}
        </div>
      </div>

      <div key={tab} id="posters" role="tabpanel" aria-labelledby={`tab-${tab}`} className="mt-7 grid grid-cols-2 md:grid-cols-6 lg:flex lg:h-[min(66svh,42rem)]">
        {group.items.map((dish, i) => (
          <DishLink key={dish.id} dish={dish} onMouseEnter={() => setWide(i)} onFocus={() => setWide(i)}
            className={`poster group ${posterSize(i, group.items.length)} ${i === wide ? "is-wide" : ""}`} style={{ background: background(dish.colors), color: dish.ink, animationDelay: `${i * 70}ms` }}>
            <span className="relative z-10 flex items-start justify-between gap-2 font-display text-xl sm:text-2xl">{rupees(dish.price)}
              <svg viewBox="0 0 24 24" className="h-6 w-6 shrink-0 transition-transform duration-300 group-hover:rotate-90" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14" /></svg>
            </span>
            <img src={image(`${dish.id}-small`)} alt="" loading="lazy" />
            <span className="relative z-10 mt-auto">
              <b className="block font-display font-normal uppercase leading-[0.95]" style={{ color: dish.title }}>{dish.name}</b>
              <span className="mt-1 block font-semibold leading-snug">{dish.short}</span>
            </span>
          </DishLink>
        ))}
      </div>
      <p className="px-5 py-8 text-center sm:py-10"><Link to="/menu" className="line-button">See the full menu</Link></p>
    </section>
  );
}

// Fill every row of the small-screen grid, so no tile is left alone.
function posterSize(i, count) {
  const phone = count % 2 && i === 0 ? "col-span-2" : "";
  const tablet = count === 4 ? "md:col-span-3" : count === 5 ? (i < 2 ? "md:col-span-3" : "md:col-span-2") : "md:col-span-2";
  return `${phone} ${tablet}`;
}
