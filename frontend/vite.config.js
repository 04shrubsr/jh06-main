import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(),tailwindcss(),],
  server: {
    host: true,
    port: 5173, 
    strictPort: true,   // Fails if port is busy instead of picking a random one
    watch: {
      usePolling: true,
    },
  },
})
