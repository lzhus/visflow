import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:5180',
      '/ws': { target: 'ws://localhost:5180', ws: true },
    }
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  }
})
