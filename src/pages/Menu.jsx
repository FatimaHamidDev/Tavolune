import { useEffect, useState } from "react";
import DishLink from "../components/DishLink";
import { background } from "../components/DishStage";
import { menu, rupees } from "../data/menu";
import { image, usePageTitle } from "../lib/motion";

const anchor = title => title.toLowerCase().replaceAll(" ", "-");

export default function Menu() {
  usePageTitle("Menu | Tavolune");
  const [active, setActive] = useState(anchor(menu[0].title));

  // Mark the section that is being read.
  useEffect(() => {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) if (entry.isIntersecting) setActive(entry.target.id);
    }, { rootMargin: "-35% 0px -60% 0px" });
    menu.forEach(group => observer.observe(document.getElementById(anchor(group.title))));
    return () => observer.disconnect();
  }, []);

  return (
    <div className="bg-cream text-espresso">
      <div className="mx-auto max-w-[1600px] px-5 pt-20 sm:px-10 sm:pt-24">
        <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-3">
          <h1 className="font-display uppercase leading-[0.92] text-ketchup" style={{ fontSize: "clamp(5rem, 15vw, 14rem)" }}>Menu</h1>
          <p className="max-w-[25rem] pb-3 text-lg">Tap any dish to see what is inside. All our meat is halal and nothing contains alcohol.</p>
        </div>
      </div>
      <nav aria-label="Menu sections" className="sticky top-[3.75rem] z-20 border-y-2 border-espresso bg-cream">
        <div className="mx-auto flex max-w-[1600px] gap-1 overflow-x-auto px-3 py-1.5 [scrollbar-width:none] sm:px-8">
          {menu.map(({ title }) => (
            <a key={title} href={`#${anchor(title)}`} aria-current={active === anchor(title) ? "true" : undefined}
              onClick={event => { event.preventDefault(); document.getElementById(anchor(title)).scrollIntoView(); }}
              className={`flex min-h-11 shrink-0 items-center rounded-full px-4 font-bold transition-colors ${active === anchor(title) ? "bg-espresso text-cream" : "hover:bg-espresso/10"}`}>{title}</a>
          ))}
        </div>
      </nav>
      <div className="mx-auto max-w-[1600px] px-5 pb-20 sm:px-10">
        {menu.map(group => (
          <section key={group.title} id={anchor(group.title)} className="scroll-mt-28 pt-12">
            <h2 className="font-display text-5xl uppercase leading-none sm:text-7xl">{group.title}</h2>
            <ul className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-6">
              {group.items.map((dish, i, { length }) => (
                <li key={dish.id} className={`${length === 4 || (length === 5 && i < 2) ? "xl:col-span-3" : "xl:col-span-2"} ${length % 2 && i === 0 ? "md:max-xl:col-span-2" : ""}`}>
                  <DishLink dish={dish} className="card group">
                    <span className="card-picture" style={{ background: background(dish.colors) }}><img src={image(`${dish.id}-small`)} alt="" loading="lazy" /></span>
                    <span className="flex min-w-0 grow flex-col py-3 pr-4">
                      <b className="font-display text-2xl font-normal uppercase leading-none sm:text-3xl">{dish.name}</b>
                      <span className="mt-1.5 line-clamp-3 leading-snug opacity-85">{dish.text}</span>
                      <span className="mt-auto flex items-center justify-between pt-2 font-display text-2xl text-ketchup">{rupees(dish.price)}
                        <span className="font-sans text-base font-bold text-espresso underline-offset-4 group-hover:underline">Look inside</span>
                      </span>
                    </span>
                  </DishLink>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
