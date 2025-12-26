import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 11001,
    proxy: {
      '/api': {
        target: 'http://localhost:11000',
        changeOrigin: true
      },
      '/ws': {
        target: 'ws://localhost:11000',
        ws: true
      }
    }
  }
})
