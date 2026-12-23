import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],

  // Explicitly declare public dir (default, but makes intent clear)
  publicDir: 'public',

  build: {
    // Target modern browsers — aligns with Dexie v4 and React 19 requirements
    target: 'es2020',

    // Warn when any chunk exceeds 600 kB (current JS bundle ~520 kB)
    chunkSizeWarningLimit: 600,

    // Hidden source maps — readable in DevTools, not publicly listed
    sourcemap: 'hidden',

    rollupOptions: {
      output: {
        // Rolldown/Vite 8 requires manualChunks as a function
        manualChunks(id) {
          if (id.includes('node_modules/react') || id.includes('node_modules/react-dom')) {
            return 'vendor'
          }
          if (id.includes('node_modules/dexie')) return 'dexie'
          if (id.includes('node_modules/fuse.js')) return 'fuse'
          if (id.includes('node_modules/date-fns')) return 'dates'
        },
      },
    },
  },
})
