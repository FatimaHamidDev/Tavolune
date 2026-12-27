import Booking from "../components/Booking";
import { usePageTitle } from "../lib/motion";

export default function Book() {
  usePageTitle("Book a table | Tavolune");
  return <Booking />;
}
