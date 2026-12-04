// Partie dynamique du site (Cloudflare Pages, mode avancé) : le serveur MCP sur /mcp et l'API JSON sous /api/.
// Le reste du site est servi directement depuis les fichiers statiques : _routes.json n'envoie ici que /mcp et /api/*.
// Lecture seule, sans état, sans clé : chaque réponse est calculée à partir des fichiers JSON publiés avec le site.

const VERSION = '1';
const MAX_API = 80000; // caractères par réponse de l'API (moins de 90 ko) : sous la limite des actions de GPT personnalisés
const MAX_MCP = 40000; // caractères par résultat d'outil MCP : un résultat reste lisible dans le contexte d'un modèle
const PROTOCOLES = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Authorization, Mcp-Session-Id, Mcp-Protocol-Version, Last-Event-ID',
  'Access-Control-Expose-Headers': 'Mcp-Session-Id',
  'Access-Control-Max-Age': '86400',
};
const LISTES = ['reponses', 'questions', 'positions', 'verifications', 'mesures', 'candidats', 'resultats'];

// ------------------------------------------------ lecture des fichiers publiés
const memo = new Map(); // index gardés en mémoire tant que l'isolat vit
let ORIGINE = 'https://presidentielle-2027-7vp.pages.dev'; // remplacée par l'origine de la requête
async function lire(env, chemin, garder = false) {
  if (garder && memo.has(chemin)) return memo.get(chemin);
  const r = await env.ASSETS.fetch(new Request(ORIGINE + chemin));
  if (!r.ok || !(r.headers.get('content-type') || '').includes('json')) return null;
  const j = await r.json();
  if (garder) memo.set(chemin, j);
  return j;
}
const index = (env) => lire(env, '/api/index.json', true);

// ------------------------------------------------ texte : comparaison sans accents ni casse
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/æ/g, 'ae');
const VIDES = new Set(['de', 'la', 'le', 'les', 'des', 'du', 'et', 'en', 'un', 'une', 'pour', 'sur', 'au', 'aux', 'dans', 'par', 'ou', 'que', 'qui', 'est', 'avec', 'quel', 'quelle', 'quels', 'quelles', 'propose', 'proposent', 'candidat', 'candidats']);
const mots = (q) => norm(q).split(/[^a-z0-9%€]+/).filter((w) => w && (w.length > 1 || /\d/.test(w)) && !VIDES.has(w));

// Même calcul que la recherche du site (app.js) : chaque mot doit apparaître, dans le titre (4 points) ou le texte associé (1 point).
function note(titre, cache, poids, M, phrase) {
  const n = norm(titre);
  const h = norm(cache);
  let s = 0;
  for (const w of M) {
    const i = n.indexOf(w);
    if (i < 0) { if (h.indexOf(w) < 0) return -1; s += 1; continue; }
    s += 4;
    if (i === 0 || !/[a-z0-9]/.test(n[i - 1])) s += 2;
  }
  if (M.length > 1 && n.includes(phrase)) s += 6;
  return s + Math.min(poids || 0, 40) / 20 - titre.length / 150;
}

function classer(entrees, q, limite, clef) {
  const M = mots(q);
  if (!M.length) return [];
  const phrase = M.join(' ');
  const L = [];
  for (const e of entrees) {
    const [titre, cache, poids] = clef(e);
    const s = note(titre, cache, poids, M, phrase);
    if (s >= 0) L.push([s, e]);
  }
  return L.sort((a, b) => b[0] - a[0]).slice(0, limite).map((x) => x[1]);
}

// ------------------------------------------------ candidats et thèmes désignés librement (« Le Pen », « retraite »)
async function trouverCandidat(env, x) {
  const I = await index(env);
  const n = norm(x).trim();
  const compact = n.replace(/[^a-z0-9]/g, '');
  if (!compact) return { erreur: 'Candidat manquant.' };
  const C = I.candidats;
  const exact = C.find((c) => c.id === x || norm(c.nom) === n);
  if (exact) return { id: exact.id };
  const L = C.filter((c) => {
    const nom = norm(c.nom);
    return c.id.startsWith(n) || c.id.replace(/-/g, '').startsWith(compact) || nom.includes(n) || nom.replace(/[^a-z0-9]/g, '').includes(compact)
      || norm(c.parti).replace(/[^a-z0-9]/g, '') === compact;
  });
  if (L.length === 1) return { id: L[0].id };
  if (!L.length) return { erreur: `Aucun candidat ne correspond à « ${x} ». Identifiants valides : ${C.map((c) => c.id).join(', ')}.` };
  return { erreur: `« ${x} » correspond à plusieurs candidats : ${L.map((c) => `${c.id} (${c.nom})`).join(', ')}.` };
}

async function trouverTheme(env, x) {
  const I = await index(env);
  const n = norm(x).trim();
  const T = I.themes;
  const exact = T.find((t) => t.id === x || norm(t.nom) === n);
  if (exact) return { id: exact.id };
  const M = mots(x);
  const L = T.filter((t) => M.length && M.every((w) => (t.id + ' ' + norm(t.nom)).includes(w)));
  if (L.length === 1) return { id: L[0].id };
  return { erreur: `${L.length ? 'Plusieurs' : 'Aucun'} thème${L.length ? 's' : ''} pour « ${x} ». Identifiants valides : ${T.map((t) => t.id).join(', ')}.` };
}

// ------------------------------------------------ découpage des réponses trop longues
// Garde la plus longue suite d'éléments de la liste principale qui tient dans la limite, à partir de « debut ».
function decouper(obj, max, debut = 0, limite = Infinity) {
  const clef = LISTES.find((k) => Array.isArray(obj[k]));
  if (!clef) return obj;
  const tout = obj[clef];
  const reste = { ...obj, [clef]: [] };
  let taille = JSON.stringify(reste).length + 200;
  const garde = [];
  for (let i = debut; i < tout.length && garde.length < limite; i++) {
    const t = JSON.stringify(tout[i]).length + 1;
    if (garde.length && taille + t > max) break;
    garde.push(tout[i]);
    taille += t;
  }
  if (debut === 0 && garde.length === tout.length) return obj;
  const suivant = debut + garde.length < tout.length ? debut + garde.length : null;
  return { ...obj, [clef]: garde, pagination: { liste: clef, total: tout.length, debut, nombre: garde.length, suivant } };
}

const filtrerCandidats = (L, ids) => (ids && ids.length ? L.filter((c) => ids.includes(c.id)) : L);

// ------------------------------------------------ opérations communes à l'API et au serveur MCP
async function chercher(env, q, limite = 15) {
  const R = await lire(env, '/api/index-recherche.json', true);
  const types = { c: 'candidat', t: 'theme', q: 'question' };
  const L = classer(R.e, q, Math.min(limite, 50), (e) => [e[1], e[3], e[4]]);
  return {
    requete: q,
    donnees_au: R.donnees_au,
    resultats: L.map(([k, titre, id]) => ({
      type: types[k], id, titre,
      url: R.site + (k === 'c' ? `/c/${id}/` : k === 't' ? `/t/${id}/` : `/s/${id}/`),
      api: k === 'c' ? `/api/candidats/${id}.json` : k === 't' ? `/api/themes/${id}.json` : `/api/questions/${id}.json`,
    })),
    conseil: L.length ? undefined : 'Aucun résultat : essayez un mot plus court ou plus général (« retraite » plutôt que « départ anticipé »), en français.',
  };
}

async function chercherMesures(env, q, candidat, theme, limite = 25) {
  const C = candidat ? await trouverCandidat(env, candidat) : null;
  if (C && C.erreur) return { erreur: C.erreur };
  const T = theme ? await trouverTheme(env, theme) : null;
  if (T && T.erreur) return { erreur: T.erreur };
  if (!C && !T) return { erreur: 'Précisez un candidat ou un thème (ou les deux).' };
  let L;
  if (C) {
    L = (await lire(env, `/api/candidats/${C.id}/mesures-liste.json`)).map(([id, intitule, t]) => ({ id, intitule, candidat: C.id, theme: t }));
    if (T) L = L.filter((m) => m.theme === T.id);
  } else {
    L = (await lire(env, `/api/themes/${T.id}/mesures-liste.json`)).map(([id, intitule, d]) => ({ id, intitule, candidat: d, theme: T.id }));
  }
  const total = L.length;
  const R = q && mots(q).length ? classer(L, q, limite, (m) => [m.intitule, '', 0]) : L.slice(0, limite);
  return { requete: q || null, candidat: C ? C.id : null, theme: T ? T.id : null, mesures_dans_le_perimetre: total,
           resultats: R.map((m) => ({ ...m, api: `/api/candidats/${m.candidat}/${m.theme}/mesures.json` })) };
}

async function mesure(env, id) {
  const I = await index(env);
  const c = I.candidats.filter((x) => id.startsWith(x.id + '-')).sort((a, b) => b.id.length - a.id.length)[0];
  if (!c) return { erreur: `Identifiant de mesure inconnu : ${id}. Forme attendue : <candidat>-<numéro>, par exemple melenchon-lfi-026.` };
  const liste = await lire(env, `/api/candidats/${c.id}/mesures-liste.json`);
  const l = liste && liste.find((x) => x[0] === id);
  if (!l) return { erreur: `Mesure introuvable : ${id}.` };
  const f = await lire(env, `/api/candidats/${c.id}/${l[2]}/mesures.json`);
  const m = f && f.mesures.find((x) => x.id === id);
  return m ? { candidat: f.candidat, theme: f.theme, theme_nom: f.theme_nom, donnees_au: f.donnees_au, mesure: m } : { erreur: `Mesure introuvable : ${id}.` };
}

// Vue courte d'une question : positions, titres des mesures et verdicts de faisabilité, sans explications ni sources.
function court(q) {
  const f = (x) => x && { juridique: x.juridique.verdict, voie: x.juridique.voie, politique: x.politique.verdict, precedents_etrangers: (x.precedents || []).length };
  return {
    ...q,
    reponses: q.reponses.map((g) => ({
      valeur: g.valeur,
      candidats: g.candidats.map((c) => ({
        id: c.id, nom: c.nom, parti: c.parti, sondage_pct: c.sondage_pct, position: c.position, url: c.url,
        ...(c.document_anterieur_2027 ? { document_anterieur_2027: true } : {}),
        mesures: c.mesures.map((m) => ({ id: m.id, intitule: m.intitule, ...(m.cout_estime ? { cout_estime: m.cout_estime } : {}) })),
        ...(c.faisabilite ? { faisabilite: f(c.faisabilite) } : {}),
      })),
    })),
    vue: "courte : citations, sources et explications de faisabilité avec details=true (de préférence pour quelques candidats), ou sur la page url",
  };
}

async function question(env, id, candidats, debut, details = true) {
  let q = await lire(env, `/api/questions/${id}.json`);
  if (!q) return { erreur: `Question inconnue : ${id}. Utilisez search pour trouver l'identifiant (forme <theme>/<slug>).` };
  if (candidats && candidats.length) {
    const ids = [];
    for (const x of candidats) { const c = await trouverCandidat(env, x); if (c.erreur) return { erreur: c.erreur }; ids.push(c.id); }
    q.reponses = q.reponses.map((g) => ({ ...g, candidats: filtrerCandidats(g.candidats, ids) })).filter((g) => g.candidats.length);
    q.sans_mesure = q.sans_mesure.filter((x) => ids.includes(x.id));
    const vus = new Set(q.reponses.flatMap((g) => g.candidats.map((c) => c.id)).concat(q.sans_mesure.map((x) => x.id)));
    const absents = ids.filter((d) => !vus.has(d));
    if (absents.length) q.non_concernes = absents;
  }
  if (!details) q = court(q);
  return { ...q, _debut: debut };
}

async function theme(env, t, candidats) {
  const T = await trouverTheme(env, t);
  if (T.erreur) return T;
  const f = await lire(env, `/api/themes/${T.id}.json`);
  if (candidats && candidats.length) {
    const ids = [];
    for (const x of candidats) { const c = await trouverCandidat(env, x); if (c.erreur) return { erreur: c.erreur }; ids.push(c.id); }
    f.candidats = f.candidats.filter((c) => ids.includes(c.id));
    f.questions = f.questions.map((q) => ({ ...q, reponses: Object.fromEntries(Object.entries(q.reponses).filter(([d]) => ids.includes(d))) }));
  }
  return f;
}

async function candidat(env, x) {
  const C = await trouverCandidat(env, x);
  if (C.erreur) return C;
  return lire(env, `/api/candidats/${C.id}.json`);
}

async function candidatTheme(env, x, t, section) {
  const C = await trouverCandidat(env, x);
  if (C.erreur) return C;
  const T = await trouverTheme(env, t);
  if (T.erreur) return T;
  if (!['positions', 'verifications', 'mesures'].includes(section)) return { erreur: 'section : positions, verifications ou mesures.' };
  const f = await lire(env, `/api/candidats/${C.id}/${T.id}/${section}.json`);
  return f || { erreur: `Rien pour ${C.id} sur le thème ${T.id}.`, candidat: C.id, theme: T.id };
}

// ------------------------------------------------ serveur MCP (HTTP « streamable », sans état, réponses JSON)
const lecture = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
const listeCandidats = { type: 'array', items: { type: 'string' }, description: 'Restrict to these candidates (ids or names, e.g. ["le-pen", "Mélenchon"]). Omit for all.' };
const OUTILS = [
  {
    name: 'get_overview',
    title: 'Overview: candidates, themes, caveats',
    description: 'List every candidate (id, name, party, poll average, programme status, number of measures) and every theme, with the data date and how to read the data. Call this first if you do not know the ids.',
    inputSchema: { type: 'object', properties: {}, additionalProperties: false },
    run: async (env) => index(env),
  },
  {
    name: 'search',
    title: 'Search candidates, themes and compared questions',
    description: 'Full-text search (accent-insensitive, French) over candidates, themes and the ~1,000 compared questions, e.g. "retraite", "nucléaire", "ISF", "immigration". Returns ids to pass to get_question, get_theme or get_candidate.',
    inputSchema: { type: 'object', properties: { query: { type: 'string', description: 'Words in French' }, limit: { type: 'integer', minimum: 1, maximum: 50, default: 15 } }, required: ['query'], additionalProperties: false },
    run: async (env, a) => chercher(env, a.query, a.limit || 15),
  },
  {
    name: 'get_question',
    title: 'Compare candidates on one question',
    description: "Every candidate's answer to one compared question (id like \"retraites/age-legal\"), grouped by answer: a faithful one-sentence position, the programme measures it rests on and, when examined, the legal and political feasibility verdicts. Lists the candidates who published nothing on it. details=true adds the quotes with page, cost estimates, feasibility explanations, foreign precedents and sources: use it with a few candidates.",
    inputSchema: { type: 'object', properties: { question_id: { type: 'string', description: '<theme>/<slug>, from search or get_theme' }, candidates: listeCandidats, details: { type: 'boolean', default: false, description: 'Full detail with quotes and sources' }, offset: { type: 'integer', minimum: 0, description: 'Continue a long answer from pagination.suivant' } }, required: ['question_id'], additionalProperties: false },
    run: async (env, a) => question(env, a.question_id, a.candidates, a.offset || 0, !!a.details),
  },
  {
    name: 'get_theme',
    title: 'All questions of a theme with short answers',
    description: 'The compared questions of one theme (e.g. "retraites", "immigration", "energie-climat") with each candidate\'s short answer, sorted by importance. Use get_question for detail and sources.',
    inputSchema: { type: 'object', properties: { theme: { type: 'string', description: 'Theme id or name' }, candidates: listeCandidats, offset: { type: 'integer', minimum: 0 } }, required: ['theme'], additionalProperties: false },
    run: async (env, a) => ({ ...(await theme(env, a.theme, a.candidates)), _debut: a.offset || 0 }),
  },
  {
    name: 'get_candidate',
    title: "A candidate's summary",
    description: "One candidate's summary: party, poll average, programme status and documents, counts of fact-checked claims by verdict, the cost of the measures the programme does not cost (yearly range in billions of euros), feasibility counts, and the list of themes with links to the detail.",
    inputSchema: { type: 'object', properties: { candidate: { type: 'string', description: 'Candidate id or name, e.g. "le-pen" or "Mélenchon"' } }, required: ['candidate'], additionalProperties: false },
    run: async (env, a) => candidat(env, a.candidate),
  },
  {
    name: 'get_candidate_theme',
    title: "A candidate's positions, fact-checks or measures on one theme",
    description: 'Detail for one candidate on one theme. section="positions": answers to each compared question with feasibility. section="verifications": fact-checks of the claims and figures in the programme (verdict, reality, calculation, sources with quoted extracts, evidence level) and internal inconsistencies. section="mesures": every measure with quote, page, figures, the programme\'s own costing and the estimated cost when the programme gives none.',
    inputSchema: { type: 'object', properties: { candidate: { type: 'string' }, theme: { type: 'string' }, section: { type: 'string', enum: ['positions', 'verifications', 'mesures'] }, offset: { type: 'integer', minimum: 0 } }, required: ['candidate', 'theme', 'section'], additionalProperties: false },
    run: async (env, a) => ({ ...(await candidatTheme(env, a.candidate, a.theme, a.section)), _debut: a.offset || 0 }),
  },
  {
    name: 'search_measures',
    title: "Search a candidate's or a theme's measures",
    description: 'Search the measures extracted from the programmes, within one candidate and/or one theme (at least one is required). Without query, lists them. Returns measure ids for get_measure.',
    inputSchema: { type: 'object', properties: { query: { type: 'string' }, candidate: { type: 'string' }, theme: { type: 'string' }, limit: { type: 'integer', minimum: 1, maximum: 100, default: 25 } }, additionalProperties: false },
    run: async (env, a) => chercherMesures(env, a.query, a.candidate, a.theme, a.limit || 25),
  },
  {
    name: 'get_measure',
    title: 'One measure in full',
    description: 'One measure by id (e.g. "melenchon-lfi-026"): quote and page in the programme, detail, figures, deadline, the programme\'s own costing and flags, and the estimated yearly cost with method, assumptions and sources.',
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'], additionalProperties: false },
    run: async (env, a) => mesure(env, a.id),
  },
];
const INSTRUCTIONS = `Données du site « Présidentielle 2027 : les programmes au crible » : les programmes des candidats à l'élection présidentielle française de 2027, découpés en mesures (avec citation et page), comparés question par question, puis vérifiés (exactitude des affirmations, coût des mesures non chiffrées, faisabilité juridique et politique, précédents à l'étranger). Contenu en français.
- Cherchez (search) puis lisez la question (get_question) avant de décrire la position d'un candidat ; ne complétez pas avec vos connaissances.
- « sans_mesure » : le candidat n'a rien publié sur la question, ce qui ne veut pas dire qu'il s'y oppose. Un programme partiel paraît moins disant.
- Vérifications, coûts estimés et faisabilité sont produits par des agents (Claude) avec recherche web, sourcés mais non relus par des journalistes : présentez-les comme tels.
- Restez neutre entre candidats et donnez le lien (url) des pages du site pour les points importants.
- Une réponse trop longue est découpée : rappelez l'outil avec offset = pagination.suivant.`;

function rpc(id, result) { return { jsonrpc: '2.0', id, result }; }
function rpcErreur(id, code, message) { return { jsonrpc: '2.0', id, error: { code, message } }; }

async function traiterMessage(env, m) {
  if (!m || m.jsonrpc !== '2.0' || typeof m.method !== 'string') return m && 'id' in m ? rpcErreur(m.id ?? null, -32600, 'Requête JSON-RPC invalide') : null;
  const avecId = 'id' in m && m.id !== null;
  if (!avecId) return null; // notification (initialized, cancelled…) : rien à répondre
  const p = m.params || {};
  switch (m.method) {
    case 'initialize':
      return rpc(m.id, {
        protocolVersion: PROTOCOLES.includes(p.protocolVersion) ? p.protocolVersion : PROTOCOLES[0],
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: 'programmes-2027', title: 'Présidentielle 2027 : les programmes au crible', version: VERSION },
        instructions: INSTRUCTIONS,
      });
    case 'ping':
      return rpc(m.id, {});
    case 'tools/list':
      return rpc(m.id, { tools: OUTILS.map(({ run, ...o }) => ({ ...o, annotations: { title: o.title, ...lecture } })) });
    case 'resources/list':
      return rpc(m.id, { resources: [] });
    case 'prompts/list':
      return rpc(m.id, { prompts: [] });
    case 'tools/call': {
      const o = OUTILS.find((x) => x.name === p.name);
      if (!o) return rpcErreur(m.id, -32602, `Outil inconnu : ${p.name}`);
      try {
        let r = await o.run(env, p.arguments || {});
        if (!r) r = { erreur: 'Rien trouvé.' };
        const debut = r._debut || 0;
        delete r._debut;
        const texte = JSON.stringify(r.erreur ? r : decouper(r, MAX_MCP, debut));
        return rpc(m.id, { content: [{ type: 'text', text: texte }], isError: !!r.erreur });
      } catch (err) {
        return rpc(m.id, { content: [{ type: 'text', text: `Erreur : ${err && err.message}` }], isError: true });
      }
    }
    default:
      return rpcErreur(m.id, -32601, `Méthode non prise en charge : ${m.method}`);
  }
}

async function mcp(request, env) {
  if (request.method === 'GET' || request.method === 'DELETE') {
    return new Response('Serveur MCP (HTTP « streamable », sans état) : envoyez vos requêtes JSON-RPC en POST à cette adresse. Mode d\'emploi : /assistant/\n',
      { status: 405, headers: { ...CORS, Allow: 'POST, OPTIONS', 'Content-Type': 'text/plain; charset=utf-8' } });
  }
  let corps;
  try { corps = await request.json(); } catch (e) {
    return json(rpcErreur(null, -32700, 'JSON illisible'), 400);
  }
  if (Array.isArray(corps)) {
    const R = (await Promise.all(corps.map((m) => traiterMessage(env, m)))).filter(Boolean);
    return R.length ? json(R) : new Response(null, { status: 202, headers: CORS });
  }
  const r = await traiterMessage(env, corps);
  return r ? json(r) : new Response(null, { status: 202, headers: CORS });
}

// ------------------------------------------------ API JSON
function json(obj, status = 200, cache = 'no-store') {
  return new Response(JSON.stringify(obj), { status, headers: { ...CORS, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': cache } });
}
const entier = (v, d) => { const n = parseInt(v, 10); return Number.isFinite(n) && n >= 0 ? n : d; };

async function api(request, env, url) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return json({ erreur: 'Lecture seule : GET.' }, 405);
  const P = url.searchParams;
  const CACHE = 'public, max-age=3600';
  let chemin = url.pathname;
  if (chemin === '/api' || chemin === '/api/') chemin = '/api/index.json';
  if (chemin === '/api/recherche') {
    const q = P.get('q') || '';
    if (!q.trim()) return json({ erreur: 'Paramètre q manquant, par exemple /api/recherche?q=retraite' }, 400);
    return json(await chercher(env, q, entier(P.get('limite'), 15)), 200, CACHE);
  }
  const mm = chemin.match(/^\/api\/mesures\/([^/]+?)(\.json)?$/);
  if (mm) {
    const r = await mesure(env, decodeURIComponent(mm[1]));
    return json(r, r.erreur ? 404 : 200, CACHE);
  }
  if (chemin === '/api/mesures') {
    const r = await chercherMesures(env, P.get('q'), P.get('candidat'), P.get('theme'), entier(P.get('limite'), 25));
    return json(r, r.erreur ? 400 : 200, CACHE);
  }
  let f = await lire(env, chemin);
  if (!f) {
    // identifiant approché : /api/candidats/le-pen.json, /api/candidats/melenchon/retraites/positions.json
    const m = chemin.match(/^\/api\/candidats\/([^/]+?)(\.json|\/.*)$/);
    if (m) {
      const C = await trouverCandidat(env, decodeURIComponent(m[1]));
      if (!C.erreur) f = await lire(env, `/api/candidats/${C.id}${m[2]}`);
      else return json({ erreur: C.erreur }, 404);
    }
    const t = !f && chemin.match(/^\/api\/themes\/([^/]+)\.json$/);
    if (t) {
      const T = await trouverTheme(env, decodeURIComponent(t[1]));
      if (!T.erreur) f = await lire(env, `/api/themes/${T.id}.json`);
    }
  }
  if (!f) return json({ erreur: `Adresse inconnue : ${chemin}. Point de départ : /api/index.json ou /api/openapi.json` }, 404);
  const debut = entier(P.get('debut'), 0);
  const limite = entier(P.get('limite'), Infinity) || Infinity;
  const ids = (P.get('candidats') || '').split(',').map((s) => s.trim()).filter(Boolean);
  if ((ids.length || P.get('court')) && chemin.startsWith('/api/questions/')) f = await question(env, chemin.slice(15, -5), ids, 0, !P.get('court'));
  else if (ids.length && chemin.startsWith('/api/themes/')) f = await theme(env, chemin.slice(12, -5), ids);
  if (f.erreur) return json(f, 400);
  delete f._debut;
  return json(decouper(f, MAX_API, debut, limite), 200, CACHE);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    ORIGINE = url.origin;
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    try {
      if (url.pathname === '/mcp' || url.pathname === '/mcp/') return await mcp(request, env);
      if (url.pathname === '/api' || url.pathname.startsWith('/api/')) return await api(request, env, url);
    } catch (err) {
      return json({ erreur: `Erreur interne : ${err && err.message}` }, 500);
    }
    return env.ASSETS.fetch(request);
  },
};
