/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        forensic: {
          bg: '#0B0F10',
          sidebar: '#0F1416',
          surface: '#141B1E',
          surfaceAlt: '#0E1315',
          border: '#1F2C30',
          sage: '#10B981',
          lime: '#A3E635',
          cyan: '#22D3EE',
          text: '#F1F5F3',
          muted: '#94A3B8',
        },
      },
      boxShadow: {
        panel: '0 12px 32px -12px rgba(0, 0, 0, 0.6)',
        glowLime: '0 0 24px -6px rgba(163, 230, 53, 0.28)',
        glowCyan: '0 0 24px -6px rgba(34, 211, 238, 0.28)',
        glowEmerald: '0 0 24px -6px rgba(16, 185, 129, 0.28)',
      },
    },
  },
  plugins: [],
};
