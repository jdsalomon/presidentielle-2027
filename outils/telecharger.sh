#!/bin/bash
# Télécharge chaque ligne de outils/manifest.tsv dans programmes/<dossier>/.
# Colonnes du manifeste (TSV, '#' = commentaire) :
#   dossier   fichier(sans extension)   type(pdf|web|dom)   url
# pdf : le fichier est récupéré tel quel (refusé si ce n'est pas un PDF).
# web : la page est rendue par Chrome headless : DOM rendu (.html), capture visuelle (.pdf)
#       et texte (.txt) tiré du DOM, qui garde le contenu replié (accordéons, onglets)
#       que la capture PDF peut omettre.
# pdf : le texte (.txt) vient de pdftotext.
# dom : comme web mais sans capture PDF (pages de détail : une mesure par page).
# Journal : programmes/telechargements.tsv (date, chemin, url, pages, octets, sha256).
# Un fichier déjà présent n'est pas re-téléchargé (supprimer pour forcer).
set -u
R="$(cd "$(dirname "$0")/.." && pwd)"
P="$R/programmes"; LOG="$P/telechargements.tsv"
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="$(mktemp -d)"; trap 'rm -rf "$PROFILE"' EXIT
[ -f "$LOG" ] || printf 'date\tchemin\turl\tpages\toctets\tsha256\n' > "$LOG"
ok=0; ko=0
while IFS=$'\t' read -r dir name kind url; do
  [ -z "${dir:-}" ] && continue; case "$dir" in \#*) continue;; esac
  d="$P/$dir"; mkdir -p "$d"; out="$d/$name.pdf"
  if [ "$kind" = dom ]; then
    [ -s "$d/$name.txt" ] && { echo "= $dir/$name.txt (déjà là)"; continue; }
    "$CH" --headless=new --disable-gpu --virtual-time-budget=15000 --user-data-dir="$PROFILE" \
      --dump-dom "$url" > "$d/$name.html" 2>/dev/null
    python3 -I "$R/outils/html2txt.py" "$d/$name.html" > "$d/$name.txt"
    if [ "$(wc -w < "$d/$name.txt")" -gt 20 ]; then
      printf '%s\t%s\t%s\t-\t%s\t%s\n' "$(date +%F)" "$dir/$name.txt" "$url" "$(stat -f %z "$d/$name.txt")" "$(shasum -a 256 "$d/$name.txt" | cut -c1-64)" >> "$LOG"
      echo "+ $dir/$name.txt"; ok=$((ok+1))
    else echo "! ÉCHEC $dir/$name <- $url (texte vide)"; rm -f "$d/$name.txt" "$d/$name.html"; ko=$((ko+1)); fi
    continue
  fi
  if [ -s "$out" ]; then echo "= $dir/$name.pdf (déjà là)"; continue; fi
  if [ "$kind" = pdf ]; then
    curl -sSL -A "$UA" --max-time 180 -o "$out.part" "$url"
  else
    "$CH" --headless=new --disable-gpu --virtual-time-budget=15000 --user-data-dir="$PROFILE" \
      --dump-dom "$url" > "$d/$name.html" 2>/dev/null
    "$CH" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=15000 \
      --user-data-dir="$PROFILE" --print-to-pdf="$out.part" "$url" >/dev/null 2>&1
  fi
  if [ -s "$out.part" ] && [ "$(head -c 4 "$out.part")" = "%PDF" ]; then
    mv "$out.part" "$out"
    pages=$(pdfinfo "$out" 2>/dev/null | awk '/^Pages:/{print $2}')
    size=$(stat -f %z "$out"); sha=$(shasum -a 256 "$out" | cut -c1-64)
    if [ "$kind" = pdf ]; then pdftotext -layout "$out" "$d/$name.txt" 2>/dev/null
      # PDF scanné (pas de texte) : OCR via le framework Vision de macOS
      [ "$(wc -w < "$d/$name.txt")" -lt 50 ] && swift "$R/outils/ocr.swift" "$out" > "$d/$name.txt" 2>/dev/null
    else python3 -I "$R/outils/html2txt.py" "$d/$name.html" > "$d/$name.txt"; fi
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(date +%F)" "$dir/$name.pdf" "$url" "$pages" "$size" "$sha" >> "$LOG"
    echo "+ $dir/$name.pdf ($pages p.)"; ok=$((ok+1))
  else
    echo "! ÉCHEC $dir/$name <- $url ($(file -b "$out.part" 2>/dev/null | cut -c1-40))"; rm -f "$out.part"; ko=$((ko+1))
  fi
done < "$R/outils/manifest.tsv"
echo "-- $ok téléchargé(s), $ko échec(s)"
