#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construit les rapports HTML autonomes (et PDF en option) a partir des fichiers Markdown.

Deux rapports sont geres :
  - principal  : rapport/Rapport_UML_Location_Voitures.md   (Q1 a Q10 + livrables transverses)
  - extension  : extension/rapport/Extension_Plateforme_Intelligente.md   (partie 8 facultative : IA)

Pour chaque rapport :
- conversion Markdown -> HTML (tableaux, sommaire, code) ;
- integration des images du dossier diagrams/ voisin en base64 (HTML autonome) ;
- figures cliquables pour zoomer + liens vers les PNG/SVG ;
- option --pdf : export PDF via Edge/Chrome en mode headless.

Usage :
    python scripts/build_report.py                     # rapport principal (HTML)
    python scripts/build_report.py --pdf               # rapport principal (HTML + PDF)
    python scripts/build_report.py --extension --pdf   # dossier d'extension (HTML + PDF)
    python scripts/build_report.py --all --pdf         # les deux
"""
from __future__ import annotations

import argparse
import base64
import mimetypes
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REPORTS = {
    "main": {
        "md": ROOT / "rapport" / "Rapport_UML_Location_Voitures.md",
        "title": "Rapport UML – Gestion d'une agence de location de voitures",
    },
    "extension": {
        "md": ROOT / "extension" / "rapport" / "Extension_Plateforme_Intelligente.md",
        "title": "Extension facultative – Plateforme intelligente (IA)",
    },
}

try:
    import markdown
except ImportError:
    sys.exit(
        "Le module Python 'markdown' est requis.\n"
        "Installez-le avec :  python -m pip install -r scripts/requirements.txt"
    )

CSS = r"""
:root {
  --bleu: #1a5276;
  --bleu-clair: #eaf2f8;
  --bord: #c9d6e2;
  --texte: #1f2d3d;
  --fond: #ffffff;
  --fond-doux: #f7fafc;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: #eef2f6;
  color: var(--texte);
  font-family: "Segoe UI", Calibri, Arial, sans-serif;
  font-size: 15.5px;
  line-height: 1.62;
}
.page {
  max-width: 1080px;
  margin: 28px auto;
  background: var(--fond);
  padding: 46px 58px 70px;
  box-shadow: 0 2px 18px rgba(20, 40, 70, .12);
  border-radius: 8px;
}
h1, h2, h3, h4 { color: var(--bleu); line-height: 1.25; }
h1 { font-size: 2em; border-bottom: 3px solid var(--bleu); padding-bottom: .25em; margin-top: 1.6em; }
h2 { font-size: 1.55em; border-bottom: 1px solid var(--bord); padding-bottom: .2em; margin-top: 1.8em; }
h3 { font-size: 1.22em; margin-top: 1.5em; }
h4 { font-size: 1.05em; margin-top: 1.2em; }
p { margin: .55em 0 .8em; }
a { color: #1b6ca8; }
ul, ol { margin: .4em 0 .9em; padding-left: 1.5em; }
li { margin: .18em 0; }
strong { color: #12395a; }
code {
  font-family: Consolas, "Cascadia Mono", monospace;
  font-size: .9em;
  background: #eef3f8;
  padding: .1em .35em;
  border-radius: 4px;
}
pre {
  background: #10253a;
  color: #e8f1f8;
  padding: 14px 16px;
  border-radius: 6px;
  overflow-x: auto;
  line-height: 1.45;
}
pre code { background: transparent; color: inherit; padding: 0; }
table {
  border-collapse: collapse;
  width: 100%;
  margin: 12px 0 18px;
  font-size: .93em;
}
th, td {
  border: 1px solid var(--bord);
  padding: 6px 9px;
  vertical-align: top;
  text-align: left;
}
th { background: var(--bleu-clair); color: #12395a; }
tr:nth-child(even) td { background: #fbfdff; }
blockquote {
  margin: 12px 0;
  padding: 8px 16px;
  background: #fef9e7;
  border-left: 4px solid #b7950b;
  border-radius: 0 4px 4px 0;
}
hr { border: none; border-top: 1px solid var(--bord); margin: 28px 0; }

/* Page de garde */
.cover {
  text-align: center;
  padding: 28px 10px 34px;
  border-bottom: 2px solid var(--bord);
  margin-bottom: 26px;
}
.cover .universite { font-size: 1.05em; letter-spacing: .06em; text-transform: uppercase; color: #4a6076; }
.cover .module { margin-top: 6px; color: #4a6076; }
.cover h1 {
  border: none;
  font-size: 2.15em;
  margin: 26px 0 6px;
  color: var(--bleu);
}
.cover .sous-titre { font-size: 1.22em; color: #2c3e50; margin-bottom: 26px; }
.cover .meta {
  display: inline-block;
  text-align: left;
  background: var(--fond-doux);
  border: 1px solid var(--bord);
  border-radius: 8px;
  padding: 12px 26px;
  font-size: .97em;
}
.cover .meta div { margin: 3px 0; }

/* Sommaire */
.toc {
  background: var(--fond-doux);
  border: 1px solid var(--bord);
  border-radius: 8px;
  padding: 10px 26px 12px;
  margin: 22px 0 30px;
}
.toc > ul { list-style: none; padding-left: 0; }
.toc ul { padding-left: 1.15em; }
.toc a { text-decoration: none; }
.toc a:hover { text-decoration: underline; }
.toc > ul > li { margin: .28em 0; font-weight: 600; }
.toc ul ul li { font-weight: 400; font-size: .95em; }

/* Schemas */
figure.diagram {
  margin: 18px 0 22px;
  padding: 12px;
  background: #fcfdfe;
  border: 1px solid var(--bord);
  border-radius: 8px;
  text-align: center;
  overflow: auto;
  max-height: 82vh;
}
figure.diagram img {
  max-width: 100%;
  height: auto;
  cursor: zoom-in;
  border-radius: 4px;
}
figure.diagram.zoomed { text-align: left; }
figure.diagram.zoomed img { max-width: none; cursor: zoom-out; }
figure.diagram figcaption {
  margin-top: 8px;
  font-size: .9em;
  color: #4a6076;
  font-style: italic;
  text-align: center;
}
.hint {
  font-size: .88em;
  color: #52677c;
  background: #eef4f9;
  border-radius: 6px;
  padding: 7px 12px;
  margin: 6px 0 18px;
}

/* Liens de téléchargement des schemas */
.fig-links { font-size: .85em; margin-top: 2px; }
.fig-links a { margin: 0 6px; }

@media (max-width: 760px) {
  .page { padding: 24px 18px 40px; margin: 0; border-radius: 0; }
  body { font-size: 15px; }
}

@media print {
  body { background: #fff; font-size: 11pt; }
  .page { max-width: none; margin: 0; padding: 0; box-shadow: none; }
  figure.diagram { break-inside: avoid; page-break-inside: avoid; overflow: visible; max-height: none; }
  figure.diagram img { max-width: 100% !important; cursor: default; }
  .hint, .no-print { display: none !important; }
  h1, h2, h3 { break-after: avoid; page-break-after: avoid; }
  table, tr { break-inside: avoid; page-break-inside: avoid; }
  a { color: inherit; text-decoration: none; }
  .cover { min-height: 90vh; }
}
"""

JS = r"""
document.querySelectorAll('figure.diagram').forEach(function (fig) {
  fig.addEventListener('click', function (ev) {
    if (ev.target.tagName === 'A') return;
    fig.classList.toggle('zoomed');
  });
});
"""


def embed_images(html: str, md_file: Path) -> str:
    """Remplace les <img src="../diagrams/xxx.png"> par des data URI base64
    et encapsule chaque image dans une <figure class="diagram">."""

    def repl(match: re.Match) -> str:
        img_tag = match.group(1) or match.group(0)
        src_m = re.search(r'src="([^"]+)"', img_tag)
        alt_m = re.search(r'alt="([^"]*)"', img_tag)
        if not src_m:
            return match.group(0)
        src = src_m.group(1)
        alt = alt_m.group(1) if alt_m else ""
        if src.startswith(("http://", "https://", "data:")):
            return match.group(0)
        img_path = (md_file.parent / src).resolve()
        if not img_path.exists():
            print(f"/!\\ Image introuvable : {src}")
            return match.group(0)
        mime = mimetypes.guess_type(img_path.name)[0] or "image/png"
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        alt_esc = alt.replace('"', "&quot;")
        name = img_path.name
        caption = f"<figcaption>{alt}</figcaption>" if alt else ""
        links = (
            f'<div class="fig-links no-print">'
            f'<a href="../diagrams/{name}" target="_blank">Ouvrir l\'image en plein écran</a>'
            f'<a href="../diagrams/{img_path.stem}.svg" target="_blank">Version SVG</a>'
            f"</div>"
        )
        return (
            f'<figure class="diagram">'
            f'<img src="data:{mime};base64,{b64}" alt="{alt_esc}">'
            f"{caption}{links}</figure>"
        )

    # Le Markdown produit <p><img alt="..." src="..." /></p> : on remplace aussi le <p>.
    pattern = re.compile(r"<p>\s*(<img\b[^>]*>)\s*</p>|<img\b[^>]*>", re.S)
    return pattern.sub(repl, html)


def build_html(key: str) -> Path:
    report = REPORTS[key]
    md_file: Path = report["md"]
    html_file = md_file.with_suffix(".html")
    if not md_file.exists():
        sys.exit(f"Fichier Markdown introuvable : {md_file}")
    source = md_file.read_text(encoding="utf-8")

    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists", "md_in_html", "attr_list"],
        extension_configs={"toc": {"title": "Sommaire", "toc_depth": "2-3"}},
    )
    body = md.convert(source)
    body = embed_images(body, md_file)

    title = report["title"]
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
{body}
</div>
<script>{JS}</script>
</body>
</html>
"""
    html_file.write_text(html, encoding="utf-8")
    return html_file


def export_pdf(html_file: Path) -> Path | None:
    """Export PDF optionnel via Microsoft Edge ou Google Chrome (headless)."""
    pdf_file = html_file.with_suffix(".pdf")
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/chromium"),
        Path("/usr/bin/chromium-browser"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]
    browser = next((c for c in candidates if c.exists()), None)
    if browser is None:
        print("Aucun navigateur Chromium trouve (Edge/Chrome) : export PDF ignore.")
        return None
    cmd = [
        str(browser),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_file}",
        html_file.as_uri(),
    ]
    try:
        subprocess.run(cmd, check=True, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as exc:  # noqa: BLE001
        print(f"Export PDF impossible : {exc}")
        return None
    return pdf_file if pdf_file.exists() else None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Construit le(s) rapport(s) HTML (et PDF en option) : rapport principal et/ou dossier d'extension IA."
    )
    parser.add_argument("--pdf", action="store_true", help="Exporter aussi le rapport en PDF (Edge/Chrome requis).")
    parser.add_argument("--extension", action="store_true", help="Construire le dossier d'extension IA (partie 8 facultative).")
    parser.add_argument("--all", action="store_true", help="Construire le rapport principal ET le dossier d'extension IA.")
    args = parser.parse_args()

    keys = ["extension"] if args.extension else (["main", "extension"] if args.all else ["main"])
    for key in keys:
        html_file = build_html(key)
        label = "Extension HTML" if key == "extension" else "Rapport HTML"
        print(f"{label} genere : {html_file.relative_to(ROOT)}")
        if args.pdf:
            pdf = export_pdf(html_file)
            if pdf:
                label_pdf = "Extension PDF " if key == "extension" else "Rapport PDF "
                print(f"{label_pdf} genere : {pdf.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
