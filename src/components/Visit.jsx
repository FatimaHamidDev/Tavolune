import { useMemo } from "react";
import { Link } from "react-router-dom";
import { clock, hours, status } from "../lib/hours";
import { eveningOf, moonPhase, phaseName, toDateInput } from "../lib/moon";
import MoonLatte from "./MoonLatte";

export default function Visit() {
  const phase = useMemo(() => moonPhase(eveningOf(toDateInput(new Date()))), []);
  const now = useMemo(() => status(), []);
  return (
    <section aria-label="Visit us" className="grid lg:grid-cols-2">
      <div className="grid items-center gap-x-6 overflow-hidden px-5 py-12 text-cream sm:grid-cols-[1fr_1.1fr] sm:px-10 lg:min-h-[72svh]" style={{ background: "radial-gradient(circle at 70% 50%, #6b2a12 0%, #3a150b 50%, #220b06 100%)" }}>
        <div className="relative z-10">
          <h2 className="font-display text-5xl uppercase leading-[0.95] sm:text-6xl xl:text-7xl">Tonight&apos;s moon: {phaseName(phase).toLowerCase()}</h2>
          <p className="mt-4 max-w-[24rem] text-lg">Pick a night, and we pour its moon into your latte.</p>
          <Link to="/book" className="solid mt-6">Book a table</Link>
        </div>
        <div className="mx-auto w-full max-w-[24rem] sm:max-w-none sm:scale-110"><MoonLatte phase={phase} /></div>
      </div>
      <div className="flex flex-col justify-center bg-mustard px-5 py-12 text-espresso sm:px-10 lg:px-16">
        <h2 className="font-display text-5xl uppercase leading-[0.95] sm:text-6xl xl:text-7xl">Come by late</h2>
        <p className="mt-4 text-xl font-bold">{now.text}</p>
        <dl className="mt-5 max-w-[34rem] text-lg">
          {hours.map(row => (
            <div key={row.days} className="flex justify-between gap-4 border-t-2 border-espresso/20 py-3"><dt>{row.days}</dt><dd className="font-bold">{clock(row.open)} to {clock(row.close)}</dd></div>
          ))}
          <div className="flex justify-between gap-4 border-y-2 border-espresso/20 py-3"><dt>Walk-ins</dt><dd className="font-bold">Always welcome</dd></div>
        </dl>
      </div>
    </section>
  );
}
