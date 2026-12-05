/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        grass: "#75A947",
        forest: "#315B35",
        "deep-green": "#203D2B",
        gold: "#F5BD45",
        "dark-gold": "#B77B25",
        wood: "#70452B",
        "light-wood": "#A66B3D",
        stone: "#85898B",
        elixir: "#B65BDF",
        "dark-elixir": "#57234F",
        sky: "#55B9E8",
        "battle-red": "#D84B42",
        parchment: "#F7EED7",
        "parchment-dark": "#E8D9B5",
        ink: "#352012",
      },
      fontFamily: {
        display: ['"Lilita One"', 'cursive'],
        banner: ['"Bungee"', 'cursive'],
        sans: ['"Nunito"', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        "coc-panel": "0 6px 0 rgba(20, 34, 22, 0.55), 0 10px 24px rgba(0,0,0,0.35)",
        "coc-gold": "0 4px 0 #8F5B12, 0 6px 14px rgba(0,0,0,0.35)",
        "coc-stone": "0 4px 0 #55595B, 0 6px 12px rgba(0,0,0,0.3)",
        "coc-red": "0 4px 0 #8F251F, 0 6px 12px rgba(0,0,0,0.35)",
        "coc-green": "0 4px 0 #1E3E22, 0 6px 12px rgba(0,0,0,0.3)",
        "coc-inset": "inset 0 2px 5px rgba(0,0,0,0.35)",
      },
    },
  },
  plugins: [],
};
