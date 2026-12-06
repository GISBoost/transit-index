// Open Graph images per city (docs/06 §6): 1200x630 PNG rendered from the design tokens and the edition's summary.json.
// docs/06 names a Python script; this one is Node because it needs a browser engine for the self-hosted fonts and the
// design tokens (same Chromium as the tests). Output: public/og/<city>.png and default.png (not versioned).
// Every card carries the data flag: test data while the edition is a draft, "not ranked" for cities outside the ranking.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

const root = path.resolve(import.meta.dirname, '..');
const site = JSON.parse(fs.readFileSync(path.join(root, 'src/generated/site.json'), 'utf8'));
const out = path.join(root, 'public/og');
fs.mkdirSync(out, { recursive: true });

function findChromium() {
  if (process.env.PLAYWRIGHT_CHROMIUM) return process.env.PLAYWRIGHT_CHROMIUM;
  const base = path.join(os.homedir(), 'AppData/Local/ms-playwright');
  const dirs = fs.existsSync(base) ? fs.readdirSync(base).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse() : [];
  for (const d of dirs) { const p = path.join(base, d, 'chrome-win64', 'chrome.exe'); if (fs.existsSync(p)) return p; }
  return undefined;
}
const fu = (p) => pathToFileURL(p).href;
const fonts = ['hanken-grotesk-latin-400-normal', 'hanken-grotesk-latin-700-normal', 'hanken-grotesk-latin-ext-400-normal', 'hanken-grotesk-latin-ext-700-normal', 'archivo-narrow-latin-700-normal', 'archivo-narrow-latin-ext-700-normal'].map((f) => {
  const fam = f.startsWith('hanken') ? 'Hanken Grotesk' : 'Archivo Narrow';
  const pkg = f.startsWith('hanken') ? 'hanken-grotesk' : 'archivo-narrow';
  const w = f.includes('-400-') ? 400 : 700;
  const range = f.includes('latin-ext') ? 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF' : 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD';
  return `@font-face{font-family:"${fam}";font-weight:${w};src:url("${fu(path.join(root, 'node_modules/@fontsource', pkg, 'files', f + '.woff2'))}") format("woff2");unicode-range:${range}}`;
}).join('\n');
const tokens = ['colors', 'typography', 'spacing'].map((n) => `@import url("${fu(path.resolve(root, '../design/tokens', n + '.css'))}");`).join('\n');
const nf = (v) => Number(v).toLocaleString('pl-PL', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const esc = (x) => String(x).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

function card({ title, value, unit, caption, status }) {
  return `<!doctype html><meta charset="utf-8"><style>${tokens}\n${fonts}
  html,body{margin:0;width:1200px;height:630px;overflow:hidden}
  body{background:var(--paper);color:var(--ink);font-family:var(--font-sans);position:relative;border-top:16px solid var(--ink);box-sizing:border-box}
  .k{position:absolute;left:64px;top:48px;font:700 22px/1 var(--font-condensed);letter-spacing:.08em;text-transform:uppercase}
  .t{position:absolute;left:64px;top:104px;font:700 104px/0.95 var(--font-sans);letter-spacing:-0.04em;max-width:1000px}
  .v{position:absolute;left:64px;bottom:150px;display:flex;align-items:baseline;gap:18px}
  .v b{font:700 168px/0.85 var(--font-sans);letter-spacing:-0.045em;font-variant-numeric:tabular-nums}
  .v span{font:700 44px/1 var(--font-sans)}
  .c{position:absolute;left:64px;bottom:96px;font:400 26px/1.3 var(--font-sans);max-width:1000px}
  .s{position:absolute;left:64px;bottom:40px;font:700 20px/1 var(--font-condensed);letter-spacing:.08em;text-transform:uppercase;border:3px solid var(--ink);padding:8px 12px}
  .l{position:absolute;right:64px;bottom:40px;font:700 28px/1 var(--font-sans);letter-spacing:-0.03em}
  </style><div class="k">Transit Index · ${esc(site.window.from)} – ${esc(site.window.to)}</div><div class="t">${esc(title)}</div>
  ${value ? `<div class="v"><b>${esc(value)}</b><span>${esc(unit)}</span></div>` : ''}<div class="c">${esc(caption)}</div>
  <div class="s">${esc(status)}</div><div class="l">transit index</div>`;
}

const browser = await chromium.launch({ executablePath: findChromium(), args: ['--no-sandbox', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
const flag = site.preliminary ? 'Dane testowe · test data' : '';
const jobs = [{ id: 'default', title: 'Jak naprawdę jeździ komunikacja miejska', caption: `Jakość transportu publicznego w ${site.cities.length} miastach, z pozycji pojazdów`, status: flag || 'Transit Index' }];
for (const c of site.cities) {
  let v = null;
  const f = path.join(root, 'public/data', site.edition, c.id, 'summary.json');
  if (fs.existsSync(f)) v = JSON.parse(fs.readFileSync(f, 'utf8')).modes?.street;
  const statusPl = { ranked: 'w rankingu', limited: 'ograniczony', excluded: 'poza rankingiem' }[c.status];
  jobs.push({ id: c.id, title: c.name, value: v ? nf(v.speed_kmh) : '', unit: 'km/h', caption: v ? `Prędkość (wszystkie tryby, ΣL/ΣT), n = ${v.n_obs.toLocaleString('pl-PL')} · speed, all modes` : 'Brak obliczeń w tym przebiegu · not computed in this run',
    status: [statusPl, flag].filter(Boolean).join(' · ') });
}
for (const j of jobs) {
  const tmp = path.join(os.tmpdir(), `ti-og-${j.id}.html`); // file:// page: setContent (about:blank) may not load file:// fonts and tokens
  fs.writeFileSync(tmp, card(j));
  await page.goto(fu(tmp), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(out, j.id + '.png') });
}
await browser.close();
console.log(`og: ${jobs.length} images -> ${out}`);
