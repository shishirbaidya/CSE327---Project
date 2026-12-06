import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The browser talks only to :5173. /api (JSON) and /uploads (item photos) are forwarded to FastAPI on :8000.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { '/api': 'http://localhost:8000', '/uploads': 'http://localhost:8000' } },
});
