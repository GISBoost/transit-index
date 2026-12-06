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

// Number formatting (design/readme.md CONTENT FUNDAMENTALS): decimal comma in PL, point in EN, "−" for minus, tabular figures in CSS.
export type Lang = 'pl' | 'en';
export const nf = (v: number | null | undefined, d = 1, lang: Lang = 'pl') => {
  if (v == null || Number.isNaN(Number(v))) return lang === 'en' ? 'n/a' : 'n/d';
  const s = Number(v).toLocaleString(lang === 'en' ? 'en-GB' : 'pl-PL', { minimumFractionDigits: d, maximumFractionDigits: d });
  return (/^-0([,.]0+)?$/.test(s) ? s.slice(1) : s).replace('-', '−'); // no "−0"
};
export const pct = (share: number | null | undefined, d = 1, lang: Lang = 'pl') => (share == null ? nf(null) : nf(share * 100, d, lang) + '%');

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


// Polish / English wording of codes (the data files carry codes only). Dimension names are provisional until D14 (docs/08).
const D = {
  pl: {
    status: { ranked: 'w rankingu', limited: 'ograniczony', excluded: 'poza rankingiem' } as Record<string, string>,
    reason: {
      too_few_days: 'za mało ważnych dni w oknie', low_crossing_rate: 'zbyt rzadko udaje się odtworzyć przejazdy (niski udział pasujących kursów)', feed_defect: 'znana wada feedu',
      no_trip_id: 'feed bez identyfikatorów kursów', low_network_coverage: 'za małe pokrycie sieci pomiarami', recording_window_gap: 'luki w nagraniu', method_mismatch: 'niezgodna wersja metody',
      operator_dispute: 'spór z operatorem', no_area_definition: 'brak granicy obszaru miasta',
    } as Record<string, string>,
    dayReason: {
      holiday: 'święto', school_break: 'przerwa szkolna', no_tidy: 'brak danych dnia', no_static: 'brak rozkładu na ten dzień', static_not_valid: 'rozkład nieobowiązujący w tym dniu',
      recording_gap: 'luka w nagraniu', low_crossing_rate: 'niski udział pasujących kursów', low_trip_count: 'za mało kursów', speed_outlier: 'prędkość odbiega od mediany dni',
    } as Record<string, string>,
    mode: { street: 'łącznie', bus: 'autobusy', tram: 'tramwaje' } as Record<string, string>,
    band: { all_day: 'cały dzień', am_peak: 'szczyt poranny', midday: 'międzyszczyt', pm_peak: 'szczyt popołudniowy', evening: 'wieczór' } as Record<string, string>,
  },
  en: {
    status: { ranked: 'ranked', limited: 'limited', excluded: 'not ranked' } as Record<string, string>,
    reason: {
      too_few_days: 'too few valid days in the window', low_crossing_rate: 'trips are rarely reconstructed (low share of matched trips)', feed_defect: 'known feed defect',
      no_trip_id: 'feed without trip identifiers', low_network_coverage: 'network coverage by measurements too low', recording_window_gap: 'gaps in the recording', method_mismatch: 'method version mismatch',
      operator_dispute: 'dispute with the operator', no_area_definition: 'no city boundary defined',
    } as Record<string, string>,
    dayReason: {
      holiday: 'public holiday', school_break: 'school break', no_tidy: 'no data for the day', no_static: 'no timetable for the day', static_not_valid: 'timetable not valid on that day',
      recording_gap: 'recording gap', low_crossing_rate: 'low share of matched trips', low_trip_count: 'too few trips', speed_outlier: 'speed deviates from the median of days',
    } as Record<string, string>,
    mode: { street: 'all modes', bus: 'buses', tram: 'trams' } as Record<string, string>,
    band: { all_day: 'all day', am_peak: 'morning peak', midday: 'midday', pm_peak: 'afternoon peak', evening: 'evening' } as Record<string, string>,
  },
};
export const hh = (h: number) => String(h).padStart(2, '0') + ':00';
export const bandHours = (b: string) => {
  const hs = (site.bands as Record<string, number[]>)[b];
  return hs ? `${hh(Math.min(...hs))}–${hh(Math.max(...hs) + 1)}` : '06:00–22:00';
};
export const dateRange = () => `${site.window.from}–${site.window.to}`;

/** Per-language helpers for a page: L(pl, en) picks the text, plus formatters, links and code dictionaries. */
export function mk(lang: Lang) {
  const d = D[lang];
  return {
    lang,
    L: (pl: string, en: string) => (lang === 'en' ? en : pl),
    nf: (v: number | null | undefined, dd = 1) => nf(v, dd, lang),
    pct: (v: number | null | undefined, dd = 1) => pct(v, dd, lang),
    href: (p = '') => href((lang === 'en' ? 'en/' : '') + p.replace(/^\//, '')),
    alt: (p = '') => href((lang === 'en' ? '' : 'en/') + p.replace(/^\//, '')),
    status: (x: string) => d.status[x] ?? x, reason: (x: string) => d.reason[x] ?? x, dayReason: (x: string) => d.dayReason[x] ?? x,
    mode: (x: string) => d.mode[x] ?? x, band: (x: string) => d.band[x] ?? x,
  };
}
