#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construit la presentation PowerPoint (16:9) du mini-projet UML 2 :
    presentation/Presentation_UML_Location_Voitures.pptx

La presentation est generee avec python-pptx a partir des diagrammes PNG
du dossier diagrams/ et extension/diagrams/. Elle comporte 21 diapositives
en francais, avec des notes du presentateur pour chaque diapositive.

Usage :
    python scripts/build_presentation.py
    python scripts/build_presentation.py --pdf   # exporte aussi le PDF si PowerPoint est disponible
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.oxml.ns import qn
    from pptx.oxml import parse_xml
    from lxml import etree
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    sys.exit(
        f"Modules Python manquants ({exc.name}).\n"
        "Installez-les avec :  python -m pip install -r scripts/requirements.txt"
    )

ROOT = Path(__file__).resolve().parent.parent
DIAG = ROOT / "diagrams"
EXT_DIAG = ROOT / "extension" / "diagrams"
OUT_DIR = ROOT / "presentation"
OUT_FILE = OUT_DIR / "Presentation_UML_Location_Voitures.pptx"

# ---------------------------------------------------------------------------
#  Palette et constantes de mise en page
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x1A, 0x52, 0x76)
NAVY_DARK = RGBColor(0x12, 0x39, 0x5A)
BLUE = RGBColor(0x28, 0x74, 0xA6)
LIGHT = RGBColor(0xEA, 0xF2, 0xF8)
CARD = RGBColor(0xF4, 0xF8, 0xFB)
BORDER = RGBColor(0xC9, 0xD6, 0xE2)
GOLD = RGBColor(0xB7, 0x95, 0x0B)
GOLD_LIGHT = RGBColor(0xFE, 0xF9, 0xE7)
GOLD_DARK = RGBColor(0x7D, 0x66, 0x08)
PURPLE = RGBColor(0x7D, 0x3C, 0x98)
PURPLE_LIGHT = RGBColor(0xF5, 0xEE, 0xF8)
PURPLE_BORDER = RGBColor(0xD2, 0xB4, 0xDE)
TEXT = RGBColor(0x1F, 0x2D, 0x3D)
GREY = RGBColor(0x5D, 0x6D, 0x7E)
GREY_LIGHT = RGBColor(0x7F, 0x8C, 0x8D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT = RGBColor(0xF7, 0xFA, 0xFC)

FONT = "Segoe UI"
SW, SH = 13.333, 7.5
FOOTER = "Mini-projet UML 2  •  Gestion d'une agence de location de voitures"


# ---------------------------------------------------------------------------
#  Utilitaires bas niveau
# ---------------------------------------------------------------------------
def _no_shadow(shape) -> None:
    try:
        shape.shadow.inherit = False
    except Exception:  # noqa: BLE001
        pass


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75,
             shape=MSO_SHAPE.RECTANGLE, radius=None):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:  # noqa: BLE001
            pass
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    _no_shadow(sp)
    if sp.has_text_frame:
        sp.text_frame.text = ""
    return sp


def add_rich_runs(p, text, size, color, bold=False, italic=False, font=FONT):
    """Ajoute des runs a un paragraphe ; **texte** produit du gras."""
    parts = re.split(r"(\*\*.+?\*\*)", text)
    for part in parts:
        if not part:
            continue
        b, t = bold, part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            t, b = part[2:-2], True
        r = p.add_run()
        r.text = t
        r.font.size = Pt(size)
        r.font.bold = b
        r.font.italic = italic
        r.font.name = font
        r.font.color.rgb = color


def add_text(slide, x, y, w, h, text, size=14, color=TEXT, bold=False, italic=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.02, line_spacing=1.0,
             space_after=0, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        add_rich_runs(p, line, size, color, bold=bold, italic=italic, font=font)
    return tb


def _set_bullet(p, char, color_hex, mar_l_in, indent_in, size_pct=100):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(mar_l_in))))
    pPr.set("indent", str(int(Inches(indent_in))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buClr", "a:buFont", "a:buSzPct"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(buClr, qn("a:srgbClr"))
    srgb.set("val", color_hex)
    buSz = etree.SubElement(pPr, qn("a:buSzPct"))
    buSz.set("val", str(size_pct * 1000))
    buFont = etree.SubElement(pPr, qn("a:buFont"))
    buFont.set("typeface", "Arial")
    buChar = etree.SubElement(pPr, qn("a:buChar"))
    buChar.set("char", char)


def hexcolor(rgb: RGBColor) -> str:
    return str(rgb)


def add_bullets(slide, x, y, w, h, items, size=15, color=TEXT, bullet_color=NAVY,
                space_after=7, line_spacing=0.98, sub_color=GREY, bold=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, item in enumerate(items):
        level = 0
        text = item
        if isinstance(item, tuple):
            text, level = item[0], item[1]
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after if level == 0 else max(space_after - 3, 2))
        if level == 0:
            _set_bullet(p, "•", hexcolor(bullet_color), 0.23, -0.23, 105)
            add_rich_runs(p, text, size, color, bold=bold)
        else:
            _set_bullet(p, "–", "5D6D7E", 0.52, -0.2, 100)
            add_rich_runs(p, text, max(size - 2.5, 9), sub_color)
    return tb


def add_card(slide, x, y, w, h, fill=CARD, line=BORDER, radius=0.055):
    return add_rect(slide, x, y, w, h, fill=fill, line=line, line_w=0.75,
                    shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)


def add_header_card(slide, x, y, w, h, header, header_fill=NAVY, header_size=12.5,
                    fill=CARD, line=BORDER, header_color=WHITE):
    add_card(slide, x, y, w, h, fill=fill, line=line)
    add_rect(slide, x, y, w, 0.56 if header_size >= 12 else 0.5, fill=header_fill,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    add_rect(slide, x, y + 0.3, w, 0.26, fill=header_fill)
    add_text(slide, x + 0.16, y + 0.02, w - 0.3, 0.5, header, size=header_size, bold=True,
             color=header_color, anchor=MSO_ANCHOR.MIDDLE)


def add_callout(slide, x, y, w, h, text, accent=GOLD, fill=GOLD_LIGHT, size=12,
                line=None, text_color=TEXT):
    add_rect(slide, x, y, w, h, fill=fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    add_rect(slide, x, y + 0.1, 0.07, h - 0.2, fill=accent)
    add_text(slide, x + 0.2, y + 0.04, w - 0.32, h - 0.08, text, size=size, color=text_color,
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)


def add_picture_fit(slide, img: Path, x, y, w, h, border=True, border_color=BORDER):
    if not img.exists():
        print(f"/!\\ Image introuvable : {img}")
        add_rect(slide, x, y, w, h, fill=CARD, line=BORDER)
        return (x, y, w, h)
    with Image.open(img) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    slide.shapes.add_picture(str(img), Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        add_rect(slide, px, py, pw, ph, fill=None, line=border_color, line_w=0.75)
    return (px, py, pw, ph)


def add_figure(slide, img: Path, x, y, w, h, caption=None, caption_h=0.32, caption_size=9.5,
               caption_color=GREY, caption_bold=False, pad=0.03):
    img_h = h - (caption_h if caption else 0)
    box = add_picture_fit(slide, img, x + pad, y + pad, w - 2 * pad, img_h - 2 * pad)
    if caption:
        add_text(slide, x, y + h - caption_h, w, caption_h, caption, size=caption_size,
                 italic=not caption_bold, bold=caption_bold, color=caption_color,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.95)
    return box


def add_kpi(slide, x, y, w, h, value, label, value_color=NAVY, fill=CARD, line=BORDER,
            value_size=30, label_size=10.5):
    add_card(slide, x, y, w, h, fill=fill, line=line)
    add_text(slide, x + 0.08, y + 0.1, w - 0.16, h * 0.52, value, size=value_size, bold=True,
             color=value_color, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, x + 0.12, y + h * 0.58, w - 0.24, h * 0.36, label, size=label_size,
             color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP, line_spacing=0.92)


def add_number_badge(slide, x, y, d, number, fill=NAVY, color=WHITE, size=18):
    add_rect(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    add_text(slide, x, y, d, d, str(number), size=size, bold=True, color=color,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def add_pill(slide, x, y, w, h, text, fill, color, size=10.5, line=None):
    add_rect(slide, x, y, w, h, fill=fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    add_text(slide, x, y, w, h, text, size=size, bold=True, color=color,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------------------
#  Habillage des diapositives de contenu
# ---------------------------------------------------------------------------
def content_slide(prs, title, section):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    page = len(prs.slides)
    # barre d'accent + titre
    add_rect(slide, 0.40, 0.33, 0.075, 0.58, fill=GOLD)
    tsize = 25 if len(title) <= 54 else 22.5
    add_text(slide, 0.60, 0.24, 10.15, 0.78, title, size=tsize, bold=True, color=NAVY,
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.95)
    add_text(slide, 10.75, 0.40, 2.03, 0.32, section.upper(), size=9, bold=True, color=GREY,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, 0.55, 1.075, 12.23, 0.014, fill=BORDER)
    # pied de page
    add_rect(slide, 0.55, 7.075, 12.23, 0.01, fill=BORDER)
    add_text(slide, 0.55, 7.13, 9.0, 0.25, FOOTER, size=8.5, color=GREY_LIGHT,
             anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 11.6, 7.13, 1.18, 0.25, f"{page:02d}", size=8.5, bold=True, color=GREY,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    return slide


def add_table(slide, x, y, w, col_widths, data, row_heights, font_size=11.5, header_size=11.5,
              header_fill=NAVY, first_col_bold=False, aligns=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w),
                                   Inches(sum(row_heights)))
    table = shape.table
    tbl = table._tbl
    tblPr = tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "1")
    for i, cw in enumerate(col_widths):
        table.columns[i].width = Inches(cw)
    for r in range(rows):
        table.rows[r].height = Inches(row_heights[r])
        for c in range(cols):
            cell = table.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 == 1 else ROW_ALT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 0.95
            if aligns and aligns[c] is not None:
                p.alignment = aligns[c]
            if r == 0:
                add_rich_runs(p, data[r][c], header_size, WHITE, bold=True)
            else:
                add_rich_runs(p, data[r][c], font_size, TEXT, bold=(first_col_bold and c == 0))
    return table


# ---------------------------------------------------------------------------
#  Diapositives
# ---------------------------------------------------------------------------
def slide_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, SW, SH, fill=NAVY)
    # decorations
    add_rect(slide, 0, 0, SW, 0.12, fill=GOLD)
    add_rect(slide, 0, SH - 0.12, SW, 0.12, fill=GOLD)
    ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.55), Inches(-1.35), Inches(7.6), Inches(7.6))
    ring.fill.background()
    ring.line.color.rgb = RGBColor(0x2E, 0x6D, 0x94)
    ring.line.width = Pt(1.25)
    _no_shadow(ring)
    ring2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.3), Inches(4.1), Inches(6.2), Inches(6.2))
    ring2.fill.background()
    ring2.line.color.rgb = RGBColor(0x24, 0x5D, 0x82)
    ring2.line.width = Pt(1.0)
    _no_shadow(ring2)

    add_text(slide, 0.8, 0.62, 7.4, 0.3, "LICENCE GÉNIE LOGICIEL – ILSI  •  MODULE MODÉLISATION UML 2  •  2026-2027",
             size=10.5, bold=True, color=RGBColor(0xAE, 0xD6, 0xF1))
    add_rect(slide, 0.8, 1.06, 0.95, 0.06, fill=GOLD)
    add_text(slide, 0.8, 1.25, 7.35, 1.9, "Gestion d'une agence\nde location de voitures",
             size=38, bold=True, color=WHITE, line_spacing=0.95)
    add_text(slide, 0.8, 3.22, 7.3, 0.75,
             "Mini-projet UML 2 — De l'analyse des besoins à l'architecture logicielle",
             size=17, color=RGBColor(0xD6, 0xEA, 0xF8), line_spacing=1.05)
    # badges
    bx = 0.8
    for label, w in (("Q1 – Q10", 1.25), ("26 + 8 diagrammes PlantUML", 2.85), ("Extension IA incluse", 2.15)):
        add_pill(slide, bx, 4.1, w, 0.42, label, fill=RGBColor(0x24, 0x63, 0x8C),
                 color=RGBColor(0xEA, 0xF4, 0xFB), size=10.5)
        bx += w + 0.16
    # meta
    meta = [
        ("Étudiants", "[Nom 1] – [Nom 2] – [Nom 3]"),
        ("Groupe", "[Groupe / binôme / trinôme]"),
        ("Enseignant", "[Nom de l'enseignant]"),
        ("Date de remise", "[JJ/MM/AAAA]"),
    ]
    my = 5.05
    for label, value in meta:
        add_text(slide, 0.8, my, 1.55, 0.3, label, size=11.5, bold=True, color=RGBColor(0xAE, 0xD6, 0xF1),
                 anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, 2.35, my, 5.6, 0.3, value, size=12, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        my += 0.38
    add_text(slide, 0.8, 6.85, 7.4, 0.3,
             "PlantUML 1.2026.10  •  Markdown  •  Python 3  •  sources .puml reproductibles",
             size=9.5, color=RGBColor(0x9F, 0xC5, 0xDE))

    # collage de 4 vignettes
    cards = [
        ("diagrams/Q04_classes_domaine.png", 8.55, 1.45),
        ("diagrams/Q01b_cas_utilisation_reservation.png", 10.85, 1.45),
        ("diagrams/Q07a_etats_vehicule.png", 8.55, 4.05),
        ("diagrams/Q10c_deploiement.png", 10.85, 4.05),
    ]
    for rel, cx, cy in cards:
        add_card(slide, cx, cy, 2.15, 2.35, fill=WHITE, line=None, radius=0.06)
        add_picture_fit(slide, ROOT / rel, cx + 0.1, cy + 0.1, 1.95, 2.15, border=False)
    set_notes(slide,
              "Bonjour, nous présentons notre mini-projet UML 2 : la gestion d'une agence de location de voitures. "
              "Le dossier couvre les trois phases demandées, de l'analyse des besoins à l'architecture logicielle, "
              "avec 26 diagrammes PlantUML pour le socle Q1 à Q10 et un dossier séparé de 8 diagrammes pour l'extension facultative. "
              "Pensez à remplacer les prénoms, le groupe, l'enseignant et la date avant la soutenance.")
    return slide


def slide_sommaire(prs):
    slide = content_slide(prs, "Sommaire", "Plan")
    items = [
        ("Contexte, besoins et démarche", "Cahier des charges  •  BF / BNF / RG  •  hypothèses et livrables"),
        ("Phase 1 – Analyse fonctionnelle et domaine", "Q1 cas d'utilisation  •  Q2 descriptions  •  Q3 DSS  •  Q4 classes  •  Q5 objets"),
        ("Phase 2 – Modélisation dynamique", "Q6 activités (réservation, restitution)  •  Q7 machines à états"),
        ("Phase 3 – Conception orientée objet", "Q8 séquences BCE  •  Q9 classes de conception  •  Q10 architecture"),
        ("Synthèse transverse", "Dictionnaire de données  •  matrice de traçabilité  •  cohérence globale"),
        ("Extension facultative – partie 8", "Plateforme intelligente : 8 diagrammes EXT01–EXT08, dossier séparé"),
    ]
    xs, ys, w, h = (0.55, 6.80), (1.42, 2.98, 4.54), 5.98, 1.42
    for i, (t1, t2) in enumerate(items):
        x = xs[i % 2]
        y = ys[i // 2]
        add_card(slide, x, y, w, h, fill=CARD, line=BORDER)
        add_number_badge(slide, x + 0.22, y + 0.36, 0.7, i + 1)
        add_text(slide, x + 1.1, y + 0.22, w - 1.3, 0.42, t1, size=16, bold=True, color=NAVY,
                 anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 1.1, y + 0.68, w - 1.3, 0.6, t2, size=11.5, color=GREY,
                 anchor=MSO_ANCHOR.TOP, line_spacing=1.0)
    add_text(slide, 0.55, 6.35, 12.23, 0.4,
             "Démonstration illustrée par les 34 diagrammes du projet (26 pour le socle + 8 pour l'extension).",
             size=11.5, italic=True, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    set_notes(slide,
              "Le plan suit les trois phases de l'énoncé. Nous commençons par le contexte et les besoins, puis la phase 1 "
              "d'analyse (cas d'utilisation, descriptions, DSS, domaine, objets), la phase 2 dynamique (activités, états), "
              "la phase 3 de conception (séquences BCE, classes de conception, architecture). Nous terminons par la synthèse "
              "transverse et l'extension facultative, traitée dans un dossier séparé.")
    return slide


def slide_contexte(prs):
    slide = content_slide(prs, "Contexte et objectifs du projet", "Introduction")
    bullets = [
        "**Besoin** : informatiser le parc automobile, les clients, les réservations, les contrats, les retours et les paiements d'une agence de location.",
        "**Parc** : 5 catégories de véhicules (économiques, citadines, berlines, SUV, utilitaires), chacune avec un tarif journalier.",
        "**Objectif** : partir d'un cahier des charges en langage naturel et produire une modélisation UML cohérente, de l'analyse à la conception.",
        "**Démarche** : 3 phases et 10 questions (Q1 à Q10) ; hypothèses H1–H10 explicitées et justifiées dans le rapport.",
        "**Outil** : PlantUML 1.2026.10, diagrammes « as code » : sources .puml versionnables, reproductibles et modifiables.",
        "**Périmètre** : dossier de modélisation — le développement logiciel n'est pas exigé par la consigne.",
    ]
    add_bullets(slide, 0.55, 1.38, 7.35, 5.5, bullets, size=15.5, space_after=10, line_spacing=1.0)

    kx1, kx2 = 8.25, 10.55
    add_kpi(slide, kx1, 1.42, 2.15, 1.35, "3", "phases de modélisation")
    add_kpi(slide, kx2, 1.42, 2.15, 1.35, "Q1–Q10", "questions traitées", value_size=24)
    add_kpi(slide, kx1, 2.92, 2.15, 1.35, "26", "diagrammes PlantUML")
    add_kpi(slide, kx2, 2.92, 2.15, 1.35, "+8", "diagrammes d'extension", value_color=PURPLE)
    add_card(slide, 8.25, 4.45, 4.45, 1.75, fill=LIGHT, line=None)
    add_text(slide, 8.43, 4.58, 4.1, 1.5,
             "**Livrables**\nRapport principal : 55 pages, 26 figures.\nDossier d'extension séparé : 27 pages, 8 figures.\nRapports HTML autonomes + PDF, sources et scripts.",
             size=12, color=TEXT, line_spacing=1.08, space_after=2)
    add_callout(slide, 8.25, 6.38, 4.45, 0.5, "100 % reproductible avec Java + PlantUML", accent=PURPLE,
                fill=PURPLE_LIGHT, size=10.5, text_color=NAVY_DARK)
    set_notes(slide,
              "Le contexte est celui d'une agence qui veut informatiser son activité : parc, clients, réservations, contrats, retours et paiements. "
              "Nous avons retenu une démarche en trois phases et dix questions. L'outil PlantUML a été choisi parce que les diagrammes sont du texte : "
              "ils sont lisibles, comparables et régénérables par script. Le développement logiciel n'était pas obligatoire ; nous livrons donc un dossier "
              "de modélisation complet et reproductible.")
    return slide


def slide_besoins(prs):
    slide = content_slide(prs, "Besoins fonctionnels, non fonctionnels et règles de gestion", "Analyse des besoins")
    cards = [
        (0.55, "BESOINS FONCTIONNELS  •  BF01–BF17", NAVY, [
            "**Clients** : inscription, authentification, permis, historique des locations.",
            "**Parc** : véhicules, catégories et tarifs journaliers, maintenance.",
            "**Réservations** : disponibilités, options (GPS, siège enfant, assurance), confirmation, annulation.",
            "**Contrats** : vérification identité et permis, caution, conditions, remise du véhicule.",
            "**Retours** : kilométrage, carburant, dommages, frais de retard et facture définitive.",
            "**Paiements** : espèces, carte, virement ; règlement d'une facture en plusieurs fois.",
            "**Tableau de bord** : parc, locations en cours, taux d'utilisation, chiffre d'affaires, impayés.",
        ], 11.5),
        (4.665, "NON FONCTIONNELS  •  BNF01–BNF09", BLUE, [
            "**Sécurité** : authentification, contrôle des rôles, mots de passe hachés.",
            "**Intégrité** : immatriculation unique, pas de réservation confirmée chevauchante.",
            "**Atomicité** : contrat, retour et paiement tout ou rien.",
            "**Traçabilité** : historique des locations et de toutes les transactions.",
            "**Performance** : disponibilités et tableau de bord en temps interactif.",
            "**Maintenabilité** : domaine indépendant de l'IHM, du SGBD et du framework.",
            "**Portabilité** : accès par navigateur, sans installation côté client.",
            "**Paiements** : pas de double débit, un paiement refusé n'est jamais enregistré.",
        ], 11.5),
        (8.78, "RÈGLES DE GESTION  •  RG01–RG15", GOLD, [
            "**RG01–RG02** : immatriculation unique ; un véhicule appartient à une seule catégorie.",
            "**RG04** : deux réservations confirmées du même véhicule ne se chevauchent pas.",
            "**RG06** : un véhicule en maintenance ne peut pas être loué.",
            "**RG09** : un permis valide est obligatoire pour établir un contrat.",
            "**RG10** : kilométrage final ≥ kilométrage initial.",
            "**RG11–RG13** : contrat clôturé ⇒ facture ; facture payable en plusieurs fois ; retard ⇒ frais.",
            "**RG07 / RG14 / RG15** : au plus un contrat par réservation ; jamais de contrat si annulée ; un seul contrat actif par véhicule.",
            "**Formalisation** : OCL, multiplicités, gardes d'états et contrôles de conception.",
        ], 11.5),
    ]
    for x, header, color, bullets, size in cards:
        add_header_card(slide, x, 1.38, 4.0, 5.48, header, header_fill=color, header_size=11.5, fill=CARD)
        add_bullets(slide, x + 0.16, 2.06, 3.7, 4.7, bullets, size=size, space_after=5.5,
                    line_spacing=0.95, bullet_color=color)
    set_notes(slide,
              "Les besoins sont numérotés pour être tracés dans les modèles : 17 besoins fonctionnels, 9 non fonctionnels et 15 règles de gestion. "
              "Les besoins fonctionnels reprennent les six domaines du cahier des charges plus le tableau de bord du responsable. "
              "Les règles de gestion ne restent pas du texte : chacune est traduite par une multiplicité, une contrainte OCL, une garde de transition "
              "ou un contrôle dans la conception. C'est ce que montre la matrice de traçabilité.")
    return slide


def slide_demarche(prs):
    slide = content_slide(prs, "Démarche et livrables", "Introduction")
    data = [
        ["Phase", "Questions", "Diagrammes et livrables"],
        ["**1 – Analyse fonctionnelle et domaine**", "Q1 – Q5", "2 cas d'usage (Q1), 4 descriptions (Q2), 5 DSS (Q3), classes du domaine (Q4), objets (Q5)"],
        ["**2 – Modélisation dynamique**", "Q6 – Q7", "2 activités avec couloirs (Q6), 4 machines à états (Q7)"],
        ["**3 – Conception orientée objet**", "Q8 – Q10", "5 séquences BCE (Q8), classes de conception en 3 vues (Q9), paquetages, composants, déploiement (Q10)"],
        ["**Transverse**", "—", "Besoins BF/BNF/RG, dictionnaire de données, matrice de traçabilité, conclusion"],
    ]
    add_table(slide, 0.55, 1.42, 7.55, [2.0, 0.95, 4.6], data,
              [0.44, 0.84, 0.7, 0.9, 0.68], font_size=10.8, header_size=11)
    add_callout(slide, 0.55, 5.18, 7.55, 1.45,
                "**Hypothèses H1–H10** — explicitées et justifiées dans le rapport : un contrat découle d'une réservation confirmée, "
                "périodes [dateDébut, dateFin[, 5 jours = 5 × 300 DH, caution distincte des paiements de facture, facture créée à la clôture du contrat…",
                size=11.5)
    add_header_card(slide, 8.35, 1.42, 4.43, 5.1, "LIVRABLES DU DOSSIER", header_fill=NAVY, header_size=12)
    add_bullets(slide, 8.52, 2.12, 4.1, 4.25, [
        "Rapport principal : **55 pages, 26 figures**.",
        "Dossier d'extension séparé : **27 pages, 8 figures**.",
        "**34 sources PlantUML** (.puml) et images PNG + SVG.",
        "Dictionnaire de données et traduction relationnelle indicative.",
        "Matrice de traçabilité BF / RG / BNF → modèles.",
        "Scripts de régénération et README.",
    ], size=12.5, space_after=7, line_spacing=0.96)
    add_pill(slide, 8.52, 5.75, 4.08, 0.42, "Rapports HTML autonomes + PDF", fill=GOLD_LIGHT, color=GOLD_DARK, line=BORDER)
    set_notes(slide,
              "Cette diapositive résume la démarche : chaque phase répond à des questions précises et produit des livrables identifiés. "
              "Les hypothèses H1 à H10 ont été posées pour lever les ambiguïtés du langage naturel ; elles sont appliquées de façon cohérente dans tous les diagrammes. "
              "Le rapport principal fait 55 pages, le dossier d'extension 27 pages ; tous les scripts permettent de tout régénérer.")
    return slide


def slide_q1_global(prs):
    slide = content_slide(prs, "Q1 – Cas d'utilisation : vue globale", "Phase 1  •  Analyse")
    add_figure(slide, DIAG / "Q01a_cas_utilisation_global.png", 0.45, 1.25, 4.6, 5.7,
               "Q1a – Diagramme global des cas d'utilisation", caption_h=0.3)
    bullets = [
        "**Acteurs principaux** : Client, Employé, Responsable — généralisations Utilisateur ← Client / Employé et Employé ← Responsable.",
        "**Acteur secondaire** : Passerelle de paiement (autorisation des paiements par carte).",
        "**Cas structurants** : Réserver un véhicule, Établir un contrat, Restituer un véhicule, Régler une facture, Programmer une maintenance, Gérer le parc, Tableau de bord.",
        "**«include»** : comportement toujours exécuté (Vérifier la disponibilité, S'authentifier, Calculer le montant prévisionnel).",
        "**«extend»** : comportement optionnel ou conditionnel (Ajouter des options, Annuler une réservation…).",
        "**Généralisation** entre cas : les cas spécialisés héritent du comportement du cas général (Réserver un véhicule).",
        "**Extension IA** : acteurs Service IA et Data Scientist, cas UC-IA1 à UC-IA7 (diagramme EXT01, dossier séparé).",
    ]
    add_bullets(slide, 5.35, 1.42, 7.43, 5.35, bullets, size=14, space_after=9, line_spacing=0.98)
    set_notes(slide,
              "Le diagramme global identifie trois acteurs principaux et un acteur secondaire, la passerelle de paiement. "
              "Les généralisations d'acteurs évitent de dupliquer les cas communs : un client est un utilisateur, un responsable est un employé. "
              "Les relations include et extend sont justifiées une par une dans le rapport. Le diagramme détaillé du sous-système Réservation est sur la diapositive suivante.")
    return slide


def slide_q1_detail(prs):
    slide = content_slide(prs, "Q1 – Sous-système « Réservation »", "Phase 1  •  Analyse")
    add_figure(slide, DIAG / "Q01b_cas_utilisation_reservation.png", 0.55, 1.30, 7.75, 3.95,
               "Q1b – Cas d'utilisation du sous-système Réservation", caption_h=0.3)
    add_callout(slide, 0.55, 5.45, 7.75, 1.35,
                "**Lecture** — le client consulte les disponibilités, réserve avec ses options et confirme sa demande ; "
                "l'employé accepte ou refuse la réservation ; le client peut annuler avant l'établissement du contrat.",
                size=12)
    bullets = [
        "**Cas inclus** («include») : Vérifier la disponibilité, Calculer le montant prévisionnel, S'authentifier, Consulter ses réservations.",
        "**Extensions** («extend») : Ajouter des options (GPS, siège enfant, assurance complémentaire), Annuler une réservation.",
        "**Acteurs** : Client et Employé ; le Responsable supervise via le tableau de bord.",
        "**Q2** : quatre cas décrits textuellement — Réserver un véhicule, Établir un contrat, Restituer un véhicule, Régler une facture.",
    ]
    add_bullets(slide, 8.6, 1.42, 4.18, 5.35, bullets, size=13, space_after=10, line_spacing=0.98)
    set_notes(slide,
              "Ce diagramme détaille le sous-système de réservation. Le client peut ajouter des options et annuler avant le contrat : ce sont des extensions, "
              "car elles ne se produisent pas systématiquement. En revanche, la vérification de la disponibilité et le calcul du montant sont inclus dans le cas Réserver. "
              "Les quatre cas principaux font l'objet d'une description textuelle complète, présentée sur la diapositive suivante.")
    return slide


def slide_q2(prs):
    slide = content_slide(prs, "Q2 – Descriptions textuelles des cas d'utilisation", "Phase 1  •  Analyse")
    data = [
        ["Cas", "Acteurs", "Scénario nominal (résumé)", "Exceptions / postconditions"],
        ["**UC-RES**\nRéserver un véhicule", "Client\n(Employé pour l'acceptation)",
         "Choisir dates, catégorie, véhicule et options → vérifier la disponibilité → calculer le montant prévisionnel → confirmer la demande.",
         "Véhicule indisponible, dates invalides (RG05), chevauchement (RG04) ; réservation EN_ATTENTE puis CONFIRMÉE, REFUSÉE ou ANNULÉE."],
        ["**UC-CON**\nÉtablir un contrat", "Employé\nClient",
         "Retrouver la réservation confirmée → vérifier identité et permis → saisir kilométrage, carburant, caution et conditions → signature et remise du véhicule.",
         "Permis invalide (RG09), réservation absente ou annulée (RG14) ; contrat ACTIF, véhicule EN_LOCATION."],
        ["**UC-RET**\nRestituer un véhicule", "Employé\nClient, Système",
         "Relever la date effective, le kilométrage final, le carburant et les dommages → calculer les frais → clôturer le contrat → générer la facture.",
         "Kilométrage final < kilométrage initial (RG10) ; contrat CLÔTURÉ, facture ÉMISE, véhicule en maintenance si nécessaire."],
        ["**UC-PAY**\nRégler une facture", "Client, Employé\nPasserelle bancaire",
         "Choisir la facture et le mode de paiement → autoriser le paiement → enregistrer le paiement → mettre à jour le solde et le statut.",
         "Paiement refusé (BNF09), montant invalide ; facture PARTIELLEMENT_RÉGLÉE ou RÉGLÉE (RG12)."],
    ]
    add_table(slide, 0.55, 1.38, 12.23, [1.85, 1.85, 4.65, 3.88], data,
              [0.44, 1.12, 1.12, 1.12, 1.12], font_size=10.8, header_size=11.5)
    add_callout(slide, 0.55, 6.38, 12.23, 0.5,
                "Chaque fiche précise : nom, objectif, acteurs, préconditions, déclencheur, scénario nominal, scénarios alternatifs, exceptions, postconditions et règles de gestion.",
                size=11, accent=BLUE, fill=LIGHT)
    set_notes(slide,
              "Les quatre cas sont décrits avec la même structure : objectif, acteurs, préconditions, déclencheur, scénario nominal, scénarios alternatifs, exceptions, "
              "postconditions et règles de gestion. Le tableau ne montre qu'un résumé du scénario nominal et des exceptions ; les fiches complètes sont dans le rapport, section 3.2. "
              "On retrouve dans chaque cas les règles RG04, RG05, RG09, RG10, RG12 et RG14.")
    return slide


def slide_q3(prs):
    slide = content_slide(prs, "Q3 – Diagrammes de séquence système (DSS)", "Phase 1  •  Analyse")
    figs = [
        ("Q03a_dss_reservation_reussie.png", "Q3a\nRéservation réussie"),
        ("Q03b_dss_vehicule_indisponible.png", "Q3b\nVéhicule indisponible"),
        ("Q03c_dss_etablissement_contrat.png", "Q3c\nÉtablissement du contrat"),
        ("Q03d_dss_retour_retard.png", "Q3d\nRetour avec retard"),
        ("Q03e_dss_paiement_partiel.png", "Q3e\nPaiement partiel"),
    ]
    w = (12.23 - 4 * 0.15) / 5
    for i, (name, cap) in enumerate(figs):
        x = 0.55 + i * (w + 0.15)
        add_figure(slide, DIAG / name, x, 1.30, w, 4.55, cap, caption_h=0.52, caption_size=10)
    add_callout(slide, 0.55, 6.08, 12.23, 0.8,
                "**Système boîte noire** — aucun contrôleur ni objet métier n'apparaît ; les fragments alt, opt et loop modélisent les alternatives, les options et les paiements multiples ; "
                "les cinq scénarios sont commentés dans le rapport (§3.3).",
                size=11.5, accent=BLUE, fill=LIGHT)
    set_notes(slide,
              "Les cinq diagrammes de séquence système respectent la consigne : le système est une boîte noire, on ne montre que les messages échangés avec les acteurs. "
              "Le fragment alt traite le véhicule indisponible ou le paiement partiel, opt les options, et loop les paiements multiples. "
              "Chaque DSS est commenté dans le rapport et sera transformé en séquence de conception avec le patron BCE en Q8.")
    return slide


def slide_q4(prs):
    slide = content_slide(prs, "Q4 – Modèle du domaine", "Phase 1  •  Analyse")
    add_figure(slide, DIAG / "Q04_classes_domaine.png", 0.45, 1.28, 8.1, 5.68,
               "Q4 – Diagramme de classes du domaine (indépendant des technologies)", caption_h=0.3)
    bullets = [
        "**Concepts** : Utilisateur, Client, Employé, Responsable, PermisConduire ; Catégorie, Véhicule, Maintenance ; Réservation, LigneOption, Contrat, Retour, Facture, Paiement, OptionLocation.",
        "**Héritage** : Utilisateur ← Client, Employé ; Employé ← Responsable.",
        "**4 compositions justifiées** : Réservation ◆— LigneOption, Contrat ◆— Retour, Facture ◆— Paiement, Véhicule ◆— Maintenance.",
        "**Aucune agrégation** : les autres liens sont des associations avec multiplicités (traduction de RG01–RG15).",
        "**Catégorie = entité de données** : pas d'héritage par type de véhicule.",
        "**7 énumérations** : ÉtatVéhicule, StatutRéservation, StatutContrat, StatutFacture, ModePaiement, NiveauCarburant, TypeMaintenance.",
        "**Contraintes OCL** : dates, chevauchement, permis, kilométrage, cohérence contrat / réservation.",
        "**Indépendant de la technologie** : aucune référence SGBD, IHM ou framework.",
    ]
    add_bullets(slide, 8.7, 1.38, 4.08, 5.55, bullets, size=11.5, space_after=7, line_spacing=0.95)
    set_notes(slide,
              "Le modèle du domaine reste volontairement indépendant de toute technologie. Nous justifions chaque héritage et chaque composition : "
              "les quatre compositions correspondent à des objets qui n'ont pas d'existence propre sans leur parent. Nous n'utilisons pas d'agrégation. "
              "Les quinze règles de gestion sont traduites par les multiplicités et les contraintes OCL, par exemple l'unicité de l'immatriculation ou la cohérence des dates.")
    return slide


def slide_q5(prs):
    slide = content_slide(prs, "Q5 – Diagramme d'objets : un scénario concret", "Phase 1  •  Analyse")
    add_figure(slide, DIAG / "Q05_diagramme_objets.png", 0.45, 1.30, 6.95, 5.65,
               "Q5 – Diagramme d'objets : location de Ahmed El Amrani", caption_h=0.3)
    add_header_card(slide, 7.65, 1.38, 5.13, 2.72, "LE SCÉNARIO", header_fill=NAVY, header_size=12)
    add_bullets(slide, 7.82, 2.06, 4.8, 1.95, [
        "**Client** : Ahmed El Amrani",
        "**Véhicule** : Toyota Yaris — 12345-A-6",
        "**Catégorie** : CAT-ECO — 300 DH par jour",
        "**Période** : 10 → 15 janvier 2027, soit 5 jours",
        "**Montant** : 5 × 300 = 1 500 DH",
    ], size=12, space_after=3.5, line_spacing=0.95)
    add_header_card(slide, 7.65, 4.3, 5.13, 2.62, "RÈGLEMENT ET CONFORMITÉ", header_fill=GOLD, header_size=12)
    add_bullets(slide, 7.82, 4.98, 4.8, 1.85, [
        "**Paiement** : 1 000 DH par carte + 500 DH en espèces → facture RÉGLÉE.",
        "**Cycle complet** : retour enregistré, contrat CLÔTURÉ, véhicule DISPONIBLE sous réserve des réservations existantes.",
        "**Règles vérifiées** : RG03, RG07, RG08, RG11, RG12, RG15.",
    ], size=11.5, space_after=4, line_spacing=0.95)
    set_notes(slide,
              "Le diagramme d'objets concretise le modèle du domaine sur le scénario de l'énoncé : Ahmed El Amrani loue une Toyota Yaris de catégorie économique, "
              "du 10 au 15 janvier 2027, pour 5 jours à 300 dirhams par jour, soit 1 500 dirhams. Il règle 1 000 dirhams par carte et 500 en espèces, "
              "la facture est donc réglée en deux paiements. Tous les objets et liens sont conformes aux multiplicités et aux règles de gestion.")
    return slide


def slide_q6(prs):
    slide = content_slide(prs, "Q6 – Diagrammes d'activité : réservation et restitution", "Phase 2  •  Dynamique")
    add_figure(slide, DIAG / "Q06a_activite_reservation.png", 0.55, 1.28, 6.0, 4.65,
               "Q6a – Processus de réservation", caption_h=0.3)
    add_figure(slide, DIAG / "Q06b_activite_restitution.png", 6.78, 1.28, 6.0, 4.65,
               "Q6b – Processus de restitution", caption_h=0.3)
    add_callout(slide, 0.55, 6.08, 12.23, 0.8,
                "**Couloirs Client / Employé / Système** — la boucle de correction du kilométrage (RG10), le calcul des frais (retard, dommages, carburant) "
                "et la mise en maintenance éventuelle du véhicule sont explicités dans le couloir Système.",
                size=11.5, accent=BLUE, fill=LIGHT)
    set_notes(slide,
              "Les deux activités mettent en évidence les responsabilités de chaque acteur grâce aux partitions : le client, l'employé et le système. "
              "Dans la réservation, le système vérifie la disponibilité et calcule le montant avant la confirmation. Dans la restitution, la boucle repeat-until "
              "permet de corriger le kilométrage tant qu'il est inférieur au kilométrage initial, conformément à RG10. Le système calcule ensuite les frais et génère la facture.")
    return slide


def slide_q7(prs):
    slide = content_slide(prs, "Q7 – Machines à états : véhicule, réservation, contrat, facture", "Phase 2  •  Dynamique")
    figs = [
        ("Q07a_etats_vehicule.png", "Véhicule — DISPONIBLE, RÉSERVÉ, EN_LOCATION, EN_MAINTENANCE, HORS_SERVICE"),
        ("Q07b_etats_reservation.png", "Réservation — EN_ATTENTE, CONFIRMÉE, REFUSÉE, ANNULÉE, HONORÉE"),
        ("Q07c_etats_contrat.png", "Contrat — En préparation, Actif, Clôturé, Annulé"),
        ("Q07d_etats_facture.png", "Facture — ÉMISE, PARTIELLEMENT_RÉGLÉE, RÉGLÉE, ANNULÉE"),
    ]
    cw, ch = 6.04, 2.7
    pos = [(0.55, 1.28), (6.74, 1.28), (0.55, 4.13), (6.74, 4.13)]
    for (name, cap), (x, y) in zip(figs, pos):
        add_figure(slide, DIAG / name, x, y, cw, ch, cap, caption_h=0.3, caption_size=9.5)
    set_notes(slide,
              "Les quatre machines à états formalisent le cycle de vie des objets principaux. Chaque transition suit la syntaxe événement [garde] / action : "
              "par exemple, le contrat devient actif à la signature et au versement de la caution, uniquement si le permis est valide et la réservation confirmée. "
              "La facture illustre le paiement partiel avec l'état PARTIELLEMENT_RÉGLÉE. Les tables de transitions complètes et leur justification sont dans le rapport.")
    return slide


def slide_q8(prs):
    slide = content_slide(prs, "Q8 – Séquences de conception : patron BCE", "Phase 3  •  Conception")
    figs = [
        ("Q08a_seq_conception_reservation.png", "Q8a\nRéservation"),
        ("Q08b_seq_conception_indisponible.png", "Q8b\nVéhicule indisponible"),
        ("Q08c_seq_conception_contrat.png", "Q8c\nÉtablissement du contrat"),
        ("Q08d_seq_conception_retour.png", "Q8d\nRetour avec retard"),
        ("Q08e_seq_conception_paiement.png", "Q8e\nPaiement partiel"),
    ]
    w = (12.23 - 4 * 0.15) / 5
    for i, (name, cap) in enumerate(figs):
        x = 0.55 + i * (w + 0.15)
        add_figure(slide, DIAG / name, x, 1.28, w, 4.62, cap, caption_h=0.52, caption_size=10)
    add_callout(slide, 0.55, 6.08, 12.23, 0.8,
                "**Boundary** (IHM) → **Control** (Ctrl) → **Entity** (entités, repositories, services) : chaque DSS est réalisé avec les objets de conception ; "
                "ex. Q8d : Contrat, Véhicule, Retour, CalculateurFrais, Facture, FactureRepository ; Q8e fait intervenir la frontière PasserelleBancaire.",
                size=11.5, accent=BLUE, fill=LIGHT)
    set_notes(slide,
              "Les cinq séquences de conception transforment les DSS en interactions entre objets selon le patron BCE : des frontières IHM, des contrôleurs et des entités. "
              "Nous introduisons aussi des repositories et des services comme CalculateurFrais ou AdaptateurPasserelleBancaire. "
              "La traçabilité est directe : chaque DSS a sa séquence de conception, avec les mêmes scénarios et les mêmes règles de gestion.")
    return slide


def slide_q9(prs):
    slide = content_slide(prs, "Q9 – Classes de conception : 3 vues complémentaires", "Phase 3  •  Conception")
    add_figure(slide, DIAG / "Q09a_classes_conception_domaine.png", 0.45, 1.26, 4.5, 5.68,
               "Q9a – 1/3 Domaine enrichi (attributs, opérations, associations)", caption_h=0.3, caption_size=9.5)
    add_figure(slide, DIAG / "Q09c_classes_conception_interfaces.png", 5.15, 1.28, 7.63, 1.62,
               "Q9c – 2/3 Services, interfaces et repositories", caption_h=0.3, caption_size=9.5)
    add_figure(slide, DIAG / "Q09b_classes_conception_application.png", 5.15, 3.0, 7.63, 2.45,
               "Q9b – 3/3 Présentation, contrôleurs et dépendances", caption_h=0.3, caption_size=9.5)
    add_bullets(slide, 5.15, 5.56, 7.63, 1.36, [
        "**3 vues = 1 seul modèle** : domaine, services/interfaces, application.",
        "**Interfaces** : IRepository, ICalculateurFrais, IPasserellePaiement ; adaptateur bancaire.",
        "**Contrôleurs** : CtrlAuthentification, CtrlRéservation, CtrlContrat, CtrlRetour, CtrlPaiement, CtrlParc, CtrlTableauDeBord.",
    ], size=10.5, space_after=3, line_spacing=0.93)
    set_notes(slide,
              "Le diagramme de classes de conception est présenté en trois vues complémentaires pour rester lisible : le domaine enrichi avec les opérations et les types, "
              "les interfaces et repositories, puis la présentation et les contrôleurs avec leurs dépendances. Les trois vues forment un seul modèle. "
              "On y voit les opérations, les visibilités, les interfaces et les dépendances «use» demandées par la question.")
    return slide


def slide_q10(prs):
    slide = content_slide(prs, "Q10 – Architecture logicielle en trois couches", "Phase 3  •  Conception")
    add_figure(slide, DIAG / "Q10a_paquetages.png", 0.55, 1.26, 6.03, 2.8,
               "Q10a – Paquetages : Présentation → Application → Domaine ← Infrastructure", caption_h=0.3, caption_size=9.5)
    add_figure(slide, DIAG / "Q10b_composants.png", 6.75, 1.26, 6.03, 2.8,
               "Q10b – Composants : IHM, contrôleurs, domaine, DAO, paiement, SGBD", caption_h=0.3, caption_size=9.5)
    add_figure(slide, DIAG / "Q10c_deploiement.png", 0.55, 4.2, 2.65, 2.62,
               "Q10c – Déploiement", caption_h=0.3, caption_size=9.5)
    add_bullets(slide, 3.45, 4.22, 9.33, 2.6, [
        "**3 couches + infrastructure** : Présentation → Application → Domaine ← Infrastructure (inversion de dépendance).",
        "**Patrons** : BCE, Repository, Service, Adaptateur — la passerelle bancaire est remplaçable derrière IPasserellePaiement.",
        "**Déploiement** : postes clients et agence (navigateur) → serveur d'application → SGBD ; passerelle bancaire externe en HTTPS.",
        "**Extension IA** : plan transversal (services IA derrière ports I*IA, adaptateur avec repli, Feature Store, registre de modèles) sans modifier les couches (EXT07, EXT08).",
    ], size=12.5, space_after=8, line_spacing=0.97)
    set_notes(slide,
              "La Q10 propose trois vues complémentaires : les paquetages montrent l'architecture en trois couches avec inversion de dépendance, "
              "les composants détaillent les responsabilités et les interfaces, le déploiement situe les postes clients, le serveur d'application, le SGBD et la passerelle bancaire. "
              "Cette architecture rend le domaine testable et remplaçable ; c'est aussi ce qui permet d'ajouter l'extension IA en périphérie sans casser le socle.")
    return slide


def slide_synthese(prs):
    slide = content_slide(prs, "Synthèse transverse : données, traçabilité, cohérence", "Synthèse")
    add_header_card(slide, 0.55, 1.35, 5.95, 4.85, "DICTIONNAIRE DE DONNÉES", header_fill=NAVY, header_size=12)
    add_bullets(slide, 0.72, 2.05, 5.6, 4.0, [
        "**Principes** : identification, types, visibilité, multiplicités, contraintes OCL.",
        "**Classes, attributs et associations** du domaine (Q4) et de la conception (Q9).",
        "**7 énumérations** : ÉtatVéhicule, StatutRéservation, StatutContrat, StatutFacture, ModePaiement, NiveauCarburant, TypeMaintenance.",
        "**Traduction relationnelle indicative** : clés primaires et étrangères, tables de jointure, contraintes d'intégrité.",
        "**Exemple** : Paiement (idPaiement, date, montant, mode, référence) rattaché à une Facture.",
    ], size=12, space_after=7, line_spacing=0.96)
    add_header_card(slide, 6.75, 1.35, 6.03, 4.85, "MATRICE DE TRAÇABILITÉ", header_fill=GOLD, header_size=12)
    rows = [
        ("BF01 – BF17", "Chaque besoin fonctionnel est couvert par un ou plusieurs cas d'utilisation, diagrammes et classes.", NAVY),
        ("RG01 – RG15", "Chaque règle est traduite par une multiplicité, une contrainte OCL, une garde d'état et/ou un contrôle de conception.", BLUE),
        ("BNF01 – BNF09", "Chaque exigence non fonctionnelle est reliée à un mécanisme d'architecture (sécurité, atomicité, maintenabilité…).", GOLD),
    ]
    y = 2.08
    for ref, txt, col in rows:
        add_pill(slide, 6.93, y, 1.55, 0.38, ref, fill=col, color=WHITE, size=10.5)
        add_text(slide, 8.6, y - 0.04, 4.0, 1.15, txt, size=11.5, color=TEXT, line_spacing=0.96)
        y += 1.3
    add_callout(slide, 0.55, 6.34, 12.23, 0.52,
                "Cohérence globale : mêmes noms d'acteurs, de classes, d'états et d'opérations dans Q1, Q3, Q4, Q7, Q8, Q9 et Q10.",
                size=11.5, accent=GOLD, fill=GOLD_LIGHT)
    set_notes(slide,
              "La synthèse transverse montre que le dossier n'est pas une collection de diagrammes isolés. Le dictionnaire de données reprend les classes, attributs, associations et énumérations, "
              "avec une traduction relationnelle indicative. La matrice de traçabilité relie chaque besoin fonctionnel, chaque règle de gestion et chaque exigence non fonctionnelle aux modèles qui les réalisent. "
              "On retrouve les mêmes noms d'acteurs, de classes et d'opérations dans toutes les vues.")
    return slide


def slide_ext_a(prs):
    slide = content_slide(prs, "Partie 8 facultative – Cas d'usage et domaine étendus", "Extension  •  Partie 8")
    add_figure(slide, EXT_DIAG / "EXT01_cas_utilisation_IA.png", 0.55, 1.26, 6.03, 2.8,
               "EXT01 – Cas d'utilisation : Service IA, Data Scientist, UC-IA1 à UC-IA7", caption_h=0.3, caption_size=9.5)
    add_figure(slide, EXT_DIAG / "EXT02_classes_domaine_IA.png", 6.75, 1.26, 6.03, 2.8,
               "EXT02 – Domaine étendu : paquetage « intelligence » (6 classes, 4 énumérations)", caption_h=0.3, caption_size=9.5)
    add_figure(slide, EXT_DIAG / "EXT03_dss_tarification_resa.png", 0.55, 4.18, 2.15, 2.62,
               "EXT03 – DSS tarification et réservation", caption_h=0.3, caption_size=9)
    add_header_card(slide, 2.9, 4.2, 4.7, 2.58, "DOMAINE ET RÈGLES AJOUTÉES", header_fill=PURPLE, header_size=11.5)
    add_bullets(slide, 3.05, 4.86, 4.42, 1.85, [
        "**6 classes** : ModèleIA, PrévisionDemande, PropositionTarifaire, Recommandation, ScoreRisqueMaintenance, ExécutionEntraînement.",
        "**RG16** : tarif borné (±20 %) et validé ; **RG17** : décision humaine ; **RG18** : traçabilité modèle / version.",
    ], size=10.5, space_after=4, line_spacing=0.93, bullet_color=PURPLE)
    add_card(slide, 7.75, 4.2, 5.03, 2.58, fill=PURPLE_LIGHT, line=PURPLE_BORDER)
    add_text(slide, 7.92, 4.28, 4.72, 2.42,
             "**Un dossier séparé**\n• 8 diagrammes EXT01–EXT08 et un rapport dédié de 27 pages (HTML + PDF).\n"
             "• 4 capacités : prédiction de la demande, tarification dynamique, recommandation de véhicules, maintenance prédictive.\n"
             "• 7 exigences non fonctionnelles BNF10–BNF16 : explicabilité, équité, performance, résilience, gouvernance, protection des données, supervision.\n"
             "• Le socle Q1–Q10 reste inchangé.",
             size=10.8, color=TEXT, line_spacing=1.0, space_after=1.5)
    set_notes(slide,
              "La partie 8 est facultative : nous l'avons traitée dans un dossier séparé pour ne pas alourdir le rapport principal. "
              "Elle ajoute deux acteurs, le Service IA et le Data Scientist, et sept cas d'utilisation UC-IA1 à UC-IA7. "
              "Le domaine gagne un paquetage intelligence avec six classes, et trois règles encadrent l'IA : RG16 pour les bornes tarifaires, RG17 pour la décision humaine sur la maintenance, "
              "RG18 pour la traçabilité du modèle et de sa version.")
    return slide


def slide_ext_b(prs):
    slide = content_slide(prs, "Partie 8 – Dynamique, conception et architecture cible", "Extension  •  Partie 8")
    add_figure(slide, EXT_DIAG / "EXT04_activite_maintenance_predictive.png", 0.55, 1.25, 4.0, 2.72,
               "EXT04 – Activité : maintenance prédictive", caption_h=0.3, caption_size=9.5)
    add_figure(slide, EXT_DIAG / "EXT05_etats_modele_IA.png", 4.7, 1.25, 4.0, 2.72,
               "EXT05 – États : cycle de vie de ModèleIA", caption_h=0.3, caption_size=9.5)
    add_figure(slide, EXT_DIAG / "EXT06_seq_conception_tarification_resa.png", 8.85, 1.25, 3.93, 2.72,
               "EXT06 – Conception : tarification et réservation", caption_h=0.3, caption_size=9.5)
    add_figure(slide, EXT_DIAG / "EXT07_composants_IA.png", 0.55, 4.1, 4.55, 2.55,
               "EXT07 – Composants : ports I*IA, adaptateur, services IA, MLOps", caption_h=0.3, caption_size=9)
    add_figure(slide, EXT_DIAG / "EXT08_deploiement_IA.png", 5.25, 4.1, 3.0, 2.55,
               "EXT08 – Déploiement : plateforme IA, feature store, registre", caption_h=0.3, caption_size=9)
    add_card(slide, 8.4, 4.12, 4.38, 2.55, fill=PURPLE_LIGHT, line=PURPLE_BORDER)
    add_text(slide, 8.56, 4.22, 4.08, 2.38,
             "**Points clés de l'architecture**\n"
             "• **Dégradation contrôlée** : si l'IA est indisponible (timeout, disjoncteur), tarif de base et aucune recommandation.\n"
             "• **MLOps** : registre de versions, Feature Store alimenté par ETL/CDC, entraînement hors ligne.\n"
             "• **Confiance** : validation humaine (RG16, RG17), explicabilité (BNF10), équité (BNF11).",
             size=10.3, color=TEXT, line_spacing=0.98, space_after=2)
    set_notes(slide,
              "Cette diapositive montre la suite de l'extension : l'activité de maintenance prédictive avec la validation humaine du responsable, la machine à états du modèle IA "
              "pour le cycle MLOps, la séquence de conception avec l'adaptateur et le repli, puis les composants et le déploiement. "
              "Le point essentiel est que la plateforme IA est hors du chemin critique : le domaine ne dépend que d'interfaces, et une panne de l'IA ne bloque jamais une réservation ou un paiement.")
    return slide


def slide_conclusion(prs):
    slide = content_slide(prs, "Conclusion : bilan et perspectives", "Conclusion")
    add_header_card(slide, 0.55, 1.35, 6.0, 3.95, "CE QUE LE PROJET DÉMONTRE", header_fill=NAVY, header_size=12)
    add_bullets(slide, 0.72, 2.05, 5.65, 3.1, [
        "Une chaîne complète et cohérente : besoins → cas d'utilisation → DSS → domaine → dynamique → conception → architecture.",
        "Des choix justifiés : héritages, compositions, contraintes OCL, patron BCE, inversion de dépendance.",
        "Un socle stable et une extension IA modulaire, tracée et réversible.",
        "Des diagrammes reproductibles : 34 sources PlantUML, scripts de génération, rapports HTML et PDF.",
    ], size=12.5, space_after=8, line_spacing=0.97)
    add_header_card(slide, 6.78, 1.35, 6.0, 3.95, "LIMITES ET PERSPECTIVES", header_fill=GOLD, header_size=12)
    add_bullets(slide, 6.95, 2.05, 5.65, 3.1, [
        "Périmètre de modélisation : pas de logiciel exécutable, conformément à la consigne.",
        "Hypothèses de calcul simples (frais de retard = tarif journalier × jours de retard).",
        "Extensions naturelles : authentification renforcée, notifications, multi-agences, gestion de la concurrence.",
        "Extension IA : déploiement progressif (maintenance prédictive → prévision → recommandation → tarification).",
    ], size=12.5, space_after=8, line_spacing=0.97, bullet_color=GOLD)
    add_kpi(slide, 0.55, 5.55, 3.95, 1.12, "34", "diagrammes PlantUML (26 + 8)", value_size=24)
    add_kpi(slide, 4.69, 5.55, 3.95, 1.12, "82", "pages de dossier (55 + 27)", value_size=24)
    add_kpi(slide, 8.83, 5.55, 3.95, 1.12, "100 %", "reproductible par script", value_size=24, value_color=GOLD)
    set_notes(slide,
              "En conclusion, le projet livre une modélisation complète et cohérente, avec des choix justifiés à chaque étape. "
              "Le socle obligatoire est stable et l'extension facultative montre comment ajouter de l'intelligence sans remettre en cause la conception initiale. "
              "Les limites sont celles d'un dossier de modélisation : pas de logiciel exécutable, hypothèses de calcul simples. "
              "Les perspectives sont l'authentification renforcée, les notifications, le multi-agences et un déploiement progressif de l'IA.")
    return slide


def slide_merci(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, SW, SH, fill=NAVY)
    add_rect(slide, 0, 0, SW, 0.12, fill=GOLD)
    add_rect(slide, 0, SH - 0.12, SW, 0.12, fill=GOLD)
    ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.3), Inches(-1.2), Inches(7.0), Inches(7.0))
    ring.fill.background()
    ring.line.color.rgb = RGBColor(0x2E, 0x6D, 0x94)
    ring.line.width = Pt(1.25)
    _no_shadow(ring)
    add_text(slide, 0.8, 1.9, 11.7, 1.2, "Merci de votre attention", size=44, bold=True, color=WHITE)
    add_rect(slide, 0.8, 3.25, 1.2, 0.07, fill=GOLD)
    add_text(slide, 0.8, 3.5, 11.7, 0.6, "Questions & échanges", size=24, color=RGBColor(0xD6, 0xEA, 0xF8))
    add_text(slide, 0.8, 4.45, 11.4, 0.9,
             "Dossier complet : rapport/ (Q1–Q10, 55 pages)  •  extension/rapport/ (partie 8 facultative, 27 pages)\n"
             "Sources PlantUML, images PNG/SVG, scripts de régénération et README fournis.",
             size=13.5, color=RGBColor(0xBF, 0xDC, 0xEF), line_spacing=1.2)
    add_text(slide, 0.8, 5.75, 11.4, 0.4, "[Nom 1] – [Nom 2] – [Nom 3]   •   [Groupe / binôme / trinôme]   •   [Nom de l'enseignant]",
             size=12, bold=True, color=WHITE)
    add_text(slide, 0.8, 6.2, 11.4, 0.35, "Licence Génie Logiciel – ILSI  •  Modélisation UML 2  •  2026-2027",
             size=10.5, color=RGBColor(0x9F, 0xC5, 0xDE))
    add_pill(slide, 0.8, 6.72, 2.0, 0.4, "PlantUML 1.2026.10", fill=RGBColor(0x24, 0x63, 0x8C), color=RGBColor(0xEA, 0xF4, 0xFB), size=10)
    set_notes(slide,
              "Merci de votre attention. Nous sommes prêts à répondre aux questions, notamment sur les choix de modélisation, la traçabilité entre les diagrammes, "
              "ou l'architecture de l'extension facultative. Les rapports HTML et PDF ainsi que les sources PlantUML sont disponibles dans le dépôt du projet.")
    return slide


# ---------------------------------------------------------------------------
#  Assemblage
# ---------------------------------------------------------------------------
def build() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_cover(prs)
    slide_sommaire(prs)
    slide_contexte(prs)
    slide_besoins(prs)
    slide_demarche(prs)
    slide_q1_global(prs)
    slide_q1_detail(prs)
    slide_q2(prs)
    slide_q3(prs)
    slide_q4(prs)
    slide_q5(prs)
    slide_q6(prs)
    slide_q7(prs)
    slide_q8(prs)
    slide_q9(prs)
    slide_q10(prs)
    slide_synthese(prs)
    slide_ext_a(prs)
    slide_ext_b(prs)
    slide_conclusion(prs)
    slide_merci(prs)

    cp = prs.core_properties
    cp.title = "Mini-projet UML 2 – Gestion d'une agence de location de voitures"
    cp.subject = "Soutenance de mini-projet UML 2 (Q1–Q10 + extension facultative)"
    cp.author = "Étudiants ILSI – Modélisation UML 2"
    cp.language = "fr-FR"
    cp.keywords = "UML, PlantUML, location de voitures, Q1-Q10, extension IA"
    cp.comments = "Présentation générée par scripts/build_presentation.py"

    prs.save(str(OUT_FILE))
    return OUT_FILE


def export_pdf(pptx_file: Path) -> Path | None:
    """Export PDF optionnel via PowerPoint (COM) sous Windows."""
    pdf_file = pptx_file.with_suffix(".pdf")
    ps = (
        "$ErrorActionPreference='Stop';"
        "$ppt=New-Object -ComObject PowerPoint.Application;"
        f"$pres=$ppt.Presentations.Open('{pptx_file}', $true, $false, $false);"
        f"$pres.SaveAs('{pdf_file}', 32);"
        "$pres.Close(); $ppt.Quit();"
    )
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, timeout=180)
        if res.returncode != 0 or not pdf_file.exists():
            print("Export PDF ignore (PowerPoint indisponible ou erreur COM).")
            if res.stderr:
                print(res.stderr.strip()[:300])
            return None
    except Exception as exc:  # noqa: BLE001
        print(f"Export PDF impossible : {exc}")
        return None
    return pdf_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Construit la présentation PowerPoint du projet.")
    parser.add_argument("--pdf", action="store_true", help="Exporter aussi le PDF (PowerPoint requis sous Windows).")
    args = parser.parse_args()

    out = build()
    print(f"Presentation generee : {out.relative_to(ROOT)}")
    if args.pdf:
        pdf = export_pdf(out)
        if pdf:
            print(f"Presentation PDF     : {pdf.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
