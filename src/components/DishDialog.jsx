import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { groupOf, rupees, slug } from "../data/menu";
import { prefersReducedMotion, smooth, useFrames } from "../lib/motion";
import Bits from "./Bits";
import DishStage, { background, labelsAt, night } from "./DishStage";
import SpinClip from "./SpinClip";

// One dish in a popup. A click takes it apart. The next click closes it, and then it turns once.
function DishView({ dish }) {
  const area = useRef(), stage = useRef(), dark = useRef(), loose = useRef(), spin = useRef();
  const [open, setOpen] = useState(false);
  const motion = useRef({ enter: 0, apart: 0, turn: false, width: 0 });

  const toggle = () => {
    motion.current.turn = open && !prefersReducedMotion(); // turn once it has closed
    setOpen(!open);
  };

  useFrames(area, delta => {
    const m = motion.current, calm = prefersReducedMotion();
    m.enter = calm ? 1 : Math.min(1, m.enter + delta / 0.8);
    if (m.enter === 1 && !calm) spin.current.load();

    if (open) spin.current.stop();
    const turning = spin.current.draw(delta, m.width);
    area.current.classList.toggle("is-turning", turning === 1);

    // Wait until the dish has rolled in and shows its front before the layers move.
    const goal = open && m.enter === 1 && turning === 0 ? 1 : 0;
    const step = calm ? 1 : delta / 1.5;
    m.apart = goal > m.apart ? Math.min(1, m.apart + step) : Math.max(goal, m.apart - step);
    if (m.turn && m.apart === 0 && spin.current.start()) m.turn = false;

    const apart = smooth(m.apart, 0, 1);
    m.width = stage.current.draw({ apart, labels: labelsAt(m.apart), enter: smooth(m.enter, 0, 1), top: area.current.clientWidth < 640 ? 60 : 0 });
    dark.current.style.opacity = apart;
    loose.current.style.opacity = 1 - smooth(m.apart, 0, 0.3);
  });

  return (
    <>
      {/* The whole picture can be clicked. The button below does the same for keyboards and screen readers. */}
      <div ref={area} onClick={toggle} className="relative h-[68svh] shrink-0 cursor-pointer select-none overflow-hidden side:h-auto side:grow" style={{ background: background(dish.colors) }}>
        <div ref={dark} className="absolute inset-0 opacity-0" style={{ background: night(dish.colors) }} />
        <div ref={loose} className="absolute inset-0"><Bits items={dish.bits} /></div>
        <DishStage ref={stage} dish={dish} eager wide={0.82} tall={0.98} />
        <SpinClip ref={spin} id={dish.id} room={dish.room} />
        <p aria-hidden="true" className={`absolute inset-x-0 bottom-4 text-center text-lg font-semibold transition-opacity duration-300 ${open ? "opacity-0" : ""}`} style={{ color: dish.ink }}>Tap to see what&apos;s inside</p>
      </div>
      <div className="flex flex-col gap-4 bg-cream p-5 text-espresso sm:p-8 side:w-[min(36%,27rem)] side:shrink-0 side:[justify-content:safe_center] side:overflow-y-auto">
        <p className="font-semibold">{dish.short}</p>
        <h2 id="dish-name" className="-mt-2 font-display text-5xl uppercase leading-[0.95] sm:text-6xl xl:text-7xl">{dish.name}</h2>
        <p className="font-display text-4xl leading-none text-ketchup">{rupees(dish.price)}</p>
        <p className="max-w-[34rem] text-lg leading-snug">{dish.text}</p>
        <ul className="sr-only">{dish.layers.filter(l => l.length).map(([part, note]) => <li key={part}>{part}, {note}</li>)}</ul>
        <button type="button" className="solid self-start bg-espresso text-cream hover:bg-ketchup" onClick={toggle}>{open ? "Put it back together" : "See what's inside"}</button>
      </div>
    </>
  );
}

export default function DishDialog({ dish }) {
  const dialog = useRef();
  const navigate = useNavigate();
  const { state } = useLocation();
  const items = groupOf(dish).items;
  const at = items.indexOf(dish);

  // Go back to the page behind. If the link was opened directly there is no page, so show the menu.
  const close = useCallback(() => (state?.background ? navigate(-1) : navigate("/menu", { replace: true })), [navigate, state]);
  // "replace" keeps one step in the history, so Back always closes the popup.
  const step = useCallback(by => navigate(`/menu/${slug(items[(at + by + items.length) % items.length])}`, { replace: true, state }), [navigate, items, at, state]);

  useEffect(() => {
    const element = dialog.current;
    element.showModal(); // keeps the focus inside and makes the page behind inactive
    document.documentElement.style.overflow = "hidden";
    return () => { element.close(); document.documentElement.style.overflow = ""; };
  }, []);

  useEffect(() => { document.title = `${dish.name} | Tavolune`; dialog.current.scrollTop = 0; }, [dish]);

  const round = "grid h-12 w-12 place-items-center rounded-full bg-espresso text-cream shadow-lg transition-colors hover:bg-ketchup";
  const icon = path => <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={path} /></svg>;
  return (
    <dialog ref={dialog} aria-labelledby="dish-name" className="dish-dialog" onCancel={event => { event.preventDefault(); close(); }}
      onClick={event => { if (event.target === dialog.current) close(); }}
      onKeyDown={event => { if (event.key === "ArrowRight") step(1); if (event.key === "ArrowLeft") step(-1); }}>
      <div className="relative flex min-h-full flex-col side:h-full side:flex-row">
        <DishView key={dish.id} dish={dish} />
        <div className="absolute left-4 top-4 z-20 flex gap-2">
          <button type="button" className={round} onClick={() => step(-1)} aria-label="Previous dish">{icon("m15 6-6 6 6 6")}</button>
          <button type="button" className={round} onClick={() => step(1)} aria-label="Next dish">{icon("m9 6 6 6-6 6")}</button>
        </div>
      </div>
      <button type="button" className={`${round} dish-close`} onClick={close} aria-label="Close">{icon("M6 6l12 12M18 6 6 18")}</button>
    </dialog>
  );
}
