// Doctrina's website: small progressive enhancements. Every page works without this file.
(() => {
  'use strict';

  // ---------- Mobile navigation ----------
  const navToggle = document.querySelector('[data-nav-toggle]');
  const nav = document.getElementById('site-nav');
  if (navToggle && nav) {
    navToggle.addEventListener('click', () => {
      const open = navToggle.getAttribute('aria-expanded') !== 'true';
      navToggle.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
    });
  }

  // ---------- Color theme: dark by default, light when chosen ----------
  // The inline script in templates/layout.html applies a saved choice before the first paint.
  // This code saves new choices, keeps the button's state and the browser's toolbar color in
  // sync, and follows a change made in another tab. The key is jabbott.dev's: both sites share
  // the origin https://jabbott.dev, so one choice covers both.
  const root = document.documentElement;
  const THEME_KEY = 'jabbott:theme';
  const themeToggle = document.querySelector('[data-theme-toggle]');
  const themeColor = document.querySelector('meta[name="theme-color"]');
  const setTheme = (light) => {
    if (light) root.dataset.theme = 'light';
    else delete root.dataset.theme;
    if (themeToggle) themeToggle.setAttribute('aria-pressed', String(light));
    const bg = getComputedStyle(root).getPropertyValue('--bg').trim();
    if (themeColor && bg) themeColor.content = bg;
  };
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const light = root.dataset.theme !== 'light';
      setTheme(light);
      // Reading window.localStorage itself can throw when storage is blocked.
      try { localStorage.setItem(THEME_KEY, light ? 'light' : 'dark'); } catch { /* unavailable */ }
    });
  }
  window.addEventListener('storage', (event) => {
    if (event.key === THEME_KEY) setTheme(event.newValue === 'light');
  });
  setTheme(root.dataset.theme === 'light');

  // ---------- Filter on the skills and rules pages ----------
  // Shows the cards whose text contains every word typed, and hides a group once none of its
  // cards match. The panel stays hidden without JavaScript, since it can't work then.
  const filter = document.querySelector('[data-filter]');
  if (!filter) return;
  const input = filter.querySelector('input');
  const status = filter.querySelector('[data-filter-status]');
  const empty = document.querySelector('[data-filter-empty]');
  const items = [...document.querySelectorAll('[data-search]')];
  const groups = [...document.querySelectorAll('[data-group]')];
  const noun = `${filter.dataset.noun || 'card'}${items.length === 1 ? '' : 's'}`;

  const apply = () => {
    const terms = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const item of items) {
      const match = terms.every((term) => item.dataset.search.includes(term));
      item.hidden = !match;
      if (match) shown += 1;
    }
    for (const group of groups) {
      group.hidden = !group.querySelector('[data-search]:not([hidden])');
    }
    status.textContent = terms.length
      ? `Showing ${shown} of ${items.length}`
      : `${items.length} ${noun}`;
    if (empty) empty.hidden = shown > 0;
  };

  filter.hidden = false;
  input.addEventListener('input', apply);
  apply();
})();
