// Programmes 2027 : recherche instantanée (accueil) et choix des candidats comparés (thèmes, questions).
// Sans ce script, toutes les pages restent lisibles ; la recherche passe alors par l'adresse /?q=.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const lire = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const ecrire = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* navigation privée */ } };

  // ------------------------------------------------ candidats comparés
  const TOP = (document.body.dataset.top || '').split(',').filter(Boolean);
  let sel = (() => { try { const v = JSON.parse(lire('p27-selection')); return Array.isArray(v) ? v : TOP.slice(); } catch (e) { return TOP.slice(); } })();
  let mode = lire('p27-mode') || 'tous';

  function appliquer() {
    const S = new Set(sel);
    $$('.choix-liste button').forEach((b) => b.setAttribute('aria-pressed', S.has(b.dataset.d)));
    $$('.choix-n').forEach((n) => { n.textContent = sel.length; });
    $$('.mx [data-d]').forEach((c) => c.classList.toggle('on', S.has(c.dataset.d)));
    if (!$('.bascule')) return;
    $$('.bascule button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.mode === mode));
    const b = $('.bascule [data-mode=sel]');
    if (b) b.textContent = `Ma sélection (${sel.length})`;
    const filtrer = mode === 'sel';
    let n = 0;
    $$('.pos[data-d]').forEach((a) => { a.hidden = filtrer && !S.has(a.dataset.d); if (!a.hidden) n++; });
    $$('.reponse').forEach((g) => { g.hidden = !$$('.pos', g).some((a) => !a.hidden); });
    const vide = $('.vide-sel');
    if (vide) vide.hidden = !(filtrer && n === 0);
  }

  document.addEventListener('click', (ev) => {
    const c = ev.target.closest('.choix-liste button');
    const r = ev.target.closest('[data-raccourci]');
    const m = ev.target.closest('.bascule button');
    if (c) {
      const d = c.dataset.d;
      sel = sel.includes(d) ? sel.filter((x) => x !== d) : sel.concat(d);
      mode = 'sel';
    } else if (r) {
      const k = r.dataset.raccourci;
      sel = k === 'top' ? TOP.slice() : k === 'tous' ? $$('.choix-liste button').map((b) => b.dataset.d) : [];
      mode = k === 'tous' ? 'tous' : 'sel';
    } else if (m) {
      mode = m.dataset.mode;
    } else if (ev.target.closest('.plus')) {
      const g = ev.target.closest('.res-groupe');
      $$('li[hidden]', g).forEach((li) => { li.hidden = false; });
      ev.target.remove();
      return;
    } else return;
    ecrire('p27-selection', JSON.stringify(sel));
    ecrire('p27-mode', mode);
    appliquer();
  });
  appliquer();

  // ------------------------------------------------ recherche
  const champ = $('#q');
  const zone = $('#resultats');
  document.addEventListener('keydown', (ev) => {
    if (ev.key === '/' && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      const f = champ || $('#q-mini');
      if (f) { ev.preventDefault(); f.focus(); }
    }
  });
  if (!champ || !zone) return;

  const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/æ/g, 'ae');
  const VIDES = new Set(['de', 'la', 'le', 'les', 'des', 'du', 'et', 'en', 'un', 'une', 'pour', 'sur', 'au', 'aux', 'dans', 'par', 'ou', 'que', 'qui', 'est', 'avec']);
  const GROUPES = [['c', 'Candidats', 6], ['t', 'Thèmes', 6], ['s', 'Questions comparées', 8], ['m', 'Mesures', 10], ['v', 'Affirmations vérifiées', 6]];
  let index = null;
  let promesse = null;
  const charger = () => {
    promesse = promesse || fetch('/data/recherche.json').then((r) => r.json()).then((j) => {
      index = j.e.map((x) => ({ k: x[0], t: x[1], u: x[2], s: x[3], n: norm(x[1]), h: norm(x[4] || ''), p: x[5] || 0 }));
    });
    return promesse;
  };
  const mots = (q) => norm(q).split(/[^a-z0-9%€]+/).filter((w) => w && (w.length > 1 || /\d/.test(w)) && !VIDES.has(w));

  function note(e, M, phrase) {
    let s = 0;
    for (const w of M) {
      const i = e.n.indexOf(w);
      if (i < 0) { if (e.h.indexOf(w) < 0) return -1; s += 1; continue; }
      s += 4;
      if (i === 0 || !/[a-z0-9]/.test(e.n[i - 1])) s += 2;
    }
    if (M.length > 1 && e.n.includes(phrase)) s += 6;
    return s + Math.min(e.p, 40) / 20 - e.t.length / 150;
  }

  function surligner(texte, M) {
    let n = '';
    const pos = [];
    for (let i = 0; i < texte.length; i++) { for (const ch of norm(texte[i])) { n += ch; pos.push(i); } }
    const marque = new Array(texte.length).fill(false);
    for (const w of M) {
      for (let i = n.indexOf(w); i >= 0; i = n.indexOf(w, i + w.length)) {
        for (let k = i; k < i + w.length; k++) marque[pos[k]] = true;
      }
    }
    let out = '';
    let ouvert = false;
    for (let i = 0; i < texte.length; i++) {
      if (marque[i] !== ouvert) { out += marque[i] ? '<mark>' : '</mark>'; ouvert = marque[i]; }
      out += esc(texte[i]);
    }
    return out + (ouvert ? '</mark>' : '');
  }

  function rendre(q) {
    const M = mots(q);
    document.body.classList.toggle('cherche-en-cours', M.length > 0);
    history.replaceState(null, '', q.trim() ? `/?q=${encodeURIComponent(q.trim())}` : '/');
    if (!M.length) { zone.innerHTML = ''; return; }
    if (!index) { zone.innerHTML = '<p class="meta">Chargement de l\'index…</p>'; charger().then(() => rendre(champ.value)); return; }
    const phrase = M.join(' ');
    const par = {};
    for (const e of index) {
      const s = note(e, M, phrase);
      if (s >= 0) (par[e.k] = par[e.k] || []).push([s, e]);
    }
    let html = '';
    let total = 0;
    for (const [k, titre, max] of GROUPES) {
      const L = (par[k] || []).sort((a, b) => b[0] - a[0]).slice(0, 300);
      if (!L.length) continue;
      const n = par[k].length;
      total += n;
      html += `<section class="res-groupe"><h2>${titre} <span class="meta">${n.toLocaleString('fr-FR')}</span></h2><ul>`
        + L.map(([, e], i) => `<li${i >= max ? ' hidden' : ''}><a href="${esc(e.u)}">${surligner(e.t, M)}</a><span class="sous">${esc(e.s)}</span></li>`).join('')
        + '</ul>' + (L.length > max ? `<button type="button" class="plus">Afficher ${(L.length - max).toLocaleString('fr-FR')} de plus</button>` : '')
        + '</section>';
    }
    zone.innerHTML = total
      ? `<p class="meta">${total.toLocaleString('fr-FR')} résultats pour « ${esc(q.trim())} »</p>${html}`
      : `<p class="vide">Aucun résultat pour « ${esc(q.trim())} ». Essayez un mot plus court ou plus général, par exemple « retraite » plutôt que « départ anticipé ».</p>`;
  }

  let minuteur;
  champ.addEventListener('focus', charger, { once: true });
  champ.addEventListener('input', () => { clearTimeout(minuteur); minuteur = setTimeout(() => rendre(champ.value), 120); });
  champ.form.addEventListener('submit', (ev) => { ev.preventDefault(); rendre(champ.value); });
  const q = new URLSearchParams(location.search).get('q');
  if (q) { champ.value = q; charger().then(() => rendre(q)); }
})();
