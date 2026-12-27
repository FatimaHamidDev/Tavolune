import { Link, useLocation } from "react-router-dom";
import { slug } from "../data/menu";

// Opens a dish in the popup. "background" remembers which page to keep showing behind it.
export default function DishLink({ dish, ...props }) {
  const location = useLocation();
  return <Link to={`/menu/${slug(dish)}`} state={{ background: location }} {...props} />;
}
