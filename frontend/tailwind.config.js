/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          bg: "#0B0F19",
          card: "#111827",
          border: "#1F2937",
          hover: "#1E293B"
        },
        brand: {
          blue: "#3B82F6",
          cyan: "#06B6D4",
          red: "#EF4444",
          amber: "#F59E0B",
          emerald: "#10B981",
          purple: "#8B5CF6"
        }
      }
    },
  },
  plugins: [],
}
