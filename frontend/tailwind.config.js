/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#e0ffff',
          100: '#b3ffff',
          200: '#66ffff',
          300: '#00ffff',
          400: '#00f0ff',
          500: '#00ccdd',
          600: '#00a8cc',
          700: '#0080aa',
          800: '#005888',
          900: '#003566',
        },
        neon: {
          green: '#39ff14',
          cyan: '#00f0ff',
          purple: '#cc00ff',
          pink: '#ff0099',
          yellow: '#fff700',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
    },
  },
  plugins: [],
}
