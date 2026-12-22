import { defineConfig } from 'vite';
import preact from '@preact/preset-vite';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    preact(),
    VitePWA({
      registerType: 'prompt',
      injectRegister: false,
      includeAssets: ['favicon.svg', 'apple-touch-icon.png'],
      manifest: {
        name: 'Study', short_name: 'Study', description: 'Personal study platform',
        start_url: '/', scope: '/', display: 'standalone', orientation: 'any',
        background_color: '#f6f7f9', theme_color: '#ffffff',
        icons: [
          { src: '/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: '/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,woff2,ico}'],
        maximumFileSizeToCacheInBytes: 6 * 1024 * 1024,
        navigateFallback: '/index.html',
        cleanupOutdatedCaches: true,
        // the curriculum is never in the build; it lives in the learner's IndexedDB and Firestore
        runtimeCaching: [],
      },
    }),
  ],
  define: { __BUILD__: JSON.stringify(new Date().toISOString().slice(0, 16).replace('T', ' ')) },
  build: { target: 'es2020', sourcemap: false, chunkSizeWarningLimit: 1500 },
  server: { port: 5173 },
  test: { environment: 'jsdom', setupFiles: ['tests/setup.ts'] },
} as any);
