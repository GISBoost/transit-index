// Build-time helpers: edition data are read from public/data/<edition>/ (site_prepare.py), never invented here.
import fs from 'node:fs';
import path from 'node:path';
import site from '../generated/site.json';

export { site };
export type City = (typeof site.cities)[number];
export const BASE: string = import.meta.env.BASE_URL;
export const href = (p: string) => BASE + p.replace(/^\//, '');
export const dataUrl = (p: string) => href(`data/${site.edition}/${p}`);
// import.meta.url points into dist/ during the build, so resolve from the project root (astro runs with cwd = site/)
const root = path.resolve(process.cwd(), 'public', 'data', site.edition);
export const dataPath = (p: string) => path.join(root, p);
export const readText = (p: string) => fs.readFileSync(dataPath(p), 'utf8');
export const readJson = <T = any>(p: string): T => JSON.parse(readText(p));
export const exists = (p: string) => fs.existsSync(dataPath(p));

// Polish number formatting (design/readme.md CONTENT FUNDAMENTALS): decimal comma, "−" for minus, tabular figures in CSS.
export const nf = (v: number | null | undefined, d = 1) => {
  if (v == null || Number.isNaN(Number(v))) return 'n/d';
  const s = Number(v).toLocaleString('pl-PL', { minimumFractionDigits: d, maximumFractionDigits: d });
  return (/^-0([,.]0+)?$/.test(s) ? s.slice(1) : s).replace('-', '−'); // no "−0"
};
export const pct = (share: number | null | undefined, d = 1) => (share == null ? 'n/d' : nf(share * 100, d) + '%');

export function csv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (c !== '\r') cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const [head, ...body] = rows;
  return body.filter((r) => r.length === head.length).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

export const STATUS_PL: Record<string, string> = { ranked: 'w rankingu', limited: 'ograniczony', excluded: 'poza rankingiem' };
export const REASON_PL: Record<string, string> = {
  too_few_days: 'za mało ważnych dni w oknie',
  low_crossing_rate: 'zbyt rzadko udaje się odtworzyć przejazdy (niski udział pasujących kursów)',
  feed_defect: 'znana wada feedu',
  no_trip_id: 'feed bez identyfikatorów kursów',
  low_network_coverage: 'za małe pokrycie sieci pomiarami',
  recording_window_gap: 'luki w nagraniu',
  method_mismatch: 'niezgodna wersja metody',
  operator_dispute: 'spór z operatorem',
  no_area_definition: 'brak granicy obszaru miasta',
};
export const DAY_REASON_PL: Record<string, string> = {
  holiday: 'święto', school_break: 'przerwa szkolna', no_tidy: 'brak danych dnia', no_static: 'brak rozkładu na ten dzień',
  static_not_valid: 'rozkład nieobowiązujący w tym dniu', recording_gap: 'luka w nagraniu', low_crossing_rate: 'niski udział pasujących kursów',
  low_trip_count: 'za mało kursów', speed_outlier: 'prędkość odbiega od mediany dni',
};
export const MODE_PL: Record<string, string> = { street: 'łącznie', bus: 'autobusy', tram: 'tramwaje' };
export const BAND_PL: Record<string, string> = { all_day: 'cały dzień', am_peak: 'szczyt poranny', midday: 'międzyszczyt', pm_peak: 'szczyt popołudniowy', evening: 'wieczór' };
export const hh = (h: number) => String(h).padStart(2, '0') + ':00';
export const bandHours = (b: string) => {
  const hs = (site.bands as Record<string, number[]>)[b];
  return hs ? `${hh(Math.min(...hs))}–${hh(Math.max(...hs) + 1)}` : '06:00–22:00';
};
export const dateRange = () => `${site.window.from}–${site.window.to}`;
