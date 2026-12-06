// Scroll journey from design/ui_kits/landing/journey.js (unchanged, executed as is). That script reads three globals;
// they are provided here from npm instead of the CDN tags of the design prototype. Loaded on the home page only, after
// first paint. With prefers-reduced-motion GSAP is not even fetched: the script then draws the composition statically
// (no tweens, no scroll triggers), which is the fallback the design specifies.
import { TransitGeometry } from '@design/components/transit/LineBundle.jsx';
import '@design/ui_kits/landing/journey.js';

const w = window as any;
w.TransitIndexDesignSystem_923c60 = { TransitGeometry };
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const [{ default: gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
  gsap.registerPlugin(ScrollTrigger);
  w.gsap = gsap;
  w.ScrollTrigger = ScrollTrigger;
}
w.TIJourney.schedule();
document.fonts?.ready.then(() => w.TIJourney.schedule());
