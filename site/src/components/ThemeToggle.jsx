import React, { useEffect, useState } from 'react';
import { IconButton } from '@design/components/core/IconButton.jsx';

// Day/night edition (design: [data-theme="night"]); the choice is stored under the design's own key.
export default function ThemeToggle({ lang = 'pl' }) {
  const [night, setNight] = useState(false);
  useEffect(() => { setNight(document.documentElement.getAttribute('data-theme') === 'night'); }, []);
  const toggle = () => {
    const next = !night;
    setNight(next);
    const h = document.documentElement;
    if (next) h.setAttribute('data-theme', 'night'); else h.removeAttribute('data-theme');
    try { localStorage.setItem('ti-theme', next ? 'night' : 'day'); } catch (e) { /* storage blocked: the choice lasts for the page */ }
    window.dispatchEvent(new Event('ti-theme'));
  };
  return <IconButton icon={night ? 'light_mode' : 'dark_mode'} label={lang === 'en' ? (night ? 'Day edition' : 'Night edition') : (night ? 'Wydanie dzienne' : 'Wydanie nocne')} onClick={toggle} />;
}
