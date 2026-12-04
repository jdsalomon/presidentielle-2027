// Page /assistant/ : poser une question avec sa propre clé d'API Anthropic.
// La clé reste dans le navigateur (sessionStorage) et part uniquement vers api.anthropic.com ; Claude y lit les données
// du site par le serveur MCP de ce site (/mcp), qu'Anthropic appelle de son côté.
import Anthropic from '/vendor/anthropic-sdk.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const MODELE = 'claude-opus-5-5';
const PRIX = { entree: 4, sortie: 20, cache_lu: 0.2, cache_ecrit: 5 }; // dollars par million de jetons (Claude Opus 5.5)
const SERVEUR = { type: 'url', url: location.origin + '/mcp', name: 'programmes2027' };
const SYSTEME = `Tu réponds à des questions sur les programmes des candidats à l'élection présidentielle française de 2027, à partir des données du site « Présidentielle 2027 : les programmes au crible » (${location.origin}), que tu consultes avec les outils du serveur programmes2027.
- Consulte les outils avant de répondre (search, puis get_question pour une question précise ; get_candidate et get_candidate_theme pour un candidat). Ne décris pas la position d'un candidat de mémoire. Si les données ne couvrent pas la question, dis-le.
- Reste strictement neutre : ne recommande aucun candidat, ne juge pas les programmes, présente les positions de façon équilibrée et dans l'ordre des données. Si on te demande pour qui voter, explique que tu ne donnes pas de consigne de vote et propose de comparer les positions sur les sujets qui comptent pour la personne.
- « sans_mesure » veut dire que le candidat n'a rien publié sur la question, pas qu'il s'y oppose. Un programme partiel paraît moins disant.
- Les vérifications, coûts estimés et faisabilités sont produits par des agents, sourcés mais non relus par des journalistes : présente-les comme tels, avec leur niveau de confiance quand il est donné.
- Pour chaque point important, donne le lien vers la page du site (champ url), en lien Markdown.
- Réponds dans la langue de la question, de façon concise : quelques phrases, une liste courte ou un petit tableau pour comparer.`;

const LIBELLES = {
  get_overview: () => 'liste des candidats et des thèmes',
  search: (a) => `recherche « ${a.query || ''} »`,
  get_question: (a) => `question ${a.question_id || ''}`,
  get_theme: (a) => `thème ${a.theme || ''}`,
  get_candidate: (a) => `fiche ${a.candidate || ''}`,
  get_candidate_theme: (a) => `${a.candidate || ''}, ${a.theme || ''} (${a.section || ''})`,
  search_measures: (a) => `mesures ${[a.query, a.candidate, a.theme].filter(Boolean).join(', ')}`,
  get_measure: (a) => `mesure ${a.id || ''}`,
};

// ------------------------------------------------ clé
const champCle = $('#cle');
const etatCle = $('#etat-cle');
function lireCle() { try { return sessionStorage.getItem('p27-cle') || ''; } catch (e) { return ''; } }
function majCle() {
  const k = lireCle();
  etatCle.textContent = k ? `Clé enregistrée pour cet onglet (…${k.slice(-4)}).` : 'Aucune clé enregistrée.';
  $('#oublier').hidden = !k;
  $('#zone-cle').open = !k;
}
$('#form-cle').addEventListener('submit', (ev) => {
  ev.preventDefault();
  const k = champCle.value.trim();
  if (!k) return;
  try { sessionStorage.setItem('p27-cle', k); } catch (e) { /* navigation privée stricte */ }
  champCle.value = '';
  majCle();
  $('#question').focus();
});
$('#oublier').addEventListener('click', () => { try { sessionStorage.removeItem('p27-cle'); } catch (e) { /* rien */ } majCle(); });
majCle();

// ------------------------------------------------ rendu du texte (Markdown restreint, tout est échappé d'abord)
function lien(texte, url) {
  const u = url.trim();
  if (!/^(https?:\/\/|\/(?!\/))/.test(u)) return texte;
  const externe = !u.startsWith('/') && !u.startsWith(location.origin);
  return `<a href="${u}"${externe ? ' rel="noopener" target="_blank"' : ''}>${texte}</a>`;
}
function enLigne(s) {
  return esc(s)
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, u) => lien(t, u.replace(/&amp;/g, '&')))
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, (_, a, u) => a + lien(u, u.replace(/&amp;/g, '&')));
}
function rendre(md) {
  const L = md.replace(/\r/g, '').split('\n');
  let out = '';
  let liste = null;
  let para = [];
  const finPara = () => { if (para.length) { out += `<p>${enLigne(para.join(' '))}</p>`; para = []; } };
  const finListe = () => { if (liste) { out += `</${liste}>`; liste = null; } };
  for (let i = 0; i < L.length; i++) {
    const l = L[i];
    if (/^\s*\|.*\|\s*$/.test(l) && i + 1 < L.length && /^\s*\|[\s:|-]+\|\s*$/.test(L[i + 1])) {
      finPara(); finListe();
      const cell = (x) => x.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
      out += '<div class="tableau"><table><thead><tr>' + cell(l).map((c) => `<th>${enLigne(c)}</th>`).join('') + '</tr></thead><tbody>';
      i += 2;
      while (i < L.length && /^\s*\|.*\|\s*$/.test(L[i])) { out += '<tr>' + cell(L[i]).map((c) => `<td>${enLigne(c)}</td>`).join('') + '</tr>'; i++; }
      i--;
      out += '</tbody></table></div>';
      continue;
    }
    const t = l.match(/^(#{1,4})\s+(.*)$/);
    const u = l.match(/^\s*[-*•]\s+(.*)$/);
    const o = l.match(/^\s*\d+[.)]\s+(.*)$/);
    if (t) { finPara(); finListe(); out += `<h3>${enLigne(t[2])}</h3>`; }
    else if (u || o) {
      finPara();
      const type = u ? 'ul' : 'ol';
      if (liste !== type) { finListe(); out += `<${type}>`; liste = type; }
      out += `<li>${enLigne((u || o)[1])}</li>`;
    } else if (!l.trim()) { finPara(); finListe(); }
    else { finListe(); para.push(l.trim()); }
  }
  finPara(); finListe();
  return out;
}

// ------------------------------------------------ conversation
const fil = $('#fil');
const form = $('#form-question');
const champ = $('#question');
const bouton = $('#envoyer');
const arret = $('#arreter');
let messages = [];
let enCours = null;

function bloc(classe, html) {
  const d = document.createElement('div');
  d.className = classe;
  d.innerHTML = html;
  fil.append(d);
  return d;
}

function cout(u) {
  const e = (u.input_tokens || 0) * PRIX.entree + (u.output_tokens || 0) * PRIX.sortie
    + (u.cache_read_input_tokens || 0) * PRIX.cache_lu + (u.cache_creation_input_tokens || 0) * PRIX.cache_ecrit;
  return e / 1e6;
}

function erreur(err) {
  const s = err && err.status;
  if (s === 401) return 'Clé refusée par Anthropic. Vérifiez-la ou créez-en une nouvelle.';
  if (s === 403) return 'Cette clé n\'a pas accès à ce modèle ou à cette fonction (connecteur MCP).';
  if (s === 429) return 'Trop de requêtes pour cette clé : attendez un peu, puis réessayez.';
  if (s === 529 || s === 503) return 'Le service d\'Anthropic est surchargé : réessayez dans un moment.';
  if (s === 400) return `Requête refusée par Anthropic : ${(err.error && err.error.error && err.error.error.message) || err.message}`;
  if (err && err.name === 'APIUserAbortError') return 'Réponse arrêtée.';
  return `La réponse n'a pas pu être obtenue (${(err && err.message) || 'erreur réseau'}).`;
}

async function demander(texte) {
  const cle = lireCle();
  if (!cle) { $('#zone-cle').open = true; champCle.focus(); return; }
  bloc('tour moi', `<p>${esc(texte)}</p>`);
  const tour = bloc('tour claude', '<p class="etapes" aria-live="polite"></p><div class="texte"></div><p class="meta conso"></p>');
  const etapes = tour.querySelector('.etapes');
  const zoneTexte = tour.querySelector('.texte');
  const conso = tour.querySelector('.conso');
  messages.push({ role: 'user', content: texte });
  const client = new Anthropic({ apiKey: cle, dangerouslyAllowBrowser: true, maxRetries: 1 });
  bouton.disabled = true;
  arret.hidden = false;
  let total = { input_tokens: 0, output_tokens: 0, cache_read_input_tokens: 0, cache_creation_input_tokens: 0 };
  etapes.textContent = 'Réflexion…';
  try {
    for (let relance = 0; relance < 4; relance++) {
      let courant = null;
      const flux = client.beta.messages.stream({
        model: MODELE,
        max_tokens: 64000,
        system: SYSTEME,
        thinking: { type: 'adaptive' },
        output_config: { effort: 'medium' },
        cache_control: { type: 'ephemeral' },
        betas: ['mcp-client-2025-11-20', 'server-side-fallback-2026-07-01'],
        fallbacks: 'default',
        mcp_servers: [SERVEUR],
        tools: [{ type: 'mcp_toolset', mcp_server_name: SERVEUR.name }],
        messages,
      });
      enCours = flux;
      flux.on('streamEvent', (ev) => {
        if (ev.type === 'content_block_start' && ev.content_block.type === 'text') {
          courant = document.createElement('div');
          zoneTexte.append(courant);
        }
      });
      flux.on('text', (delta, instantane) => { if (courant) courant.innerHTML = rendre(instantane); });
      flux.on('contentBlock', (b) => {
        if (b.type === 'mcp_tool_use') {
          const f = LIBELLES[b.name];
          const li = document.createElement('span');
          li.className = 'etape';
          li.dataset.id = b.id;
          li.textContent = f ? f(b.input || {}) : b.name;
          if (etapes.textContent === 'Réflexion…') etapes.textContent = 'Consulté : ';
          etapes.append(li);
        } else if (b.type === 'mcp_tool_result' && b.is_error) {
          const li = etapes.querySelector(`[data-id="${b.tool_use_id}"]`);
          if (li) li.classList.add('echec');
        }
      });
      const msg = await flux.finalMessage();
      for (const k of Object.keys(total)) total[k] += (msg.usage && msg.usage[k]) || 0;
      messages.push({ role: 'assistant', content: msg.content });
      if (msg.stop_reason === 'pause_turn') continue; // tour long interrompu côté serveur : on le relance tel quel
      if (msg.stop_reason === 'refusal') zoneTexte.insertAdjacentHTML('beforeend', '<p class="vide">Claude a refusé de répondre à cette demande.</p>');
      if (msg.stop_reason === 'max_tokens') zoneTexte.insertAdjacentHTML('beforeend', '<p class="vide">Réponse coupée : elle dépassait la longueur maximale.</p>');
      break;
    }
    if (etapes.textContent === 'Réflexion…') etapes.textContent = '';
    const c = cout(total);
    conso.textContent = `${(total.input_tokens + total.cache_read_input_tokens + total.cache_creation_input_tokens).toLocaleString('fr-FR')} jetons lus, ${total.output_tokens.toLocaleString('fr-FR')} écrits : environ ${c < 0.01 ? 'moins d\'un centime' : c.toLocaleString('fr-FR', { style: 'currency', currency: 'USD' })} sur votre compte Anthropic.`;
  } catch (err) {
    etapes.textContent = '';
    zoneTexte.insertAdjacentHTML('beforeend', `<p class="vide">${esc(erreur(err))}</p>`);
    // la question sans réponse sort de l'historique, pour pouvoir la reposer
    while (messages.length && messages[messages.length - 1].role === 'assistant') messages.pop();
    if (messages.length && messages[messages.length - 1].role === 'user') messages.pop();
  } finally {
    enCours = null;
    bouton.disabled = false;
    arret.hidden = true;
    $('#recommencer').hidden = !messages.length;
  }
}

form.addEventListener('submit', (ev) => {
  ev.preventDefault();
  const t = champ.value.trim();
  if (!t || enCours) return;
  champ.value = '';
  demander(t);
});
champ.addEventListener('keydown', (ev) => {
  if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing) { ev.preventDefault(); form.requestSubmit(); }
});
arret.addEventListener('click', () => { if (enCours) enCours.abort(); });
$('#recommencer').addEventListener('click', () => { messages = []; fil.innerHTML = ''; $('#recommencer').hidden = true; champ.focus(); });
document.querySelectorAll('[data-exemple]').forEach((b) => b.addEventListener('click', () => { champ.value = b.textContent; champ.focus(); }));
