/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        mt: {
          bg: "#070B18",
          bg2: "#0B1224",
          sidebar: "#0A1020",
          panel: "#101A30",
          elevated: "#15213A",
          blue: "#3B82F6",
          cyan: "#22D3EE",
          violet: "#8B5CF6",
          magenta: "#C084FC",
          success: "#10B981",
          warning: "#F59E0B",
          danger: "#EF4444",
          text: "#F1F5F9",
          muted: "#94A3B8",
          border: "#24324B",
        },
      },
      fontFamily: {
        sans: ["Inter", "IBM Plex Sans Arabic", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
