/// <reference types="vitest/config" />
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync } from 'node:fs';

const pkg = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8'));

export default defineConfig({
  plugins: [react()],
  base: './',
  define: {
    __APP_VERSION__: JSON.stringify(pkg.version),
    __APP_BUILD__: JSON.stringify(process.env.GITHUB_RUN_NUMBER ?? 'local'),
    __APP_COMMIT__: JSON.stringify((process.env.GITHUB_SHA ?? '').slice(0, 7) || 'local'),
  },
  // O design system mora em ../design e é importado direto de lá.
  server: { fs: { allow: ['..'] } },
  build: { target: 'es2022', sourcemap: true },
  test: { environment: 'jsdom', setupFiles: ['./src/test/setup.ts'] },
});
