import { Link } from "react-router-dom";
import { image, usePageTitle } from "../lib/motion";

export default function NotFound() {
  usePageTitle("Page not found | Tavolune");
  return (
    <section className="grid min-h-svh place-content-center justify-items-center bg-ketchup px-5 py-24 text-center text-cream">
      <h1 className="font-display text-7xl uppercase leading-none text-mustard sm:text-9xl">Someone ate this page</h1>
      <img src={image("double-0")} alt="" className="mt-8 w-72" />
      <Link to="/menu" className="solid mt-8">See the menu</Link>
    </section>
  );
}
