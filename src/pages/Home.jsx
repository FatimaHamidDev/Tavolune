import Coffee from "../components/Coffee";
import Hero from "../components/Hero";
import MenuPosters from "../components/MenuPosters";
import Visit from "../components/Visit";
import { usePageTitle } from "../lib/motion";

export default function Home() {
  usePageTitle("Tavolune | Burgers and coffee after dark");
  return <><Hero /><MenuPosters /><Coffee /><Visit /></>;
}
