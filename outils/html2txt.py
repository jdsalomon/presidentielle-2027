"""Texte lisible d'une page HTML (DOM rendu par Chrome) : retire scripts, styles,
menus, en-têtes, pieds de page et bandeaux cookies ; garde le contenu masqué
(accordéons, onglets). Usage : python3 -I html2txt.py page.html > page.txt"""
import html, re, sys
t = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
t = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer|form|iframe)\b[^>]*>.*?</\1\s*>", " ", t)
t = re.sub(r"(?is)<!--.*?-->", " ", t)
t = re.sub(r"(?is)<(br|/p|/div|/li|/h[1-6]|/tr|/section|/article)\b[^>]*>", "\n", t)
t = re.sub(r"(?is)<h([1-6])\b[^>]*>", lambda m: "\n" + "#" * int(m.group(1)) + " ", t)
t = re.sub(r"(?is)<li\b[^>]*>", "\n- ", t)
t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
cookie = re.compile(r"cookie|consentement|Accepter|Refuser|Gérer le consentement|Voir les préférences", re.I)
out, prev = [], None
for line in t.split("\n"):
    line = re.sub(r"[ \t ]+", " ", line).strip()
    if not line or line == prev or (len(line) < 200 and cookie.search(line)):
        continue
    out.append(line); prev = line
print("\n".join(out))
