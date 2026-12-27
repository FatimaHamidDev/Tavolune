import { Link } from "react-router-dom";

const REPO_URL = "https://github.com/FatimaHamidDev/Tavolune";

export default function Footer() {
  const link = "font-bold underline underline-offset-4";
  return (
    <footer className="overflow-hidden bg-ketchup text-cream">
      <div className="mx-auto max-w-[1600px] px-5 pt-12 sm:px-10">
        <div className="grid gap-8 text-lg md:grid-cols-[1.6fr_1fr_1fr]">
          <p className="max-w-[36rem]">Tavolune is a concept restaurant and does not exist. The name, food, prices, hours and bookings are invented. Every burger, bean and cup was modelled with code and rendered in Blender.</p>
          <nav aria-label="Footer" className="flex flex-col items-start gap-1"><Link to="/" className={link}>Home</Link><Link to="/menu" className={link}>Menu</Link><Link to="/book" className={link}>Book a table</Link></nav>
          <div className="flex flex-col items-start gap-1">
            <p>Designed and built by Fatima Hamid</p>
            <a className={link} href="https://fatimahamid.com" target="_blank" rel="noopener">fatimahamid.com</a>
            <a className={link} href={REPO_URL} target="_blank" rel="noopener">Source code on GitHub</a>
          </div>
        </div>
        <p aria-hidden="true" className="-mb-[0.18em] mt-6 text-center font-display uppercase leading-[0.95] text-mustard" style={{ fontSize: "min(24.5vw, 26rem)" }}>Tavolune</p>
      </div>
    </footer>
  );
}
