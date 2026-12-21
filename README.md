# UML 2 Mini-Project — Car Rental Agency Management

**Course:** UML 2 Modelling — Licence Génie Logiciel (ILSI), 2026–2027  
**Subject:** *Gestion d'une agence de location de voitures* (the original assignment is in `ticket sales force.pdf`)  
**Technology:** [PlantUML](https://plantuml.com) 1.2026.10 (diagrams as code) — allowed by the assignment, alongside EA, StarUML and Visual Paradigm.

This repository contains the **complete deliverables Q1–Q10** of the assignment: 26 PlantUML diagrams (PNG + SVG) and a full French modelling report (Markdown, standalone HTML and PDF) with justifications, data dictionary, traceability matrix and conclusion.

The **optional Part 8** (*Extension facultative – smart platform / AI*) is delivered **separately** in the `extension/` folder, with its own report and 8 dedicated diagrams (EXT01–EXT08), so the mandatory core stays clean and easy to grade. Both parts come with scripts to regenerate everything.

A **21-slide PowerPoint presentation** (French, 16:9, with speaker notes) for the defence is generated in `presentation/` from the same diagrams.

> No software application is developed: the assignment only requires a modelling dossier and explicitly states that “le développement logiciel n'est pas obligatoire”. Diagrams and report are written in French; this README is in English.

---

## 1. Quick start (Windows)

Open a terminal at the project root (`uml-projet2`) — where this README is located.

```powershell
# 1. Regenerate all diagrams (PNG + SVG) into diagrams\
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1

# 2. Regenerate the standalone HTML + PDF report into rapport\
python -m pip install -r scripts\requirements.txt   # first time only (Markdown, python-pptx, Pillow)
python scripts\build_report.py --pdf

# 3. Regenerate the PowerPoint presentation into presentation\
python scripts\build_presentation.py --pdf
```

Double-click shortcuts:

- `scripts\generate-diagrams.bat` — same as step 1 (no PowerShell execution-policy issue).
- `scripts\build_report.bat` — builds the HTML report (and the PDF if Edge/Chrome is installed).
- `scripts\generate-extension.bat` — renders the 8 extension diagrams into `extension\diagrams\`.
- `scripts\build_extension.bat` — builds the extension report (HTML + PDF) into `extension\rapport\`.
- `scripts\build_presentation.bat` — builds `presentation\Presentation_UML_Location_Voitures.pptx` (+ PDF if PowerPoint is installed).

Then open:

- `rapport\Rapport_UML_Location_Voitures.html` — **recommended**, self-contained (images embedded, click a diagram to zoom).
- `rapport\Rapport_UML_Location_Voitures.pdf` — print-ready version.
- `extension\rapport\Extension_Plateforme_Intelligente.html` (or `.pdf`) — optional Part 8 dossier.
- `presentation\Presentation_UML_Location_Voitures.pptx` (or `.pdf`) — 21-slide defence presentation.
- `diagrams\*.png` (or `*.svg` for vector quality) and `extension\diagrams\*.png`.

### Optional Part 8 (extension) in short

```powershell
# regenerate the extension diagrams -> extension\diagrams\
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Extension

# rebuild the extension report -> extension\rapport\ (HTML + PDF)
python scripts\build_report.py --extension --pdf

# or rebuild BOTH reports at once
python scripts\build_report.py --all --pdf
```

### Linux / macOS

```bash
bash scripts/generate-diagrams.sh
bash scripts/generate-extension.sh          # optional Part 8 diagrams
python3 -m pip install -r scripts/requirements.txt
python3 scripts/build_report.py --pdf       # PDF is produced if Chrome/Chromium is installed
python3 scripts/build_report.py --extension --pdf   # optional Part 8 report
```

---

## 2. Prerequisites

| Need | Required for | Notes |
|---|---|---|
| **Java 17+** (tested with Java 21) | Rendering diagrams | Must be available in `PATH` (`java -version`). Adoptium Temurin is fine. PlantUML itself is bundled: `tools\plantuml.jar` — no download needed. |
| **Python 3.9+** | Rebuilding the report and presentation | Only needed to regenerate HTML/PDF/PPTX. `scripts\requirements.txt` installs `Markdown` (reports), `python-pptx` and `Pillow` (presentation). |
| **Microsoft Edge or Google Chrome** | Optional report PDF export | Used headless by `scripts\build_report.py --pdf`; if absent, the HTML report is still generated. |
| **Microsoft PowerPoint** (Windows) | Optional presentation PDF export | Used by `scripts\build_presentation.py --pdf`; if absent, the `.pptx` is still generated and can be exported manually. |
| **Browser** | Reading the report | Any modern browser. |

**No Graphviz installation is required.** Current PlantUML releases embed their own layout engine; the diagrams in this project were rendered without Graphviz.

---

## 3. Project structure

```
uml-projet2/
├── ticket sales force.pdf              # Original assignment (French, 7 pages)
├── README.md                           # This file
├── plantuml/                           # PlantUML sources (*.puml) + shared style
│   ├── style.iuml                      # Shared skinparam/style included by every diagram
│   ├── Q01a_cas_utilisation_global.puml
│   ├── Q01b_cas_utilisation_reservation.puml
│   ├── Q03a…Q03e_*.puml                # 5 system sequence diagrams (DSS)
│   ├── Q04_classes_domaine.puml
│   ├── Q05_diagramme_objets.puml
│   ├── Q06a…Q06b_*.puml                # 2 activity diagrams with swimlanes
│   ├── Q07a…Q07d_*.puml                # 4 state machine diagrams
│   ├── Q08a…Q08e_*.puml                # 5 design sequence diagrams (BCE)
│   ├── Q09a…Q09c_*.puml                # Design class diagram (3 complementary views)
│   └── Q10a…Q10c_*.puml                # Packages, components, deployment
├── diagrams/                           # Generated images (26 PNG + 26 SVG) — do not edit by hand
├── rapport/
│   ├── Rapport_UML_Location_Voitures.md    # Main report source (French, Q1–Q10)
│   ├── Rapport_UML_Location_Voitures.html  # Generated standalone report (images embedded)
│   └── Rapport_UML_Location_Voitures.pdf   # Generated PDF report (55 pages)
├── extension/                          # OPTIONAL PART 8 — separate dossier (AI platform)
│   ├── plantuml/                       # 8 PlantUML sources EXT01…EXT08 (*.puml)
│   ├── diagrams/                       # Generated images (8 PNG + 8 SVG)
│   └── rapport/
│       ├── Extension_Plateforme_Intelligente.md    # Extension report source (French)
│       ├── Extension_Plateforme_Intelligente.html  # Generated standalone report
│       └── Extension_Plateforme_Intelligente.pdf   # Generated PDF report (27 pages)
├── presentation/                       # Defence slides (generated)
│   ├── Presentation_UML_Location_Voitures.pptx   # 21 slides, French, speaker notes
│   └── Presentation_UML_Location_Voitures.pdf    # PDF export (if PowerPoint available)
├── scripts/
│   ├── generate-diagrams.ps1               # Render diagrams (socle; -Extension, -All, -Format)
│   ├── generate-diagrams.bat / .sh         # Windows / Linux-macOS shortcuts for the socle
│   ├── generate-extension.bat / .sh        # Render the extension diagrams (EXT01–EXT08)
│   ├── build_report.py                     # Markdown -> HTML (+ PDF); --extension, --all, --pdf
│   ├── build_report.bat                    # Windows shortcut: main report (HTML + PDF)
│   ├── build_extension.bat                 # Windows shortcut: extension report (HTML + PDF)
│   ├── build_presentation.py               # Builds the PowerPoint deck (+ optional PDF export)
│   ├── build_presentation.bat              # Windows shortcut: presentation (PPTX + PDF)
│   └── requirements.txt                    # Python dependencies (Markdown, python-pptx, Pillow)
└── tools/
    └── plantuml.jar                    # PlantUML 1.2026.10 CLI (bundled)
```

---

## 4. Deliverables map (assignment questions → files)

| Question | Deliverable | PlantUML source (`plantuml/`) | Image (`diagrams/`) | Report section |
|---|---|---|---|---|
| **Q1** | Global use-case diagram | `Q01a_cas_utilisation_global.puml` | `.png` / `.svg` | §3 – Q1 |
| **Q1** | Detailed “Réservation” subsystem | `Q01b_cas_utilisation_reservation.puml` | `.png` / `.svg` | §3 – Q1.3 |
| **Q2** | Textual descriptions of 4 use cases (Réserver, Établir un contrat, Restituer, Régler une facture) | — (in the report) | — | §3 – Q2 |
| **Q3** | DSS – successful reservation | `Q03a_dss_reservation_reussie.puml` | `.png` / `.svg` | §3 – Q3.1 |
| **Q3** | DSS – vehicle unavailable | `Q03b_dss_vehicule_indisponible.puml` | `.png` / `.svg` | §3 – Q3.2 |
| **Q3** | DSS – contract establishment | `Q03c_dss_etablissement_contrat.puml` | `.png` / `.svg` | §3 – Q3.3 |
| **Q3** | DSS – late return | `Q03d_dss_retour_retard.puml` | `.png` / `.svg` | §3 – Q3.4 |
| **Q3** | DSS – partial payment | `Q03e_dss_paiement_partiel.puml` | `.png` / `.svg` | §3 – Q3.5 |
| **Q4** | Domain class diagram (+ OCL constraints) | `Q04_classes_domaine.puml` | `.png` / `.svg` | §3 – Q4 |
| **Q5** | Object diagram (Ahmed El Amrani / Toyota Yaris / 1 500 DH) | `Q05_diagramme_objets.puml` | `.png` / `.svg` | §3 – Q5 |
| **Q6** | Activity diagram – reservation process | `Q06a_activite_reservation.puml` | `.png` / `.svg` | §4 – Q6.1 |
| **Q6** | Activity diagram – vehicle return process | `Q06b_activite_restitution.puml` | `.png` / `.svg` | §4 – Q6.2 |
| **Q7** | State machine – Vehicle | `Q07a_etats_vehicule.puml` | `.png` / `.svg` | §4 – Q7.1 |
| **Q7** | State machine – Reservation | `Q07b_etats_reservation.puml` | `.png` / `.svg` | §4 – Q7.2 |
| **Q7** | State machine – Contract | `Q07c_etats_contrat.puml` | `.png` / `.svg` | §4 – Q7.3 |
| **Q7** | State machine – Invoice | `Q07d_etats_facture.puml` | `.png` / `.svg` | §4 – Q7.4 |
| **Q8** | Design sequence – reservation (BCE) | `Q08a_seq_conception_reservation.puml` | `.png` / `.svg` | §5 – Q8.1 |
| **Q8** | Design sequence – unavailable vehicle | `Q08b_seq_conception_indisponible.puml` | `.png` / `.svg` | §5 – Q8.2 |
| **Q8** | Design sequence – contract | `Q08c_seq_conception_contrat.puml` | `.png` / `.svg` | §5 – Q8.3 |
| **Q8** | Design sequence – return | `Q08d_seq_conception_retour.puml` | `.png` / `.svg` | §5 – Q8.4 |
| **Q8** | Design sequence – payment | `Q08e_seq_conception_paiement.puml` | `.png` / `.svg` | §5 – Q8.5 |
| **Q9** | Design class diagram — 1/3 domain (attributes, operations, associations) | `Q09a_classes_conception_domaine.puml` | `.png` / `.svg` | §5 – Q9.1 |
| **Q9** | Design class diagram — 2/3 services, interfaces, repositories | `Q09c_classes_conception_interfaces.puml` | `.png` / `.svg` | §5 – Q9.2 |
| **Q9** | Design class diagram — 3/3 presentation, controllers, dependencies | `Q09b_classes_conception_application.puml` | `.png` / `.svg` | §5 – Q9.3 |
| **Q10** | Package diagram (3-layer architecture) | `Q10a_paquetages.puml` | `.png` / `.svg` | §5 – Q10.1 |
| **Q10** | Component diagram | `Q10b_composants.puml` | `.png` / `.svg` | §5 – Q10.2 |
| **Q10** | Deployment diagram | `Q10c_deploiement.puml` | `.png` / `.svg` | §5 – Q10.3 |

**Transverse deliverables** (all in the main report): context and objectives (§1), functional/non-functional requirements and business rules (§2), modelling justifications (in each question + §4.3), **data dictionary** (§6), **traceability matrix** (§7) and **conclusion** (§8). Main report §9 is a short pointer to the separate extension dossier.

> **Q9 is split into three complementary views** (`Q09a`, `Q09b`, `Q09c`) so the diagram stays readable; together they form a single design class model. The file `Q09b` is “3/3” and `Q09c` is “2/3” in the titles; the table above reflects the logical order.

### Optional Part 8 — separate dossier (`extension/`)

| Deliverable | PlantUML source (`extension/plantuml/`) | Image (`extension/diagrams/`) | Extension report section |
|---|---|---|---|
| Use cases of the AI platform (actors, UC-IA1…UC-IA7, include/extend) | `EXT01_cas_utilisation_IA.puml` | `.png` / `.svg` | §2 |
| Extended domain model (package `intelligence`, 6 classes, 4 enums) | `EXT02_classes_domaine_IA.puml` | `.png` / `.svg` | §3 |
| System sequence diagram – pricing offer, recommendation, reservation | `EXT03_dss_tarification_resa.puml` | `.png` / `.svg` | §4.1 |
| Activity diagram – predictive maintenance (3 swimlanes) | `EXT04_activite_maintenance_predictive.puml` | `.png` / `.svg` | §4.2 |
| State machine – `ModèleIA` (MLOps lifecycle) | `EXT05_etats_modele_IA.puml` | `.png` / `.svg` | §4.3 |
| Design sequence diagram – dynamic pricing & reservation (ECB + adapter) | `EXT06_seq_conception_tarification_resa.puml` | `.png` / `.svg` | §5.1 |
| Component diagram – intelligent platform (ports, AI services, MLOps) | `EXT07_composants_IA.puml` | `.png` / `.svg` | §5.2 |
| Deployment diagram – AI platform, feature store, training server, registry | `EXT08_deploiement_IA.puml` | `.png` / `.svg` | §5.3 |

The extension report (`extension/rapport/Extension_Plateforme_Intelligente.md` / `.html` / `.pdf`) also contains: objectives and guiding principle, business rules RG16–RG18, OCL constraints, mapping of changes to Q1–Q10, target architecture, non-functional requirements BNF10–BNF16, roadmap and conclusion.

---

## 5. How to regenerate the diagrams

The diagrams are plain text. Edit any file in `plantuml/`, then run one of:

```powershell
# PowerShell — socle Q1–Q10 (26 diagrams, PNG + SVG) -> diagrams\
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1

# PNG only / SVG only
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Format png
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Format svg

# Optional Part 8 — extension EXT01–EXT08 (8 diagrams) -> extension\diagrams\
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Extension

# Both sets at once
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -All

# Batch shortcuts
scripts\generate-diagrams.bat
scripts\generate-extension.bat
```

```bash
# Linux / macOS
bash scripts/generate-diagrams.sh
bash scripts/generate-extension.sh
```

What the script does:

1. Calls `java -jar tools/plantuml.jar -charset UTF-8 -tpng -o "<absolute>/diagrams" plantuml/*.puml` (then the same with `-tsvg`; for the extension: sources in `extension/plantuml/`, output in `extension/diagrams/`).
2. Removes the `.cmapx` sidecar files that PlantUML emits for sequence diagrams.
3. Prints the number of PNG/SVG files generated for each set.

Manual equivalent (from the project root):

```powershell
java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "$PWD\diagrams" plantuml\*.puml
java -jar tools\plantuml.jar -charset UTF-8 -tsvg -o "$PWD\diagrams" plantuml\*.puml
Remove-Item diagrams\*.cmapx -ErrorAction SilentlyContinue
```

> **Use an absolute output path** for `-o`. A relative `-o diagrams` makes PlantUML create `plantuml/diagrams/`.

### Rendering a single diagram

```powershell
# Socle diagram
java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "$PWD\diagrams" plantuml\Q04_classes_domaine.puml

# Extension diagram
java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "$PWD\extension\diagrams" extension\plantuml\EXT06_seq_conception_tarification_resa.puml
```

### Adding a new diagram

1. Socle: create `plantuml/Q11_my_diagram.puml` starting with `@startuml Q11_my_diagram` and `!include style.iuml`.
   Extension: create `extension/plantuml/EXT09_my_diagram.puml` starting with `@startuml EXT09_my_diagram` and `!include ../../plantuml/style.iuml`.
2. Run the generation script; `diagrams/Q11_my_diagram.png` / `.svg` (or `extension/diagrams/EXT09_my_diagram.*`) appear.
3. Reference it in the matching report with `![Caption](../diagrams/Q11_my_diagram.png)` and rebuild that report.

The shared visual style (fonts, colours, actor style, notes) lives in `plantuml/style.iuml`; change it there to restyle every diagram consistently (the extension diagrams include the same file).

---

## 6. How to rebuild the report

The report source is `rapport/Rapport_UML_Location_Voitures.md`. The builder converts it with the Python `Markdown` package and:

- embeds every referenced `../diagrams/*.png` as a base64 data URI, so the HTML file is fully **standalone** (it can be sent by e-mail without the diagrams folder);
- wraps each diagram in a figure with a caption, a **click-to-zoom** behaviour and links to the full PNG/SVG;
- adds print CSS and an auto-generated table of contents;
- optionally exports a PDF with headless Edge/Chrome.

```powershell
python -m pip install -r scripts\requirements.txt   # once
python scripts\build_report.py                      # main report, HTML only
python scripts\build_report.py --pdf                # main report, HTML + PDF
python scripts\build_report.py --extension          # Part 8 dossier, HTML only
python scripts\build_report.py --extension --pdf    # Part 8 dossier, HTML + PDF
python scripts\build_report.py --all --pdf          # both reports, HTML + PDF
```

or double-click `scripts\build_report.bat` (main report) / `scripts\build_extension.bat` (extension dossier).

Outputs:

| Command | Outputs |
|---|---|
| default / `--pdf` | `rapport\Rapport_UML_Location_Voitures.html`, `rapport\Rapport_UML_Location_Voitures.pdf` |
| `--extension` / `--extension --pdf` | `extension\rapport\Extension_Plateforme_Intelligente.html`, `extension\rapport\Extension_Plateforme_Intelligente.pdf` |
| `--all --pdf` | all four files above |

The extension Markdown lives in `extension/rapport/` and references its own `../diagrams/EXT0*.png`, so the same builder works without any path change.

### Personalising the cover pages

The cover block is at the top of **each** Markdown file (`rapport\Rapport_UML_Location_Voitures.md` and `extension\rapport\Extension_Plateforme_Intelligente.md`). Replace the placeholders in both:

```html
<div><strong>Étudiants :</strong> [Nom 1] – [Nom 2] – [Nom 3]</div>
<div><strong>Groupe :</strong> [Groupe / binôme / trinôme]</div>
<div><strong>Enseignant :</strong> [Nom de l'enseignant]</div>
<div><strong>Date de remise :</strong> [JJ/MM/AAAA]</div>
```

Then rebuild both reports (`python scripts\build_report.py --all --pdf`).

---

## 7. Viewing and printing tips

- **HTML:** open `rapport\Rapport_UML_Location_Voitures.html` (core) or `extension\rapport\Extension_Plateforme_Intelligente.html` (Part 8), click any diagram to zoom in/out, use the “Ouvrir l'image en plein écran” / “Version SVG” links under each figure. For large diagrams (Q8, Q9), prefer the SVG or full-screen PNG.
- **PDF:** generated from the same HTML with print CSS (A4, page breaks avoiding cut tables/figures). Re-run `python scripts\build_report.py --pdf` (or `--extension --pdf` / `--all --pdf`) after changing the Markdown.
- **Word / LibreOffice:** you can import the PNGs from `diagrams\` or export the HTML to `.docx` if your school requires a specific format.
- **Offline:** everything works offline; no PlantUML server or internet connection is needed.

---

## 8. Modelling conventions and design highlights

- **Language:** all diagrams, notes and the report are in French; identifiers use French business names (`Réservation`, `Contrat`, `Retour`, `Facture`, `Paiement`, …).
- **Actors:** abstract `Utilisateur` ← `Client`, `Employé` ← `Responsable`; secondary actor `Passerelle de paiement`.
- **Domain model (Q4):** technology-independent; `Catégorie` is a data entity (no inheritance on vehicle types); no aggregation is used, only associations and four justified compositions (`Réservation ◆— LigneOption`, `Contrat ◆— Retour`, `Facture ◆— Paiement`, `Véhicule ◆— Maintenance`). Fifteen business rules `RG01–RG15` are formalised with OCL, multiplicities and state guards.
- **Object scenario (Q5):** client Ahmed El Amrani, Toyota Yaris `12345-A-6`, category `CAT-ECO` at 300 DH/day, 5 days (10→15 Jan 2027) = 1 500 DH, paid 1 000 DH by card + 500 DH in cash; includes the return and the settled invoice.
- **Dynamics (Q6–Q7):** two swimlane activities (reservation, return) and four state machines (Vehicle, Reservation, Contract, Invoice) with `event [guard] / action` transitions.
- **Design (Q8–Q10):** BCE pattern (`IHM*` boundary, `Ctrl*` control, entities), repositories, `CalculateurFrais`, `AdaptateurPasserelleBancaire`; 3-layer architecture `Présentation → Application → Domaine ← Infrastructure` with dependency inversion; Web SPA + application server + RDBMS + external payment gateway.
- **Assumptions H1–H10** (contract always follows a confirmed reservation; `[start, end[` date intervals; 5 days = 5 × 300 DH; deposit distinct from invoice payments; etc.) are listed and justified in report §1.3.
- **Optional Part 8 — separate dossier `extension/`:** AI platform (demand forecasting, dynamic pricing, vehicle recommendation, predictive maintenance) with new actors (`Service IA`, `Data Scientist`), use cases UC-IA1…UC-IA7, rules RG16–RG18, a package `intelligence` (6 classes, 4 enums), OCL constraints, new components/interfaces (`I*IA`), `AdaptateurServiceIA`, a feature store / MLOps registry and dedicated deployment nodes; pricing is bounded, human-validated, explainable and falls back to the base price when the AI service is unavailable. The core diagrams Q1–Q10 are unchanged; EXT01–EXT08 illustrate the extension, and the extension report §6 maps each adaptation to the original question.

---

## 9. Regeneration checklist

Before submitting or after editing a diagram, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -All
python scripts\build_report.py --all --pdf
```

Expected result:

- `diagrams\` contains **26 `.png` + 26 `.svg`** files and **no `.cmapx`** files;
- `extension\diagrams\` contains **8 `.png` + 8 `.svg`** files and **no `.cmapx`** files;
- every image referenced in each report exists in its `diagrams\` folder;
- `rapport\` contains the updated `.html` (≈ 3.4 MB with embedded images, 26 figures) and `.pdf` (≈ 4.5 MB, 55 pages);
- `extension\rapport\` contains the updated `.html` (≈ 1.2 MB, 8 figures) and `.pdf` (≈ 1.5 MB, 27 pages).

---

## 10. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Java est introuvable dans le PATH` | Install Java 17+ (e.g. Adoptium Temurin) and reopen the terminal; check `java -version`. |
| `PlantUML introuvable : …\tools\plantuml.jar` | Run the script from the project root / keep the `tools\plantuml.jar` file in place. |
| PowerShell blocks the script (`ExecutionPolicy`) | Use `powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1`, or double-click `scripts\generate-diagrams.bat`. |
| Error `Some diagram description contains errors` without a line number | Run PlantUML on the faulty file individually (`java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "$PWD\diagrams" plantuml\Qxx_….puml`); the file name and line are printed. |
| PNGs generated in `plantuml\diagrams\` instead of `diagrams\` | You used a relative `-o`; use an absolute path or the provided scripts. |
| Accents look wrong | Always keep `-charset UTF-8` and save `.puml` files as UTF-8. |
| `Le module Python 'markdown' est requis` | Run `python -m pip install -r scripts/requirements.txt` (or `python3 -m pip` on Linux/macOS). |
| PDF not generated | `build_report.py --pdf` needs Edge or Chrome; install one. Otherwise open the HTML and print to PDF manually. |
| A guard condition in a sequence diagram is cut off at the left | PlantUML clips group labels starting under the pentagon. The sources avoid this by prefixing guards with two em-spaces (`U+2003`) and no opening bracket; keep this convention when adding new `alt`/`opt`/`loop`/`else` guards. |
| Report HTML looks unstyled or images are missing after manual conversion | Rebuild with `scripts\build_report.py` rather than a plain Markdown preview, so images are embedded and CSS is applied. |
| Extension diagrams or extension report missing / outdated | Run `scripts\generate-extension.bat` (or `generate-diagrams.ps1 -Extension`) then `scripts\build_extension.bat` (or `build_report.py --extension --pdf`); or run both sets with `-All` and `--all --pdf`. |
| `No module named 'pptx'` / `'PIL'` | Run `python -m pip install -r scripts\requirements.txt` (installs `python-pptx` and `Pillow`). |
| Presentation PDF not generated | `build_presentation.py --pdf` exports the PDF through Microsoft PowerPoint (COM, Windows). The `.pptx` is still created; open it in PowerPoint and use *File → Export → PDF* if needed. |

---

## 11. Notes for evaluation / academic integrity

- The original assignment allows PlantUML, Enterprise Architect, StarUML or Visual Paradigm; PlantUML was chosen to make every diagram **diffable, versionable and reproducible**.
- The project does not claim to be a running software system; it is a complete modelling dossier. If a prototype is later required, the design class diagram (Q9) and the 3-layer architecture (Q10) are directly implementable (e.g. Java/Spring Boot + REST + PostgreSQL, or .NET, Node.js, PHP).
- Replace the cover placeholders (student names, group, teacher, submission date) in **both** reports (`rapport\Rapport_UML_Location_Voitures.md` and `extension\rapport\Extension_Plateforme_Intelligente.md`) before handing in.
- Part 8 is optional: submit the `extension/` folder as a separate dossier, in addition to the main report, without mixing the two.

---

## 12. PowerPoint presentation (defence)

`presentation\Presentation_UML_Location_Voitures.pptx` is a **21-slide, 16:9 presentation in French**, generated by `scripts\build_presentation.py` with `python-pptx`. Every slide has **speaker notes** in French (open the *Notes* pane in PowerPoint or use Presenter View).

```powershell
python scripts\build_presentation.py          # PPTX only
python scripts\build_presentation.py --pdf    # PPTX + PDF (via PowerPoint COM, Windows)
```

or double-click `scripts\build_presentation.bat`.

| # | Slide | Visuals |
|---|---|---|
| 1 | Cover — title, badges, placeholders, thumbnail collage | 4 diagrams |
| 2 | Sommaire (6 parts) | — |
| 3 | Contexte et objectifs | 4 KPI cards |
| 4 | Besoins fonctionnels, non fonctionnels et règles de gestion | 3 cards |
| 5 | Démarche et livrables | table + card |
| 6 | Q1 – Cas d'utilisation : vue globale | `Q01a` |
| 7 | Q1 – Sous-système « Réservation » | `Q01b` |
| 8 | Q2 – Descriptions textuelles (4 cas) | table |
| 9 | Q3 – Diagrammes de séquence système | `Q03a`–`Q03e` |
| 10 | Q4 – Modèle du domaine | `Q04` |
| 11 | Q5 – Diagramme d'objets (Ahmed El Amrani) | `Q05` |
| 12 | Q6 – Activités réservation et restitution | `Q06a`, `Q06b` |
| 13 | Q7 – Machines à états (véhicule, réservation, contrat, facture) | `Q07a`–`Q07d` |
| 14 | Q8 – Séquences de conception (BCE) | `Q08a`–`Q08e` |
| 15 | Q9 – Classes de conception en 3 vues | `Q09a`, `Q09b`, `Q09c` |
| 16 | Q10 – Architecture en trois couches | `Q10a`, `Q10b`, `Q10c` |
| 17 | Synthèse transverse : dictionnaire de données et traçabilité | 2 cards |
| 18 | Partie 8 facultative – Cas d'usage et domaine étendus | `EXT01`, `EXT02`, `EXT03` |
| 19 | Partie 8 – Dynamique, conception et architecture cible | `EXT04`–`EXT08` |
| 20 | Conclusion : bilan et perspectives | 3 KPI cards |
| 21 | Merci – Questions & échanges | — |

All 26 core diagrams and all 8 extension diagrams appear in the deck. The deck is regenerated from the PNG files in `diagrams/` and `extension/diagrams/`: re-run the diagram scripts first if you modify a `.puml`. **Before presenting**, replace the placeholders `[Nom 1]`, `[Groupe / binôme / trinôme]`, `[Nom de l'enseignant]`, `[JJ/MM/AAAA]` in `scripts\build_presentation.py` (cover and closing slides) and rebuild, or edit the slides directly in PowerPoint.

---

## 13. What changed in this revision

- The former §9 “Extension facultative – Vers une plateforme intelligente” of the main report has been **moved out** into `extension/rapport/Extension_Plateforme_Intelligente.md` (standalone HTML + PDF); main report §9 is now a one-page pointer to that dossier.
- **8 new PlantUML diagrams** (EXT01–EXT08) were created in `extension/plantuml/` and rendered to `extension/diagrams/` (PNG + SVG), with commentary integrated in the extension report.
- New scripts: `scripts/generate-extension.bat` / `.sh` and `scripts/build_extension.bat`; `generate-diagrams.ps1` accepts `-Extension` / `-All`; `build_report.py` accepts `--extension` / `--all`.
- Main report rebuilt: 26 figures, 55 pages. Extension report built: 8 figures, 27 pages.
- **PowerPoint presentation added**: `presentation/Presentation_UML_Location_Voitures.pptx` (21 slides, speaker notes) + PDF export, built by `scripts/build_presentation.py` / `scripts/build_presentation.bat`; `requirements.txt` now includes `python-pptx` and `Pillow`.
