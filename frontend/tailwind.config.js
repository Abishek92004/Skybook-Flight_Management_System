/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'electric-blue': '#00d4ff',
        'purple': '#7c3aed',
      },
      backdropBlur: {
        xs: '2px',
      }
    },
  },
  plugins: [],
}
