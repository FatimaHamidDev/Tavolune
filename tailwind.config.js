import plugin from "tailwindcss/plugin";

/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: { ketchup: "#c9240e", ember: "#6f0f06", mustard: "#ffb51c", cream: "#fdebd0", espresso: "#2a110a", leaf: "#1f4d2b" },
      fontFamily: { display: ["Anton", "Impact", "sans-serif"], sans: ['"Hanken Grotesk Variable"', "system-ui", "sans-serif"] }
    }
  },
  plugins: [
    // "side:" = enough width for the picture and the text next to each other, also on a phone held sideways.
    plugin(({ addVariant }) => addVariant("side", ["@media (min-width: 1024px)", "@media (min-width: 640px) and (max-width: 1023px) and (orientation: landscape)"]))
  ]
};
