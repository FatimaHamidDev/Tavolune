import { useEffect, useMemo, useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { status } from "../lib/hours";

// Clear at the top of the page. Once you scroll, it gets a background so the links stay readable.
export default function Header({ dark = false }) {
  const [scrolled, setScrolled] = useState(false);
  const now = useMemo(() => status(), []);
  useEffect(() => {
    const check = () => setScrolled(window.scrollY > 24);
    check();
    window.addEventListener("scroll", check, { passive: true });
    return () => window.removeEventListener("scroll", check);
  }, []);

  const colours = scrolled ? "bg-espresso text-cream shadow-lg" : dark ? "text-espresso" : "text-cream";
  const link = ({ isActive }) => `flex min-h-11 items-center underline-offset-8 hover:underline ${isActive ? "underline" : ""}`;
  return (
    <header className={`fixed inset-x-0 top-0 z-30 transition-colors duration-300 ${colours}`}>
      <nav aria-label="Main" className="mx-auto flex max-w-[1600px] items-center gap-5 px-5 py-2 sm:gap-8 sm:px-10">
        <Link to="/" className="flex min-h-11 items-center gap-2 font-display text-2xl uppercase">
          <svg viewBox="0 0 24 24" className="h-6 w-6" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#ffb51c" /><path d="M12 0a12 12 0 0 1 0 24 16 16 0 0 0 0-24Z" fill="#c9240e" /></svg>
          Tavolune
        </Link>
        <p className="mr-auto hidden font-semibold md:block">{now.text}</p>
        <div className="ml-auto flex items-center gap-5 text-lg font-semibold sm:gap-8 md:ml-0">
          <NavLink to="/menu" className={link}>Menu</NavLink>
          <Link to="/book" className="flex min-h-11 items-center rounded-full bg-mustard px-5 font-bold text-espresso transition-colors hover:bg-cream">Book<span className="hidden sm:inline">&nbsp;a table</span></Link>
        </div>
      </nav>
    </header>
  );
}
