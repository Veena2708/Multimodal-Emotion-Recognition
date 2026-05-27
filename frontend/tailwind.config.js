/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef6ff',
          100: '#d9e6ff',
          200: '#b7d2ff',
          300: '#82adff',
          400: '#4e86ff',
          500: '#2f68f7',
          600: '#2451c1',
          700: '#1f4392',
          800: '#1d3a7a',
          900: '#162d5b'
        }
      },
      boxShadow: {
        soft: '0 30px 65px rgba(33, 56, 94, 0.12)',
        glow: '0 20px 60px rgba(79, 145, 255, 0.18)'
      }
    }
  },
  plugins: []
};
