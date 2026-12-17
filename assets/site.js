(() => {
  'use strict';
  /* work durations: data-time="MM.YY-MM.YY" | "MM.YY-now" */
  const RU = ['ЯНВ', 'ФЕВ', 'МАР', 'АПР', 'МАЙ', 'ИЮН', 'ИЮЛ', 'АВГ', 'СЕН', 'ОКТ', 'НОЯ', 'ДЕК'];
  const EN = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
  const parse = (t) => { const [m, y] = t.split('.'); return { y: 2000 + +y, m: +m }; };
  const now = () => { const d = new Date(); return { y: d.getFullYear(), m: d.getMonth() + 1 }; };
  const plural = (n, a, b, c) => { const x = n % 10, z = n % 100; return x === 1 && z !== 11 ? a : x >= 2 && x <= 4 && (z < 10 || z >= 20) ? b : c; };
  const dur = (t, lang) => {
    const y = Math.floor(t / 12), m = t % 12;
    return lang === 'ru'
      ? [y ? `${y} ${plural(y, 'год', 'года', 'лет')}` : '', m ? `${m} мес.` : ''].filter(Boolean).join(' ')
      : [y ? `${y} yr` : '', m ? `${m} mo` : ''].filter(Boolean).join(' ');
  };
  const range = (v) => {
    const [s, e] = v.split('-').map((x) => x.trim());
    const a = parse(s), isNow = e === 'now', b = isNow ? now() : parse(e);
    return { a, b, isNow, months: (b.y - a.y) * 12 + (b.m - a.m) + 1 };
  };
  document.querySelectorAll('[data-time]').forEach((el) => {
    const r = range(el.dataset.time);
    const ru = `${RU[r.a.m - 1]} ${r.a.y} — ${r.isNow ? 'СЕЙЧАС' : `${RU[r.b.m - 1]} ${r.b.y}`}<br>${dur(r.months, 'ru')}`;
    const en = `${EN[r.a.m - 1]} ${r.a.y} — ${r.isNow ? 'NOW' : `${EN[r.b.m - 1]} ${r.b.y}`}<br>${dur(r.months, 'en')}`;
    el.insertAdjacentHTML('beforeend', `<span class="lang-ru">${ru}</span><span class="lang-en">${en}</span>`);
  });
  document.querySelectorAll('[data-time-total]').forEach((el) => {
    let t = 0;
    document.querySelectorAll(`#${el.dataset.timeTotal} [data-time]`).forEach((n) => { t += range(n.dataset.time).months; });
    el.innerHTML = `<span class="lang-ru">В сумме ${dur(t, 'ru')} опыта</span><span class="lang-en">${dur(t, 'en')} of experience</span>`;
  });

  /* language */
  const titles = { ru: 'Илья Батаев | AI Engineer', en: 'Ilya Bataev | AI Engineer' };
  const set = (lang) => {
    try { localStorage.setItem('portfolio-lang', lang); } catch (e) { /* ignore */ }
    document.documentElement.lang = lang;
    document.title = titles[lang];
    /* alt texts and labels: Russian in the markup, English in data-en */
    document.querySelectorAll('[data-en]').forEach((el) => {
      const attr = el.hasAttribute('alt') ? 'alt' : 'aria-label';
      el.dataset.ru ||= el.getAttribute(attr);
      el.setAttribute(attr, el.dataset[lang]);
    });
    document.querySelectorAll('.lang button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
  };
  let saved = null;
  try { saved = localStorage.getItem('portfolio-lang'); } catch (e) { /* ignore */ }
  set(saved || ((navigator.language || '').toLowerCase().startsWith('ru') ? 'ru' : 'en'));
  document.querySelectorAll('.lang button').forEach((b) => b.addEventListener('click', () => set(b.dataset.lang)));
})();
