import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/upload': 'http://backend:5000',
      '/health': 'http://backend:5000',
      '/posts': 'http://backend:5000',
      '/comments': 'http://backend:5000',
      '/dashboard': 'http://backend:5000',
      '/analysis': 'http://backend:5000',
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test-setup.js',
  },
});
