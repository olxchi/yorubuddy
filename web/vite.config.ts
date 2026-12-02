import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  plugins: [react()],
  // GitHub Pages serves the site at https://<user>.github.io/yorubuddy/, so the built
  // site's files live under /yorubuddy/. While developing (npm run dev) it stays at /.
  base: command === 'build' ? '/yorubuddy/' : '/',
}))
