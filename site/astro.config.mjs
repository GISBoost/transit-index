import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import { fileURLToPath } from 'node:url';

const r = (p) => fileURLToPath(new URL(p, import.meta.url));

// Components and tokens come from ../design (not copied, docs/06 §2). Bare imports in design/*.jsx
// ("react") must resolve to site/node_modules, because design/ has no node_modules of its own.
export default defineConfig({
  site: 'https://gisboost.github.io',
  base: '/transit-index/',
  trailingSlash: 'always',
  integrations: [react()],
  vite: {
    resolve: {
      alias: { '@design': r('../design'), react: r('./node_modules/react'), 'react-dom': r('./node_modules/react-dom') },
      dedupe: ['react', 'react-dom'],
    },
    server: { fs: { allow: [r('..')] } },
  },
});
