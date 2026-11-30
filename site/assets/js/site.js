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
