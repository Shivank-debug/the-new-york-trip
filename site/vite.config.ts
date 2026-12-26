import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwind from '@tailwindcss/vite';
import { BASE_PATH } from './site.config';

export default defineConfig({
  base: BASE_PATH,
  plugins: [react(), tailwind()],
  build: { target: 'es2022', chunkSizeWarningLimit: 1400 },
});
