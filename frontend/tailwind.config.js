/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: { DEFAULT: '#102b33', deep: '#0b2027' },
        emerald: { DEFAULT: '#16845b', bright: '#35c58b', soft: '#e9f6ef' },
        ink: '#142b32',
        muted: '#64777c',
        surface: '#f6f9f7',
      },
      maxWidth: { content: '1160px' },
    },
  },
  plugins: [],
}
