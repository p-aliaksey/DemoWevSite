import type { Config } from 'tailwindcss'

const config: Config = {
  darkMode: ['class'],
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef5ff',
          100: '#d9e9ff',
          200: '#b3d3ff',
          300: '#85b6ff',
          400: '#5793ff',
          500: '#2f6dff', // primary blue
          600: '#234fe0',
          700: '#1b3db3',
          800: '#19378f',
          900: '#162f75'
        }
      },
      boxShadow: {
        soft: '0 8px 30px rgba(0,0,0,0.08)'
      }
    }
  },
  plugins: []
}

export default config


