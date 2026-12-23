/**
 * Mirror of the DESIGN.md token set for any tooling that still reads a
 * config file. The authoritative source is the `@theme` block in
 * src/index.css (Tailwind v4) — keep both in sync; add no values here
 * that DESIGN.md does not define.
 */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['"DM Serif Display"', '"Source Serif 4"', 'Georgia', '"Times New Roman"', 'serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
        deva: ['"Noto Serif Devanagari"', '"Nirmala UI"', 'Mangal', 'serif'],
      },
      colors: {
        paper: { DEFAULT: '#FBFAF7', 2: '#F4F1E8' },
        oat: '#E9E2D2',
        ink: { DEFAULT: '#15140F', 2: '#5A554A', 3: '#8A8377' },
        rule: '#DED6C6',
        clay: { DEFAULT: '#B04A2C', deep: '#8B3720' },
        status: {
          draft: '#8A8377',
          sent: '#15140F',
          awaiting: '#B04A2C',
          replied: '#46664A',
          closed: '#5A554A',
        },
        tint: {
          draft: '#F4F1E8',
          sent: '#FBFAF7',
          awaiting: '#F9F1ED',
          replied: '#EDF1EC',
          closed: '#F0EDE6',
        },
      },
      borderRadius: {
        xs: '2px',
        sm: '3px',
        full: '999px',
      },
    },
  },
  plugins: [],
}
