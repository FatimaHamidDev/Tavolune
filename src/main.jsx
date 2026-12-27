import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, MemoryRouter } from "react-router-dom";
import "@fontsource/anton/latin-400.css";
import "@fontsource-variable/hanken-grotesk/wght.css";
import "./index.css";
import App from "./App";

// The shared preview has no server to answer /menu, so it keeps the route in memory.
const Router = import.meta.env.MODE === "preview" ? MemoryRouter : BrowserRouter;

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><App /></Router>
  </StrictMode>
);
