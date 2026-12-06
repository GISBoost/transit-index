// Design contract (docs/06 §2, §8): no browser needed. Run: npm test (after `npm run build`).
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const site = JSON.parse(fs.readFileSync(path.join(root, 'src/generated/site.json'), 'utf8'));
const walk = (d, out = []) => { for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); f.isDirectory() ? (f.name !== 'generated' && walk(p, out)) : out.push(p); } return out; };

test('no literal colours outside the tokens in site/src', () => {
  const bad = [];
  for (const f of walk(path.join(root, 'src')).filter((p) => /\.(astro|jsx|tsx|ts|css)$/.test(p))) {
    const t = fs.readFileSync(f, 'utf8');
    for (const m of t.matchAll(/#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(/g)) bad.push(`${path.relative(root, f)}: ${m[0]}`);
  }
  assert.deepEqual(bad, []);
});

test('speed classes: tokens in design/ match config/metrics.yaml (5 classes = 4 edges)', () => {
  const colors = fs.readFileSync(path.join(root, '../design/tokens/colors.css'), 'utf8');
  const tokens = new Set([...colors.matchAll(/--speed-(\d+)\s*:/g)].map((m) => Number(m[1])));
  assert.equal(tokens.size, site.speed_classes_kmh.length + 1);
  assert.ok(colors.includes('--speed-nodata'));
  const yaml = fs.readFileSync(path.join(root, '../config/metrics.yaml'), 'utf8');
  const edges = JSON.parse(yaml.match(/^speed_classes_kmh:\s*(\[[^\]]*\])/m)[1]);
  assert.deepEqual(site.speed_classes_kmh, edges);
});

test('placeholder: true in any published data file blocks the deploy (docs/06 §8)', () => {
  const dir = path.join(root, 'public/data', site.edition);
  const hit = walk(dir).filter((p) => p.endsWith('.json')).filter((p) => /"placeholder"\s*:\s*true/.test(fs.readFileSync(p, 'utf8')));
  assert.deepEqual(hit, []);
});

test('preliminary data are marked on every page (banner) when the edition is a draft', () => {
  const dist = path.join(root, 'dist');
  const pages = walk(dist).filter((p) => p.endsWith('.html'));
  assert.ok(pages.length >= 20, 'dist/ missing: run npm run build first');
  if (site.preliminary) for (const p of pages) assert.ok(fs.readFileSync(p, 'utf8').includes('Dane testowe'), p);
});

test('every city of the edition has a page and the home page links only to cities with data', () => {
  const dist = path.join(root, 'dist');
  for (const c of site.cities) assert.ok(fs.existsSync(path.join(dist, 'miasto', c.id, 'index.html')), c.id);
  const home = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
  for (const c of site.cities) assert.equal(home.includes(`/miasto/${c.id}/`), c.has_summary, c.id);
});

test('no third-party font or script hosts in the build (docs/06 §2 pt 3)', () => {
  const dist = path.join(root, 'dist');
  const bad = walk(dist).filter((p) => /\.(html|css|js)$/.test(p)).filter((p) => /fonts\.googleapis|fonts\.gstatic|unpkg\.com|cdn\.jsdelivr/.test(fs.readFileSync(p, 'utf8')));
  assert.deepEqual(bad, []);
});
