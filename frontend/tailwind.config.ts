import type { Config } from 'tailwindcss';
const config: Config = {
  content: ['./app/**/*.{js,ts,jsx,tsx,mdx}', './components/**/*.{js,ts,jsx,tsx,mdx}'],
  theme: {
    extend: {
      colors: {
        ledger: '#F5F7F2', ink: '#1C2B1C', forest: '#1E4D2B',
        forestdark: '#133320', amber: '#D4882B', line: '#D0D8CC'
      },
      fontFamily: { display: ['"Merriweather"', 'serif'], body: ['"Inter"', 'sans-serif'], mono: ['"IBM Plex Mono"', 'monospace'] },
      borderRadius: { card: '10px' }
    }
  },
  plugins: []
};
export default config;
