import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

export default defineConfig({
  base: './',
  plugins: [viteSingleFile()],
  server: { fs: { allow: ['..'] } }, // docs/*.md live one level up
  worker: { format: 'es', plugins: () => [] },
  test: {
    include: ['tests/**/*.test.js'],
    // only with --coverage (npm run coverage: golden tests only, i.e. what fuzz_parity.py can see)
    coverage: {
      provider: 'v8',
      include: ['src/core/**', 'src/handlers/**', 'src/render/text.js'],
      reporter: ['text', 'json-summary'],
      reportsDirectory: 'coverage',
    },
  },
});
