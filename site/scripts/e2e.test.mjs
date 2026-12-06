// Mobile, accessibility and budget checks (docs/prompts/2026-09-30-m5-agent.md tasks 1-2) on the built site (dist/).
// Uses playwright-core with an already installed Chromium (PLAYWRIGHT_CHROMIUM or ~/AppData/Local/ms-playwright). Run: npm run build && npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { chromium } from 'playwright-core';
import { preview } from 'astro';

const root = path.resolve(import.meta.dirname, '..');
const site = JSON.parse(fs.readFileSync(path.join(root, 'src/generated/site.json'), 'utf8'));
const cfg = site.site_cfg;
const out = path.join(root, 'test-results');
fs.mkdirSync(out, { recursive: true });
const BASE = '/transit-index/';
const PORT = 4399;
const withData = site.cities.find((c) => c.has_summary && c.tiles)?.id ?? 'lodz';
const noData = site.cities.find((c) => !c.has_summary)?.id;
const routes = ['', 'mapa/', `miasto/${withData}/`, ...(noData ? [`miasto/${noData}/`] : []), 'metodyka/', 'jakosc/', 'dane/', 'edycje/', 'en/', 'en/mapa/', `en/miasto/${withData}/`, 'en/metodyka/'];

function findChromium() {
  if (process.env.PLAYWRIGHT_CHROMIUM) return process.env.PLAYWRIGHT_CHROMIUM;
  const base = path.join(os.homedir(), 'AppData/Local/ms-playwright');
  const dirs = fs.existsSync(base) ? fs.readdirSync(base).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse() : [];
  for (const d of dirs) { const p = path.join(base, d, 'chrome-win64', 'chrome.exe'); if (fs.existsSync(p)) return p; }
  return undefined;
}

let server, browser;
test.before(async () => {
  server = await preview({ root, logLevel: 'error', server: { port: PORT, host: '127.0.0.1' } });
  browser = await chromium.launch({ executablePath: findChromium(), args: ['--no-sandbox'] });
});
test.after(async () => { await browser?.close(); await server?.stop(); });
const url = (r) => `http://127.0.0.1:${PORT}${BASE}${r}`;

async function ctx(w, h, extra = {}) {
  return browser.newContext({ viewport: { width: w, height: h }, isMobile: w < 800, hasTouch: w < 800, deviceScaleFactor: 2, ...extra });
}

for (const [w, h] of cfg.mobile_profiles) {
  test(`layout ${w}x${h}: no horizontal scroll, touch targets, text size, viewport meta, fonts`, async () => {
    const c = await ctx(w, h);
    const problems = [], small = [];
    for (const r of routes) {
      const p = await c.newPage();
      await p.goto(url(r), { waitUntil: 'networkidle' });
      if (r === 'mapa/') await p.waitForSelector('#map canvas');
      const res = await p.evaluate(({ minTouch, floor, soft }) => {
        const o = { overflow: document.documentElement.scrollWidth - innerWidth, viewport: !!document.querySelector('meta[name=viewport]'), touch: [], text: [], soft: 0 };
        const inline = (el) => el.tagName === 'A' && el.closest('p, li, figcaption, .small, label') && !el.closest('nav, .chip, table');
        for (const el of document.querySelectorAll('a, button, select, input, summary, [role=button]')) {
          const b = el.getBoundingClientRect();
          if (!b.width || !b.height || getComputedStyle(el).visibility === 'hidden' || inline(el)) continue;
          if (b.width < minTouch - 0.5 || b.height < minTouch - 0.5) o.touch.push(`${el.tagName}.${el.className} "${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 30)}" ${Math.round(b.width)}x${Math.round(b.height)}`);
        }
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        for (let n = walker.nextNode(); n; n = walker.nextNode()) {
          if (!n.textContent.trim()) continue;
          const el = n.parentElement; if (!el || el.closest('script, style, svg, .maplibregl-canvas, [aria-label*="GISBoost"]')) continue; // the design Logo credit is 10 px by design (reported in progress.md)
          if (!el.getClientRects().length) continue; // not rendered (display: none)
          const fs_ = parseFloat(getComputedStyle(el).fontSize);
          if (fs_ < floor) o.text.push(`${fs_}px "${n.textContent.trim().slice(0, 30)}"`);
          else if (fs_ < soft) o.soft++;
        }
        return o;
      }, { minTouch: cfg.budget.min_touch_px, floor: cfg.budget.min_text_px_floor, soft: cfg.budget.min_text_px });
      if (res.overflow > 0) problems.push(`${r}: horizontal overflow ${res.overflow}px`);
      if (!res.viewport) problems.push(`${r}: no viewport meta`);
      if (res.touch.length) problems.push(`${r}: touch targets < ${cfg.budget.min_touch_px}px: ${[...new Set(res.touch)].slice(0, 6).join('; ')}`);
      if (res.text.length) problems.push(`${r}: text < ${cfg.budget.min_text_px_floor}px: ${[...new Set(res.text)].slice(0, 4).join('; ')}`);
      if (res.soft) small.push(`${r}: ${res.soft} text nodes between ${cfg.budget.min_text_px_floor} and ${cfg.budget.min_text_px}px`);
      if (w === 390) for (const theme of ['day', 'night']) {
        await p.evaluate((t) => { t === 'night' ? document.documentElement.setAttribute('data-theme', 'night') : document.documentElement.removeAttribute('data-theme'); window.dispatchEvent(new Event('ti-theme')); }, theme);
        await p.waitForTimeout(400);
        await p.screenshot({ path: path.join(out, `${r.replace(/\//g, '_') || 'home'}-${theme}-390.png`), fullPage: true });
      }
      await p.close();
    }
    await c.close();
    if (small.length) console.log(`  [info ${w}x${h}] text below ${cfg.budget.min_text_px}px (design tokens: tags, kickers, table heads):\n   ` + small.join('\n   '));
    assert.deepEqual(problems, []);
  });
}

test('polish characters render in every font of the stack', async () => {
  const c = await ctx(1280, 800); const p = await c.newPage();
  await p.goto(url(''), { waitUntil: 'networkidle' });
  const ok = await p.evaluate(async () => {
    const s = 'Zażółć gęślą jaźń, ĄĆĘŁŃÓŚŹŻ';
    const r = {};
    for (const f of ['400 16px "Hanken Grotesk"', '700 16px "Hanken Grotesk"', '400 16px "Archivo Narrow"', '700 16px "Archivo Narrow"']) { const l = await document.fonts.load(f, s); r[f] = l.length > 0 && document.fonts.check(f, s); }
    return r;
  });
  await c.close();
  assert.deepEqual(Object.values(ok), [true, true, true, true], JSON.stringify(ok));
});

test('map: non-zero height on phones, segments drawn, click shows details, URL state survives reload, table view', async () => {
  for (const [w, h] of [[360, 740], [390, 844]]) {
    const c = await ctx(w, h); const p = await c.newPage();
    await p.goto(url(`mapa/?miasto=${withData}&pasmo=pm`), { waitUntil: 'networkidle' });
    await p.waitForSelector('#map canvas');
    const box = await p.locator('#map').boundingBox();
    assert.ok(box.height > 300 && box.width > w * 0.8, `map box ${JSON.stringify(box)} at ${w}`);
    await p.waitForFunction(() => window.__tiMap && window.__tiMap.loaded(), null, { timeout: 15000 });
    const n = await p.evaluate(() => window.__tiMap.queryRenderedFeatures({ layers: ['seg-ok'] }).length);
    assert.ok(n > 100, `rendered segments ${n}`);
    await p.locator('#map').scrollIntoViewIfNeeded();
    // html has scroll-behavior: smooth: wait until the scroll position stops changing before computing the tap point
    await p.evaluate(() => new Promise((res) => { let last = -1, n = 0; const t = () => { if (scrollY === last) { if (++n > 5) return res(); } else { n = 0; last = scrollY; } requestAnimationFrame(t); }; t(); }));
    // tap one drawn segment
    const pt = await p.evaluate(() => { const m = window.__tiMap; const f = m.queryRenderedFeatures({ layers: ['seg-ok'] })[0]; const g = f.geometry.coordinates; const ll = Array.isArray(g[0][0]) ? g[0][Math.floor(g[0].length / 2)] : g[Math.floor(g.length / 2)]; const q = m.project(ll); const r = m.getCanvas().getBoundingClientRect(); const vv = window.visualViewport; /* touch input is relative to the visual viewport, which emulation may offset from the layout viewport */ return { x: r.left + q.x - vv.offsetLeft, y: r.top + q.y - vv.offsetTop, inView: r.top + q.y > 0 && r.top + q.y < innerHeight }; });
    assert.ok(pt.inView, `segment point outside the viewport: ${JSON.stringify(pt)}`);
    await p.touchscreen.tap(pt.x, pt.y);
    await p.waitForSelector('.maplibregl-popup', { timeout: 5000 });
    for (const sel of ['.maplibregl-ctrl-zoom-in', '.maplibregl-ctrl-zoom-out']) { const b = await p.locator(sel).boundingBox(); assert.ok(b.width >= 44 && b.height >= 44, `${sel} ${b.width}x${b.height}`); }
    await p.reload({ waitUntil: 'networkidle' });
    assert.equal(await p.locator('select').first().inputValue(), withData);
    assert.equal(await p.locator('select').nth(1).inputValue(), 'pm');
    await p.getByRole('button', { name: 'Widok tabelaryczny' }).click();
    await p.waitForSelector('table.data tbody tr');
    assert.ok((await p.locator('table.data tbody tr').count()) > 10);
    await c.close();
  }
});

test('accessibility (axe, WCAG 2 A/AA) in day and night editions', async () => {
  const axe = fs.readFileSync(path.join(root, 'node_modules/axe-core/axe.min.js'), 'utf8');
  const c = await ctx(1280, 900); const bad = [];
  for (const theme of ['day', 'night']) for (const r of routes) {
    const p = await c.newPage();
    await p.addInitScript((t) => { try { localStorage.setItem('ti-theme', t); } catch (e) { /* ignore */ } }, theme);
    await p.goto(url(r), { waitUntil: 'networkidle' });
    if (r === 'mapa/') await p.waitForSelector('#map canvas');
    await p.addScriptTag({ content: axe });
    const res = await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa'], resultTypes: ['violations'] }));
    for (const v of res.violations) bad.push(`${theme} ${r || 'home'}: ${v.id} (${v.impact}) x${v.nodes.length} e.g. ${v.nodes[0].target.join(' ')}`);
    await p.close();
  }
  await c.close();
  fs.writeFileSync(path.join(out, 'axe.txt'), bad.join('\n'));
  assert.deepEqual(bad, []);
});

test('no console errors, warnings or failed requests on the main routes (both languages)', async () => {
  const c = await ctx(1280, 800); const bad = [];
  for (const r of ['', 'en/', 'mapa/', 'en/mapa/', `miasto/${withData}/`, `en/miasto/${withData}/`]) {
    const p = await c.newPage();
    p.on('console', (m) => { if (['error', 'warning'].includes(m.type())) bad.push(`${r}: ${m.type()} ${m.text().slice(0, 160)}`); });
    p.on('response', (x) => { if (x.status() >= 400) bad.push(`${r}: ${x.status()} ${x.url()}`); });
    await p.goto(url(r), { waitUntil: 'networkidle' }); await p.waitForTimeout(2000);
    await p.close();
  }
  await c.close();
  assert.deepEqual(bad, []);
});

test('reduced motion: composition is drawn statically, GSAP is not fetched, nothing animates', async () => {
  const c = await ctx(1280, 800, { reducedMotion: 'reduce' }); const p = await c.newPage();
  const reqs = []; p.on('request', (r) => reqs.push(r.url()));
  await p.goto(url(''), { waitUntil: 'networkidle' });
  await p.waitForTimeout(1500);
  assert.equal(await p.evaluate(() => document.getAnimations().length), 0);
  assert.ok((await p.locator('#journey path').count()) > 10, 'static journey composition missing');
  assert.equal(await p.evaluate(() => [...document.querySelectorAll('#journey path')].filter((e) => e.style.strokeDashoffset && e.style.strokeDashoffset !== '0px').length), 0, 'a path is still hidden (dash offset)');
  assert.deepEqual(reqs.filter((u) => /gsap|ScrollTrigger/.test(u)), []);
  await c.close();
});

test('motion allowed: journey is built and uses transform/opacity/stroke-dashoffset only', async () => {
  const c = await ctx(1280, 800); const p = await c.newPage();
  await p.goto(url(''), { waitUntil: 'networkidle' });
  await p.waitForTimeout(2500);
  assert.ok((await p.locator('#journey path').count()) > 10);
  const props = await p.evaluate(() => { const s = new Set(); for (const e of document.querySelectorAll('#journey *')) for (const k of ['strokeDashoffset', 'opacity']) if (e.style[k]) s.add(k); return [...s]; });
  assert.ok(props.every((k) => ['strokeDashoffset', 'opacity'].includes(k)), JSON.stringify(props));
  await c.close();
});

test('JS budget of the ranking page `/` (report; fails only when budget.enforce is true) and mobile 4G / CPU x4 vitals', async () => {
  const reports = {};
  for (const r of ['', 'mapa/', `miasto/${withData}/`]) {
    const c = await ctx(390, 844); const p = await c.newPage();
    const cdp = await c.newCDPSession(p);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    const js = [], other = [];
    p.on('response', async (resp) => {
      const u = new URL(resp.url()).pathname; try {
        if (/\.js$/.test(u)) js.push([u.split('/').pop(), await resp.body()]);
        else if (/\.(woff2?|css|pmtiles|json|gz)$/.test(u)) other.push([u.split('/').pop(), Number(resp.headers()['content-length'] || 0)]);
      } catch (e) { /* range or redirect */ }
    });
    await p.addInitScript(() => {
      window.__v = { lcp: 0, cls: 0, tbt: 0 };
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__v.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__v.cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__v.tbt += Math.max(0, e.duration - 50); }).observe({ type: 'longtask', buffered: true });
    });
    await p.goto(url(r), { waitUntil: 'networkidle' });
    await p.waitForTimeout(1500);
    const v = await p.evaluate(() => window.__v);
    const rows = js.map(([n, b]) => ({ file: n, raw: b.length, gzip: zlib.gzipSync(b, { level: 9 }).length, brotli: zlib.brotliCompressSync(b).length }));
    const sum = (k) => rows.reduce((a, x) => a + x[k], 0);
    const deferred = rows.filter((x) => /^(journey|gsap|ScrollTrigger)\./.test(x.file)).reduce((a, x) => a + x.gzip, 0); // scroll journey (GSAP), loaded after first paint
    reports['/' + r] = { files: rows, total: { raw: sum('raw'), gzip: sum('gzip'), brotli: sum('brotli') }, deferred_animation_gzip: deferred, initial_gzip: sum('gzip') - deferred, vitals_4g_cpu4x: { lcp_ms: Math.round(v.lcp), cls: +v.cls.toFixed(4), tbt_ms_proxy: Math.round(v.tbt) }, other_requests: other };
    console.log(`  JS on /${r}: ${(sum('gzip') / 1024).toFixed(1)} kB gzip (initial ${((sum('gzip') - deferred) / 1024).toFixed(1)} + deferred animation ${(deferred / 1024).toFixed(1)}), ${(sum('brotli') / 1024).toFixed(1)} kB brotli; LCP ${Math.round(v.lcp)} ms, CLS ${v.cls.toFixed(4)}, TBT~${Math.round(v.tbt)} ms`);
    await c.close();
  }
  const report = { budget_gzip_kb_ranking_page: cfg.budget.js_gzip_kb_ranking_page, note: 'Playwright/Chromium with CDP throttling (150 ms RTT, 1.6 Mbit/s down, CPU x4); a proxy, not Lighthouse. Single run.', pages: reports };
  fs.writeFileSync(path.join(out, 'budget.json'), JSON.stringify(report, null, 1));
  if (cfg.budget.enforce) assert.ok(reports['/'].initial_gzip / 1024 <= cfg.budget.js_gzip_kb_ranking_page && reports['/'].total.gzip / 1024 <= cfg.budget.js_gzip_kb_total_with_animation);
  assert.ok(reports['/'].total.gzip > 0);
});
