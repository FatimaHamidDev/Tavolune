import { useEffect } from "react";
import { Route, Routes, useLocation, useMatch } from "react-router-dom";
import DishDialog from "./components/DishDialog";
import Footer from "./components/Footer";
import Header from "./components/Header";
import { findDish } from "./data/menu";
import Book from "./pages/Book";
import Home from "./pages/Home";
import Menu from "./pages/Menu";
import NotFound from "./pages/NotFound";

export default function App() {
  const location = useLocation();
  // A dish opens in a popup with its own address. The page it was opened from stays behind it.
  const match = useMatch("/menu/:name");
  const dish = match && findDish(match.params.name);
  const page = (dish && location.state?.background) || location;
  const onMenu = page.pathname === "/menu" || Boolean(dish && page === location);

  // Go to the linked section, or to the top of a new page. Opening a popup changes nothing here.
  useEffect(() => {
    const target = page.hash && document.getElementById(page.hash.slice(1));
    if (target) target.scrollIntoView({ behavior: "instant" });
    else window.scrollTo({ top: 0, behavior: "instant" });
  }, [page.pathname, page.hash]);

  return (
    <>
      <a href="#main" className="solid fixed left-4 top-4 z-50 -translate-y-24 focus:translate-y-0">Skip to content</a>
      <Header dark={onMenu} />
      <main id="main">
        <Routes location={page}>
          <Route path="/" element={<Home />} />
          <Route path="/menu" element={<Menu />} />
          {dish && <Route path="/menu/:name" element={<Menu />} />}
          <Route path="/book" element={<Book />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <Footer />
      {dish && <DishDialog dish={dish} />}
    </>
  );
}
