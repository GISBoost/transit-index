import React, { useEffect, useMemo, useRef, useState } from 'react';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';
import { SpeedLegend } from '@design/components/data/SpeedLegend.jsx';

// Map island (docs/06 §4): PMTiles over HTTP range requests, colours read from the design tokens at runtime
// (CSS custom properties, never literals), state in the URL (?miasto=&pasmo=&h=), table view as the non-WebGL alternative.
const BAND_KEY = { am: 'am_peak', mid: 'midday', pm: 'pm_peak', eve: 'evening' };
const HOURS = Array.from({ length: 16 }, (_, i) => i + 6);
const pad = (h) => String(h).padStart(2, '0');
const nfl = (lang) => (v, d = 1) => (v == null ? (lang === 'en' ? 'n/a' : 'n/d') : Number(v).toLocaleString(lang === 'en' ? 'en-GB' : 'pl-PL', { minimumFractionDigits: d, maximumFractionDigits: d }).replace('-', '−'));
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const esc = (x) => String(x).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function speedStep(field, classes) {
  const stops = [css('--speed-1')];
  classes.forEach((edge, i) => stops.push(edge, css('--speed-' + (i + 2))));
  return ['case', ['==', ['typeof', ['get', field]], 'number'], ['step', ['get', field], ...stops], css('--speed-nodata')];
}
const widthExpr = () => ['interpolate', ['linear'], ['zoom'], 8, 0.6, 12, 1.6, 15, 4];
const offsetExpr = () => ['interpolate', ['linear'], ['zoom'], 12, 0.8, 15, 3];

function buildStyle(city, cfg, band, hour) {
  const sources = { segments: { type: 'vector', url: 'pmtiles://' + cfg.dataBase + city.tiles, attribution: cfg.t.dataAttr + esc(city.attribution.source) } };
  const layers = [{ id: 'bg', type: 'background', paint: { 'background-color': css('--map-base') } }];
  if (city.basemap) {
    sources.base = { type: 'vector', url: 'pmtiles://' + cfg.dataBase + city.basemap, attribution: '© OpenStreetMap contributors (ODbL), Protomaps' };
    const road = (id, kinds, w) => ({ id, type: 'line', source: 'base', 'source-layer': 'roads', filter: ['in', ['get', 'kind'], ['literal', kinds]],
      layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': css('--map-street'), 'line-width': ['interpolate', ['exponential', 1.6], ['zoom'], 8, w * 0.3, 15, w * 4] } });
    layers.push({ id: 'water', type: 'fill', source: 'base', 'source-layer': 'water', filter: ['==', '$type', 'Polygon'], paint: { 'fill-color': css('--paper-3') } },
      road('roads-minor', ['minor_road', 'other'], 0.5), road('roads-medium', ['medium_road'], 0.8), road('roads-major', ['major_road', 'highway'], 1.2));
  }
  const base = { type: 'line', source: 'segments', 'source-layer': cfg.layer, layout: { 'line-cap': 'butt' } };
  if (hour) {
    // hourly fields exist only for cells with q = ok (missing field = no data)
    layers.push({ ...base, id: 'seg-none', paint: { 'line-color': css('--speed-nodata'), 'line-width': widthExpr(), 'line-offset': offsetExpr() } },
      { ...base, id: 'seg-ok', filter: ['has', 'v_h' + pad(hour)], paint: { 'line-color': speedStep('v_h' + pad(hour), cfg.classes), 'line-width': widthExpr(), 'line-offset': offsetExpr() } });
  } else {
    const field = 'v_' + band, qf = 'q_' + band, color = speedStep(field, cfg.classes);
    layers.push({ ...base, id: 'seg-none', filter: ['==', ['get', qf], 'none'], paint: { 'line-color': css('--speed-nodata'), 'line-width': widthExpr(), 'line-offset': offsetExpr() } },
      { ...base, id: 'seg-thin', filter: ['==', ['get', qf], 'thin'], paint: { 'line-color': color, 'line-width': widthExpr(), 'line-offset': offsetExpr(), 'line-dasharray': [2, 1.5] } },
      { ...base, id: 'seg-ok', filter: ['==', ['get', qf], 'ok'], paint: { 'line-color': color, 'line-width': widthExpr(), 'line-offset': offsetExpr() } });
  }
  return { version: 8, sources, layers };
}

function popupHtml(p, band, hour, cfg) {
  const t = cfg.t, nf = nfl(cfg.lang);
  const v = (k) => (p[k] == null || p[k] === 'null' ? 'n/d' : nf(p[k], k === 'length_m' ? 0 : 1));
  let speed;
  if (hour) speed = p['v_h' + pad(hour)] == null ? t.noMedianTpl.replace('{h}', pad(hour)) : `${v('v_h' + pad(hour))} km/h ${t.at} ${pad(hour)}:00`;
  else {
    const q = p['q_' + band];
    speed = q === 'none' ? `<em>${t.noObsInBand}: ${t.band[band]}</em>` : `${v('v_' + band)} km/h [${esc(q)}], ${t.bandWord}: ${t.band[band]}`;
  }
  const routes = (() => { try { return JSON.parse(p.routes).join(', '); } catch (e) { return String(p.routes); } })();
  return `<strong>${esc(p.from_name)} → ${esc(p.to_name)}</strong><br>${t.mode}: ${esc(p.mode === 'tram' ? t.tram : t.busWord)}<br>${t.lines}: ${esc(routes)}<br>${t.length}: ${v('length_m')} m<br>${t.speedMedian}: ${speed}<br>${t.band.all}: n = ${nf(p.n_all, 0)}, ${t.days} = ${p.n_days}, ${t.quality} ${esc(p.q_all)}<br>${t.geometry}: ${esc(p.geometry_quality === 'shape' ? t.fromShape : t.straightLine)}`;
}

function urlState(cfg) {
  const q = new URLSearchParams(location.search);
  const city = q.get('miasto'), band = q.get('pasmo'), h = Number(q.get('h'));
  return { city: cfg.cities.some((c) => c.id === city) ? city : cfg.cities[0].id, band: ['all', 'am', 'mid', 'pm', 'eve'].includes(band) ? band : 'all', hour: h >= 6 && h <= 21 ? h : 0 };
}

export default function MapView({ cfg }) {
  const init = useMemo(() => (typeof window === 'undefined' ? { city: cfg.cities[0].id, band: 'all', hour: 0 } : urlState(cfg)), [cfg]);
  const [cityId, setCityId] = useState(init.city);
  const [band, setBand] = useState(init.band);
  const [hour, setHour] = useState(init.hour);
  const [table, setTable] = useState(false);
  const [theme, setTheme] = useState(0);
  const [status, setStatus] = useState('');
  const t = cfg.t;
  const box = useRef(null), mapRef = useRef(null), lib = useRef(null);
  const city = cfg.cities.find((c) => c.id === cityId);

  useEffect(() => { const f = () => setTheme((t) => t + 1); window.addEventListener('ti-theme', f); return () => window.removeEventListener('ti-theme', f); }, []);
  useEffect(() => {
    const q = new URLSearchParams(); q.set('miasto', cityId); if (band !== 'all') q.set('pasmo', band); if (hour) q.set('h', String(hour));
    history.replaceState(null, '', location.pathname + '?' + q + location.hash);
  }, [cityId, band, hour]);

  // (re)create the map when the city changes
  useEffect(() => {
    let dead = false;
    (async () => {
      const [ml, { Protocol }] = await Promise.all([import('maplibre-gl'), import('pmtiles')]);
      if (dead) return;
      const maplibregl = ml.default ?? ml;
      window.__tiMap = null; // test hook (e2e): set below
      if (!lib.current) { maplibregl.setWorkerUrl(workerUrl); const p = new Protocol(); maplibregl.addProtocol('pmtiles', p.tile); lib.current = maplibregl; }
      if (mapRef.current) mapRef.current.remove();
      const map = (mapRef.current = new maplibregl.Map({ container: box.current, style: buildStyle(city, cfg, band, hour), bounds: city.bounds, fitBoundsOptions: { padding: 20 }, attributionControl: { compact: true } }));
      window.__tiMap = map;
      map.addControl(new maplibregl.NavigationControl({ showCompass: false }));
      map.on('error', (e) => setStatus(t.tileError + (e && e.error && e.error.message)));
      map.on('click', (e) => {
        const seen = new Set();
        const r = 10; // finger-sized hit area: lines are 1-4 px wide
        const hits = map.queryRenderedFeatures([[e.point.x - r, e.point.y - r], [e.point.x + r, e.point.y + r]], { layers: ['seg-ok', 'seg-thin', 'seg-none'].filter((id) => map.getLayer(id)) }).filter((x) => !seen.has(x.properties.seg_id) && seen.add(x.properties.seg_id));
        if (!hits.length) return;
        const st = stateRef.current;
        new maplibregl.Popup({ maxWidth: '340px' }).setLngLat(e.lngLat).setHTML(popupHtml(hits[0].properties, st.band, st.hour, cfg)).addTo(map);
      });
    })();
    return () => { dead = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cityId]);

  const stateRef = useRef({ band, hour }); stateRef.current = { band, hour };
  useEffect(() => { if (mapRef.current && mapRef.current.isStyleLoaded !== undefined) mapRef.current.setStyle(buildStyle(city, cfg, band, hour)); }, [band, hour, theme]); // eslint-disable-line

  const nf = nfl(cfg.lang);
  const c = cfg.classes;
  const labels = c.map((_, i) => (i === 0 ? `< ${c[0]}` : `${c[i - 1]}–${c[i]}`)).concat(`> ${c[c.length - 1]}`);
  const bandHours = (b) => { const hs = cfg.bands[BAND_KEY[b]]; return hs ? `${pad(Math.min(...hs))}:00–${pad(Math.max(...hs) + 1)}:00` : '06:00–22:00'; };

  return (
    <div>
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end' }}>
        <label className="ctl"><span>{t.city}</span>
          <select value={cityId} onChange={(e) => setCityId(e.target.value)}>{cfg.cities.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
        <label className="ctl"><span>{t.bandLabel}</span>
          <select value={hour ? 'hour' : band} onChange={(e) => { if (e.target.value === 'hour') setHour(hour || 8); else { setHour(0); setBand(e.target.value); } }}>
            {Object.keys(t.band).map((b) => <option key={b} value={b}>{t.band[b]}{b !== 'all' ? ` (${bandHours(b)})` : ' (06:00–22:00)'}</option>)}
            <option value="hour">{t.hourByHour}</option></select></label>
        {hour > 0 && <label className="ctl"><span>{t.hourLabel}: {pad(hour)}:00</span>
          <input type="range" min="6" max="21" step="1" value={hour} onChange={(e) => setHour(Number(e.target.value))} aria-valuetext={`${pad(hour)}:00`} /></label>}
        <button type="button" className="chip" aria-pressed={table} onClick={() => setTable(!table)}>{t.tableView}</button>
      </div>
      {cfg.preliminary && <p className="small muted" style={{ marginTop: 10 }}>{t.testData}</p>}
      <div role="status" className="small" style={{ minHeight: 0 }}>{status}</div>
      {!table && (<>
        <div ref={box} id="map" role="application" aria-label={`${t.mapOf}: ${city.name}`} style={{ marginTop: 12, border: '2px solid var(--ink)' }} />
        <div style={{ background: 'var(--map-base)', borderTop: 0, border: '2px solid var(--ink)', borderTopWidth: 0, padding: 16 }}>
          <SpeedLegend title={t.speed} labels={labels} slowLabel={t.slower} fastLabel={t.faster} noDataLabel={t.noData} thinLabel={t.thinSample} />
          {hour > 0 && <p className="small muted" style={{ margin: '8px 0 0' }}>{t.hourNote}</p>}
        </div>
      </>)}
      {table && <SegmentTable city={city} cfg={cfg} band={band} hour={hour} />}
      <p className="small muted">{t.source}: {city.attribution.source}. {city.attribution.processing_note} {t.results} {city.attribution.results_license}. © {t.osm} (ODbL){city.basemap ? '' : t.noBasemap}.</p>
    </div>
  );
}

function SegmentTable({ city, cfg, band, hour }) {
  const t = cfg.t, nf = nfl(cfg.lang);
  const [rows, setRows] = useState(null), [q, setQ] = useState(''), [err, setErr] = useState('');
  useEffect(() => {
    (async () => {
      try {
        const r = await fetch(cfg.dataBase + city.geojson);
        if (!r.ok) throw new Error('HTTP ' + r.status);
        const buf = new Uint8Array(await r.arrayBuffer());
        // a server may send .gz with Content-Encoding: gzip (the browser then already inflated it): sniff the magic bytes
        const txt = buf[0] === 0x1f && buf[1] === 0x8b ? await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).text() : new TextDecoder().decode(buf);
        setRows(JSON.parse(txt).features.map((f) => f.properties));
      } catch (e) { setErr(cfg.t.loadError + e.message); }
    })();
  }, [city.id]); // eslint-disable-line
  const key = hour ? 'v_h' + pad(hour) : 'v_' + band;
  const shown = useMemo(() => {
    if (!rows) return [];
    const t = q.trim().toLowerCase();
    return rows.filter((p) => p[key] != null && (!t || p.from_name.toLowerCase().includes(t) || p.to_name.toLowerCase().includes(t) || p.routes.toLowerCase().includes(t)))
      .sort((a, b) => a[key] - b[key]).slice(0, 200);
  }, [rows, q, key]);
  if (err) return <p role="alert">{err}</p>;
  if (!rows) return <p>{t.loading}</p>;
  return (
    <div style={{ marginTop: 12 }}>
      <label className="ctl"><span>{t.search}</span><input type="search" value={q} onChange={(e) => setQ(e.target.value)} /></label>
      <p className="small">{t.slowest} {shown.length}.</p>
      <div className="scroll-x"><table className="data"><caption>{t.stretches}: {city.name}</caption>
        <thead><tr><th>{t.fromStop}</th><th>{t.toStop}</th><th>{t.lines}</th><th className="num">{t.length} (m)</th><th className="num">{t.speed} (km/h)</th><th className="num">n ({t.band.all})</th></tr></thead>
        <tbody>{shown.map((p) => <tr key={p.seg_id}><td>{p.from_name}</td><td>{p.to_name}</td><td>{(() => { try { return JSON.parse(p.routes).join(', '); } catch (e) { return p.routes; } })()}</td><td className="num">{nf(p.length_m, 0)}</td><td className="num">{nf(p[key])}</td><td className="num">{nf(p.n_all, 0)}</td></tr>)}</tbody></table></div>
    </div>
  );
}
