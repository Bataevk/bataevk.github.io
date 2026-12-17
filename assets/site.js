(() => {
  'use strict';
  const ru = document.documentElement.lang === 'ru';

  /* work durations: data-time="MM.YY-MM.YY" | "MM.YY-now"; the dates themselves are in the page */
  const parse = (t) => { const [m, y] = t.split('.'); return { y: 2000 + +y, m: +m }; };
  const now = () => { const d = new Date(); return { y: d.getFullYear(), m: d.getMonth() + 1 }; };
  const plural = (n, a, b, c) => { const x = n % 10, z = n % 100; return x === 1 && z !== 11 ? a : x >= 2 && x <= 4 && (z < 10 || z >= 20) ? b : c; };
  const dur = (t) => {
    const y = Math.floor(t / 12), m = t % 12;
    return [y && (ru ? `${y} ${plural(y, 'год', 'года', 'лет')}` : `${y} yr`), m && `${m} ${ru ? 'мес.' : 'mo'}`].filter(Boolean).join(' ');
  };
  const months = (v) => {
    const [s, e] = v.split('-'), a = parse(s), b = e === 'now' ? now() : parse(e);
    return (b.y - a.y) * 12 + (b.m - a.m) + 1;
  };
  let total = 0;
  document.querySelectorAll('[data-time]').forEach((el) => {
    const n = months(el.dataset.time);
    total += n;
    el.append(document.createElement('br'), dur(n));
  });
  const sum = document.querySelector('[data-time-total]');
  if (sum) sum.textContent = ru ? `В сумме ${dur(total)} опыта` : `${dur(total)} of experience`;

  /* no redirects by browser language (they would hide one version from search robots): just point at the other one */
  if ((navigator.language || '').toLowerCase().startsWith('ru') !== ru) document.querySelector('.lang a:not([aria-current])')?.classList.add('hint');
})();
