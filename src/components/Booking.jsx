import { useMemo, useState } from "react";
import { eveningOf, illumination, moonPhase, phaseName, toDateInput } from "../lib/moon";
import Bits from "./Bits";
import MoonLatte from "./MoonLatte";

const sittings = ["6:30 pm", "8:00 pm", "9:30 pm", "11:00 pm", "12:30 am"];
const beans = [["bean-2", 3, 8, 7, 0.8], ["bean-1", 46, 84, 9, 1.3], ["bean-3", 93, 10, 8, 1], ["bean-1", 90, 86, 13, 1.8]];

export default function Booking() {
  const today = useMemo(() => toDateInput(new Date()), []);
  const [form, setForm] = useState({ date: today, time: sittings[1], guests: 2, name: "" });
  const [booked, setBooked] = useState(null);
  const set = (key, value) => { setForm({ ...form, [key]: value }); setBooked(null); };

  const date = eveningOf(form.date || today);
  const phase = moonPhase(date);
  const day = date.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });

  return (
    <section className="relative overflow-hidden text-cream" style={{ background: "radial-gradient(circle at 25% 50%, #6b2a12 0%, #3a150b 45%, #220b06 100%)" }}>
      <Bits items={beans} />
      <div className="relative mx-auto grid max-w-[1500px] items-center gap-x-12 px-5 pb-16 pt-20 sm:px-10 lg:min-h-svh lg:grid-cols-[1.15fr_1fr] lg:pb-12">
        <div className="mx-auto w-full max-w-[min(48rem,58svh)] lg:max-w-[min(48rem,96svh)] lg:-ml-[6%] lg:w-[108%]"><MoonLatte phase={phase} /></div>
        <div>
          <h1 className="font-display text-6xl uppercase leading-[0.92] sm:text-7xl xl:text-8xl">Pick a night, <span className="block">drink its moon</span></h1>
          <p className="mt-5 max-w-[32rem] text-xl" aria-live="polite">
            On {day} we pour a <strong className="text-mustard">{phaseName(phase).toLowerCase()}</strong> in your latte. It will be about {Math.round(illumination(phase) * 100)}% lit.
          </p>
          <form className="mt-7 grid grid-cols-2 gap-4" onSubmit={event => { event.preventDefault(); setBooked({ ...form, day }); }}>
            <label className="col-span-2 sm:col-span-1">Date
              <input className="field" type="date" required min={today} value={form.date} onChange={e => set("date", e.target.value)} />
            </label>
            <label>Time
              <select className="field" value={form.time} onChange={e => set("time", e.target.value)}>{sittings.map(time => <option key={time}>{time}</option>)}</select>
            </label>
            <label>Guests
              <select className="field" value={form.guests} onChange={e => set("guests", Number(e.target.value))}>{[1, 2, 3, 4, 5, 6, 7, 8].map(n => <option key={n}>{n}</option>)}</select>
            </label>
            <label className="col-span-2 sm:col-span-1">Name
              <input className="field" type="text" required maxLength={60} autoComplete="name" value={form.name} onChange={e => set("name", e.target.value)} />
            </label>
            <div className="col-span-2">
              <button type="submit" className="solid w-full text-lg">Book this table</button>
              <p className="mt-3 text-base" role="status">
                {booked
                  ? `Table for ${booked.guests}, ${booked.day} at ${booked.time}, under the name ${booked.name}. This is a demo, so nothing was sent or saved.`
                  : "This is a demo form. Nothing you type is sent or saved."}
              </p>
            </div>
          </form>
        </div>
      </div>
    </section>
  );
}
