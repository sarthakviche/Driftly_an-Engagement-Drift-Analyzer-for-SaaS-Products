/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      colors: {
        // Neutral base
        surface: {
          0:  "#ffffff",
          50: "#f8f9fa",
          100:"#f1f3f5",
          200:"#e9ecef",
          300:"#dee2e6",
          400:"#ced4da",
          500:"#adb5bd",
          600:"#868e96",
          700:"#495057",
          800:"#343a40",
          900:"#212529",
        },
        // Brand accent — a professional slate-blue
        brand: {
          50:  "#eef2ff",
          100: "#e0e7ff",
          200: "#c7d2fe",
          300: "#a5b4fc",
          400: "#818cf8",
          500: "#6366f1",
          600: "#4f46e5",
          700: "#4338ca",
          800: "#3730a3",
          900: "#312e81",
        },
        // Status colors
        active:   { DEFAULT: "#10b981", light: "#d1fae5" },
        decline:  { DEFAULT: "#f59e0b", light: "#fef3c7" },
        risk:     { DEFAULT: "#ef4444", light: "#fee2e2" },
      },
    },
  },
  plugins: [],
};
