/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#17212b',
        field: '#f5f7f9',
        brand: '#136f63',
        accent: '#c56a2a'
      }
    }
  },
  plugins: []
};
