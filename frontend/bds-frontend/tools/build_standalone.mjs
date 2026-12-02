import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import react from '@vitejs/plugin-react';
import { build } from 'vite';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const feRoot = path.resolve(__dirname, '..');
const outFile = path.resolve(feRoot, '..', 'datacrew-web.html');

const result = await build({
  root: feRoot,
  configFile: false,
  mode: 'production',
  plugins: [react()],
  define: {
    'process.env.NODE_ENV': '"production"',
    'import.meta.env.VITE_STANDALONE': '"1"',
  },
  build: {
    write: false,
    minify: 'esbuild',
    cssCodeSplit: false,
    assetsInlineLimit: 100000000,
    rollupOptions: {
      input: path.join(feRoot, 'src', 'main.jsx'),
      output: {
        format: 'iife',
        name: 'DataCrewApp',
        inlineDynamicImports: true,
      },
    },
  },
});

const outputs = Array.isArray(result) ? result.flatMap((r) => r.output) : result.output;
const jsCode = outputs
  .filter((o) => o.type === 'chunk')
  .map((o) => o.code)
  .join('\n')
  .replace(/<\/script>/gi, '<\\/script>');
const cssCode = outputs
  .filter((o) => o.type === 'asset' && o.fileName.endsWith('.css'))
  .map((o) => String(o.source))
  .join('\n')
  .replace(/<\/style>/gi, '<\\/style>');

const html = `<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Dự đoán giá nhà đất – DataCrew</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <style>${cssCode}</style>
  </head>
  <body>
    <div id="root"></div>
    <script>${jsCode}</script>
  </body>
</html>
`;

fs.writeFileSync(outFile, html, 'utf-8');
console.log(`Built standalone HTML: ${outFile} (${(Buffer.byteLength(html, 'utf-8') / 1024).toFixed(1)} KB)`);
