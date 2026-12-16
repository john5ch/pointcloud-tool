**Deutsch** | [English](README.md)

# Punktwolken-Prüfer

Offline-Werkzeug zum Prüfen terrestrischer Laserscan-Punktwolken (**E57**, **Leica LGSX**) von **10–80 GB** direkt im Browser (Microsoft Edge / Chromium) – als **eine einzige HTML-Datei** ohne Installation, Build-Schritt oder externe Bibliotheken.

**Stand:** Version **0.9 beta** (Dezember 2026) · **Lizenz:** [GNU GPL v3.0](LICENSE) (`GPL-3.0-or-later`)  
**Bedienungsanleitung:** Direkt im Werkzeug über den Knopf **„Anleitung“** oben rechts oder <kbd>F1</kbd> (`<div id="help">` in `pointcloud-tool.html`).

---

## Inhaltsverzeichnis

- [Schnellstart für Nutzer](#schnellstart-für-nutzer)
- [Funktionsumfang](#funktionsumfang)
- [1. Grundregeln für die Entwicklung](#1-grundregeln-für-die-entwicklung)
- [2. Dateien im Repository](#2-dateien-im-repository)
- [3. Starten und Testen](#3-starten-und-testen)
- [4. Aufbau von `pointcloud-tool.html`](#4-aufbau-von-pointcloud-toolhtml)
- [5. Verfahren und festgelegte Regeln](#5-verfahren-und-festgelegte-regeln-fachlich-prüfen)
- [6. Bekannte Grenzen und offene Punkte](#6-bekannte-grenzen-und-offene-punkte)
- [7. Hinweise für die Weiterentwicklung](#7-hinweise-für-die-weiterentwicklung)
- [Lizenz und Hinweise](#lizenz-und-hinweise)

---

## Schnellstart für Nutzer

1. [`pointcloud-tool.html`](pointcloud-tool.html) herunterladen und per Doppelklick in **Microsoft Edge** (oder einem Chromium-basierten Browser) öffnen.
2. Unter **Laden → Gespeicherte Projekte** einen Speicherort wählen:
   - **„Ordner wählen …“** auf einer schnellen SSD für echte Projekte (10–80 GB; der Arbeits-Cache benötigt ca. 30–72 GB).
   - **„Browser-intern“** (OPFS) nur für kleine Testdaten.
3. Unter **Laden → E57 laden** oder **LGSX laden** die Scan-Dateien öffnen oder einfach ins Fenster ziehen. Nach dem einmaligen Import in den LOD-Cache öffnet sich das Projekt künftig sofort.

> Alle Daten bleiben lokal auf dem Rechner. Eingabedateien (`.e57`, `.lgsx`) werden ausschließlich lesend verarbeitet und niemals verändert.

---

## Funktionsumfang

- **Laden:** E57-Import (inkl. mehrerer Einzelscans, eigene Bitpack-/CRC-32C- und RFC-8878-zstd-Implementierung) sowie direkter Leica-LGSX-Import (Punkte, SQLite-Projektdatenbank, Standpunkte, Verknüpfungen, Festpunkte, Würfel-Panoramen, Cyclone-Bericht).
- **Ansehen:** WebGL2-LOD-Renderer (RGB, Intensität, Höhe, Scan/Standort, Punktabstand-Heatmap, Modellabweichung), Höhenschnitt, Scan-Verwaltung, Radius-Zuschnitt um den Standort, 3D-/2D-Messen (Punkt, Strecke, Polylinie, Fläche).
- **Prüfen:**
  - **Punktdichte:** Geschätzter Punktabstand je Punkt, Histogramm und Auswahlbereich (Polygon/Rechteck).
  - **Registrierung:** Scan-gegen-Scan-Ebenenvergleich je Voxel (2σ, Versatz/Drehung je Scanpaar) sowie Schichtdicke (Doppelschicht-Erkennung).
  - **Modellvergleich (OBJ / IFC):** Exakter Punkt-Dreieck-Abstand, Bauteilstatistiken und Flächenabdeckung.
  - **Kontrollpunkte (CSV/TXT):** Automatische Höhenprüfung auf Flächen sowie manuelles Picken von Soll-/Ist-Punkten.
  - **Prüfvermerke:** Verortete Hinweise/Mängel mit gespeichertem Bildausschnitt.
- **Bearbeiten:** Zaun-Auswahl (Rechteck/Polygon, Ansicht oder senkrechte Draufsicht), Löschen, Ausdünnen, Verschieben, Farb-/Helligkeitsangleichung mit Rückgängig-Stapel im Cache.
- **Ausgeben:** Reduzierter E57-Export, Surface-Nets-Mesh (OBJ / IFC4), Ergebnisexport (CSV / E57 / OBJ / IFC4) und mehrkapiteliger **PDF-Prüfbericht** (eigener PDF-Schreiber ohne Fremdbibliotheken).

---

## 1. Grundregeln für die Entwicklung

| Regel | Begründung |
|---|---|
| **Eine einzige Datei** `pointcloud-tool.html` (HTML + CSS + JS + Worker-Code) | Weitergabe per Dateikopie, kein Build, kein Installieren. |
| **Vollständig offline, keine externen Bibliotheken, nichts aus dem Netz laden** | Daten bleiben auf dem Rechner; Einsatz in abgeschotteten Umgebungen. Alles Nötige ist selbst geschrieben: E57-Leser/-Schreiber, zstd, SQLite-Leser, IFC-Leser, PDF-Schreiber. |
| **Ziel-Browser Edge (Chromium)** | Nutzt File System Access API, OPFS, WebGL2, Worker, `CompressionStream`. |
| **Oberfläche und Kommentare auf Deutsch** | Zielgruppe Vermessung/BIM. |
| **Neutrales Werkzeug** | Auftraggeber-Richtlinien dienen nur als Hintergrund. Sie sollen **nicht** als Vorgaben, Formblätter oder Grenzwerte im Werkzeug erscheinen. Grenzwerte stellt der Nutzer selbst ein. |
| **Eingabedateien werden nie verändert** | Das Werkzeug liest E57/LGSX nur. Es schreibt ausschließlich in seinen eigenen Cache und in Exportdateien. |

---

## 2. Dateien im Repository

```text
pointcloud-tool.html        das Werkzeug (~8.200 Zeilen)
README.md                      englische Dokumentation
README.de.md                   diese deutsche Dokumentation
LICENSE                        GNU General Public License v3.0
.gitignore                     schließt große Binär-/Projektdaten aus
tools/make_test_e57.py         synthetische E57 (Raum, 3 Standorte, Scan 3 mit 2 cm Posenfehler)
tools/make_demo_stationen.py   8 Standorte mit eingebauten Fehlern (Geist, Versatz, Neigung)
tools/e57_sample.py            Ausschnitt aus großer E57 erzeugen
testdata/ifc_test.ifc          kleine IFC-Testdatei für den Modellvergleich
```

Große Test- und Projektdaten (`*.e57`, `*.lgsx`, `*.obj`, große `*.ifc`) sind bewusst per `.gitignore` ausgeschlossen. Synthetische Test-E57-Dateien lassen sich lokal mit `tools/make_test_e57.py` (reines Python) oder `tools/make_demo_stationen.py` (`pye57` + `numpy`) erzeugen:

```powershell
python tools\make_test_e57.py testdata\test_raum.e57
```

---

## 3. Starten und Testen

**Für Nutzer:** `pointcloud-tool.html` einfach in Edge öffnen (Doppelklick genügt).

**Für die Entwicklung:** Über den lokalen Testserver starten, damit Testdaten per URL geladen werden können:

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Danach `http://localhost:8765/pointcloud-tool.html` öffnen.

URL-Parameter (nur zum Testen):

| Parameter | Wirkung |
|---|---|
| `?url=testdata/test_raum.e57` | importiert die Datei(en) direkt (kommagetrennt mehrere) |
| `?cap=1000000` | kleinere Cache-Teildateien (Standard 50 Mio. Punkte je `.bin`) |
| `?maxchunk=20000` | kleine Leseblöcke, um Blockgrenzen beim E57-Lesen zu testen |

**Speicherorte des Caches:**
- **„Browser-intern“ (OPFS)** – bequem, aber auf wenige GB begrenzt. Für Testdaten ausreichend.
- **„Ordner wählen …“** – ein frei gewählter Ordner auf der SSD. Für echte Projekte nötig (ein voller Import braucht etwa 30–72 GB).

**Bewährtes Testvorgehen:**
1. Testdaten per `?url=` importieren.
2. Funktionen über die Entwicklerkonsole oder die Oberfläche auslösen.
3. Ergebnisse gegen bekannte Sollwerte prüfen (die Demo-Skripte enthalten absichtlich eingebaute Fehler).
4. Testprojekte danach wieder entfernen: Gespeicherte Projekte → Verwalten → Cache entfernen.

**Externe Gegenprüfung (optional, nur zur Entwicklung):**
- Exportierte E57 mit `pye57`/`libE57` validieren.
- IFC-Mesh mit `ifcopenshell` prüfen.
- PDF mit `pypdf` und dem Edge-PDF-Betrachter prüfen.

---

## 4. Aufbau von `pointcloud-tool.html`

Die Abschnitte sind im Code mit `// ====` (Hauptabschnitt) bzw. `// ----` (Unterabschnitt) markiert. Am schnellsten findet man sie per Suche nach diesen Überschriften.

| Bereich | Inhalt |
|---|---|
| `<style>` | Gesamtes CSS (dunkles Thema, Seitenleiste, Überlagerungen `#areaSvg`, `#measSvg`, `#lgsxSvg`, `#qaSvg`) |
| `<aside>` | Seitenleiste in 5 farbigen Gruppen (`.grp.g-load/g-view/g-check/g-edit/g-out`, Farbe per `--gc`): **Laden** (Gespeicherte Projekte, E57, LGSX) · **Ansehen** (Darstellung, Scans/Standorte, Messen) · **Prüfen** (Punktdichte, Registrierung, Modellvergleich, Kontrollpunkte, Prüfvermerke) · **Bearbeiten** (Punktwolke bearbeiten) · **Ausgeben** (Reduzieren & E57-Export, Mesh, Ergebnisse exportieren, Prüfbericht) |
| `<main id="view">` | WebGL-Canvas `#cv`, Standort-Beschriftungen, SVG-Überlagerungen (inkl. `#editSvg`), Themenleiste `#topBar`, Schnellleiste `#quickBar`, Bearbeiten-Menü `#edMenu`, Anleitung `#help`, Panorama-Betrachter, Fortschrittsfenster |
| `<script id="workerSrc" type="text/plain">` | **Worker-Code**, wird als Blob-Worker gestartet (`spawn()`). Rollen: E57-Decoder (Bitpack, CRC-Seiten), zstd-Dekoder (RFC 8878), LGSX-Kacheln, Import Pass 1 (Verteiler) und Pass 2 (Teilbaum + Punktabstand), Proxy-Knoten, Registrierungsprüfung, Mesh (Surface Nets), Reduktion + E57-Writer. **Hinweis:** Konstanten wie `SP_HIST`, `REC`, `inPoly` existieren im Worker *und* teils separat im Hauptskript. |
| Hauptskript | Speicher (OPFS/Ordner), E57-Kopf/XML, Import-Steuerung, Mathematik, Renderer/LOD, Datensatz öffnen/schließen, Registrierung, Auswahlbereich, Messen, Mesh, Punktdichte im Bereich, LGSX (SQLite, Panoramen), Modellvergleich (OBJ/IFC, Punkt-Dreieck-Abstand), Standort-Menü, Ansichtsleiste, Prüfbericht (PDF-Schreiber, Kontrollpunkte, Prüfvermerke, Übersichtskarte, Lieferumfang, Kapitel), Picking, Kamera, UI-Verdrahtung |

### 4.1 Datenfluss Import

1. **E57 lesen:** E57-Kopf und XML lesen (`readE57Info`); daraus kommen Scans, Posen, Felder und Kopfdaten (`head` → `meta.e57head`).
2. **Pass 1 (Worker):** Die Punkte werden dekodiert, ins globale System transformiert, quantisiert und auf Teilbäume verteilt.
3. **Pass 2 (Worker):** Je Teilbaum entsteht ein Octree mit Knoten ≤ `LEAF_MAX` (32 768) Punkten. Der **Punktabstand** je Punkt wird hier nur berechnet, wenn beim Import „Punktabstand gleich mitberechnen“ angehakt ist (`IMPORT_SPACING`).
4. **Pass 3:** Die oberen Ebenen werden erzeugt (Proxy-Knoten, `nodes.x = 1`).
5. **`meta.json`** wird geschrieben; danach öffnet sich das Projekt sofort aus dem Cache.

**Punktabstand nachträglich:** Prüfen → Punktdichte → „Punktabstand berechnen“ (`runSpacing`). Die Worker-Rolle `sp-job` rechnet je Bereich (`planRegions`) und schickt die `u16`-Werte zurück. Das Hauptskript schreibt sie in **Zusatzdateien** `spacing_<n>.bin` (Index `meta.spIdx[pfad] = [datei, offset]`). Die Punktdateien selbst bleiben unverändert. `readNodeBytes` setzt die Werte beim Lesen in Byte 18 ein. Übersichtsknoten (Proxy) erhalten den Mittelwert eines 0,5-m-Rasters. Große Würfel werden vor der Schätzung in Teilwürfel ≤ 25 m geteilt (`spacingSplit`), damit das 2-cm-Raster nie vergröbert wird.

**Punkt-Datensatz im Cache (`REC = 20` Bytes):**

```text
int32 x, y, z   quantisiert relativ zu meta.rootMin, Einheit meta.scale (m)
u8  r, g, b, i
u16 scan        Index in meta.scans; 65535 = gelöscht (Punktwolke bearbeiten)
u16 spacing     geschätzter Punktabstand in 0,1 mm (Grundlage der Punktdichte)
```

Jeder Punkt steht in **genau einem** Knoten. Ein Durchlauf über alle „echten“ Knoten (`realNodes(m)`, also ohne Proxy-Knoten) ergibt die volle Wolke. Knotenpfad → Würfel: `pathIdx(path)`, Kantenlänge `m.U / 2**path.length`.

`CACHE_FORMAT` (derzeit `'0.3'`) nur ändern, wenn sich das Cache-Format wirklich ändert. Eine Änderung erzwingt bei allen Nutzern einen Neu-Import.

### 4.2 Cache-Ordner eines Projekts

```text
meta.json             alle Metadaten + Prüfzustand (siehe 4.3)
<prefix>_<n>.bin      Punktdaten (Teildateien à capPts Punkte)
spacing_<n>.bin       nachträglich berechneter Punktabstand (u16 je Punkt, Index meta.spIdx)
edit_<id>.bin         Rückgängig-Daten einer Bearbeitung
reg_vox.bin           Voxel der Registrierungsprüfung (Anzeige)
report_shot_*.jpg     Ansichten für den Prüfbericht
note_*.jpg            Bilder der Prüfvermerke
(LGSX)                Panorama-Würfelbilder und Cyclone-PDF, falls übernommen
exporte/              (im Speicher-Wurzelordner) Zwischenablage für Exporte im OPFS
```

### 4.3 Wichtige Felder in `meta.json`

| Feld | Inhalt |
|---|---|
| `files`, `scans`, `points`, `invalid`, `coord`, `images` | Lieferumfang aus dem Import |
| `rootMin`, `scale`, `U`, `tightMin/Max`, `nodes {p,f,o,n,x}`, `capPts` | Geometrie und Knotenverzeichnis |
| `spacing.hist` | Histogramm Punktabstand in 1-mm-Klassen (201 Klassen, letzte = ≥ 200 mm); `spacing.edited` = seitdem Punkte gelöscht |
| `spIdx`, `spIdxFiles` | Index der Zusatzdateien `spacing_<n>.bin` |
| `e57head[]` | E57-Kopf je Datei: GUID, Erstellzeit (GPS-Zeit), Bibliothek, je Scan Hersteller/Modell/Seriennr./Aufnahmezeit |
| `registration` | Ergebnis der Registrierungsprüfung (Paare, Scans, Schichtdicke, Doppelschicht, Bereich) |
| `lgsx` | aus der LGSX: Standpunkte, Verknüpfungen (Cloud-to-Cloud-Fehler, Überlappung, Stärke), Festpunkte, Koordinatensystem |
| `models[]` | Kennzahlen jeder Modellvergleich-Auswertung |
| `review.excl / note / rmax / crop` | eliminierte Standorte, Bemerkungen, Radius-Zuschnitt |
| `review.area` | gemeinsamer Auswahlbereich (Rechteck/Polygon in XY), genutzt von Dichte, Registrierung, Mesh, Export |
| `review.denArea` | Punktdichte im Bereich (gilt nur, solange Bereich und Höhenschnitt gleich sind) |
| `review.measures` | Messungen |
| `review.cp` | Kontrollpunkte `{tolH, tolV, rad, file, pts:[{name, s, ist, auto}]}` |
| `review.notes` | Prüfvermerke `{nr, p, kind, txt, view, f, w, h}` |
| `review.edits` | Bearbeitungen `{id, nr, op, n, file, bytes, fence, top, buf, clip, harm, thin, move, at, applied}` – Stapel für Rückgängig |
| `review.report` | Berichtsangaben, abgewählte Kapitel, Ansichten |

### 4.4 Darstellung

- **Renderer:** WebGL2 mit Prioritäts-Traversierung nach Bildschirmgröße (`traverse`), Punktbudget (Standard 10 Mio.) und GPU-Speichergrenze.
- **Farbmodi:** RGB, Intensität, Höhe, Scan, Punktabstand (Heatmap), Abweichung zum Modell.
- **Picking** (`pick`): rendert in eine Float-Textur; jeder Pixel enthält die exakte Punktposition relativ zur Kamera und den Scan (Fang im Umkreis von 7 px).
- **Kamera:** `V.target`, `V.dist`, `V.yaw`, `V.pitch`; `camMatrices()`.
- **`V.ortho`:** Parallelprojektion senkrecht von oben (für Bereiche und Übersichtskarte).
- **Überlagerungen:** SVG-Layer (`drawAreaOverlay`, `drawMeasOverlay`, `drawLgsx`, `drawQaOverlay`).
- **`captureView()`** setzt WebGL-Bild, SVG-Überlagerungen, Beschriftungen und Legende zusammen.

### 4.5 Punktwolke bearbeiten (`// ===== Punktwolke bearbeiten`)

- **Auswahl:** Zaun in Bildschirmkoordinaten (Rechteck oder Polygon), optional vorher senkrechte Draufsicht (`V.ortho`).
- **Optionen:** „Auswahl erweitern ±“ (`edBuf`) in m, Höhenbegrenzung über Höhenschnitt ± `edBufZ`.
- **Aktionen** (`runEdit`): `in`/`out` (Scan-Index 65535), `thinIn`/`thinOut`, `move`, `gray`, `bright`, `shade`.
- **Schreiben & Rückgängig:** Direkt in Cache-Teildateien (`createWritable({keepExistingData:true})`), Sicherung in `edit_<id>.bin`. `undoEdit` stellt bitgenau in umgekehrter Reihenfolge wieder her; `applyEdits` löscht die Rückgängig-Daten. Gelöschte Punkte (`scan = 65535`) werden im Shader verworfen und in Auswertungen über `scanVis[65535] = 0` übergangen.

### 4.6 Ergebnisse exportieren (`// ===== Ergebnisse exportieren`)

- **CSV:** Semikolon, Dezimalkomma, UTF-8 mit BOM.
- **E57** (`rxE57`): eigener Schreiber im Hauptthread (ein Scan, ScaledInteger 0,1 mm, Intensität + RGB 8 Bit, CRC-32C je Seite).
- **OBJ/IFC** (`rxObj`, `rxIfc`): OBJ mit Eckpunktfarben; IFC4 mit `IfcBuildingElementProxy`, `IfcTriangulatedFaceSet`, `IfcStyledItem` und `IfcPropertySet`.

### 4.7 Prüfbericht (PDF)

- **`PdfDoc`:** eigener PDF-Schreiber (Helvetica / Helvetica-Bold WinAnsi, Symbol, ZapfDingbats, JPEG-Bilder, Flate-Kompression).
- **`repChapters()`:** liefert die Kapitel (`Projekt`, `Übersichtskarte`, `Lieferumfang`, `Punktdichte`, `Standorte`, `Registrierung`, `LGSX`, `Modellvergleich`, `Kontrollpunkte`, `Messungen`, `Prüfvermerke`, `Ansichten`).

---

## 5. Verfahren und festgelegte Regeln (fachlich prüfen!)

Diese Punkte sind Annahmen der Entwicklung, keine Normvorgaben:

| Thema | Umsetzung |
|---|---|
| Punktabstand je Punkt | Geschätzt aus der Punktzahl in 3×3×3-Nachbarzellen (Zellgröße 6 cm, in dünnen Bereichen 24/96 cm). Kein echter Nächster-Nachbar-Abstand. |
| Ampel Punktdichte | grün ≥ 95 % der Punkte ≤ Soll-Abstand, gelb ≥ 80 %, sonst rot |
| Registrierungsprüfung | Ebene je Voxel und Scan (PCA), Vergleich benachbarter Scans; je Scanpaar 95-%-Wert \|d\| als „2σ“; robuste 6-Parameter-Ausgleichung. Schichtdicke 2σ je Voxel; Kurtosis < 1,6 = Doppelschicht. |
| LGSX-Werte | 1:1 aus der Cyclone-Projektdatenbank |
| Modellvergleich | Exakter Punkt-Dreieck-Abstand; Kennzahlen aus Stichprobe bis 4 Mio. Punkte; grün bis Toleranz, gelb bis 2-fach |
| Kontrollpunkte „Fläche“ | ΔZ = Median der dichtesten Höhengruppe (Fenster max(2 cm, r/2)) im Suchradius r; < 3 Punkte → „unsicher“ |
| Kontrollpunkte „Punkt“ | Ist-Lage manuell angeklickt (Fang im 7-px-Umkreis) → ΔX, ΔY, ΔZ, Lage horizontal |
| Toleranzampeln allgemein | grün ≤ Toleranz, gelb ≤ 2 × Toleranz, rot darüber |

---

## 6. Bekannte Grenzen und offene Punkte

- **OPFS-Kontingent:** Große Projekte gehören in einen gewählten Ordner auf der SSD.
- **LGSX-Punktimport:** Die LGSX enthält keine Scan-Kennung je Punkt; Zuordnung zum nächstgelegenen Standpunkt (`scan.assigned = 'nearest'`). Bilder in JPEG XR (HDR, Tiefe) kann Edge nicht anzeigen; genutzt werden nur die JPEG-Würfelbilder.
- **Kontrollpunkte:** Keine Koordinatentransformation (nur Erkennung vertauschter Rechts-/Hochwerte).
- **Projekte vor v0.15:** Keine E57-Kopfdaten gespeichert; über „E57-Kopfdaten nachlesen …“ im Prüfbericht ergänzbar.
- **Skalierung:** Getestet mit echten Daten bis 30 GB (1,56 Mrd. Punkte, Import ca. 5,5 min). Registrierungsprüfung und Mesh wurden auf der vollen 30-GB-Datei nur teilweise erprobt.
- **Ideen für künftige Versionen:**
  - Dichte- und Lückenkarte (Draufsicht) im Bericht
  - Standortliste mit Koordinaten im Anhang
  - Vergleich mit einer früheren Prüfung derselben Lieferung
  - Einlesen von Kontrollpunkten in anderen Koordinatensystemen
  - Mehrsprachige Benutzeroberfläche (Englisch / Deutsch)

---

## 7. Hinweise für die Weiterentwicklung

- Die Datei ist groß (~540 KB). Abschnitte gezielt über die Überschriften `// ----` suchen statt die ganze Datei zu lesen.
- Änderungen nach jedem Schritt im Browser prüfen: Testserver starten, Testprojekt per `?url=` laden, Konsole auf Fehler prüfen.
- **Anleitung im Werkzeug** (`<div id="help">`) bei jeder Funktionsänderung mitpflegen.
- Bei Versionssprüngen `TOOL_VERSION` (Bericht) und die Versionszeile im Kopf der Seitenleiste anpassen. `APP_VERSION` ist die Version des E57-Writers und `CACHE_FORMAT` die des Cache-Formats; beide nur bei echtem Bedarf ändern.

---

## Lizenz und Hinweise

Dieses Projekt steht unter der **GNU General Public License v3.0 (GPL-3.0-or-later)** – siehe [`LICENSE`](LICENSE).  
Die Nutzung erfolgt auf eigene Verantwortung ohne Gewährleistung.

**Markenhinweis:** *Leica*, *Cyclone REGISTER 360* und *LGSX* sind Marken bzw. Formate von Leica Geosystems. Dieses Projekt ist ein unabhängiges Open-Source-Werkzeug und steht in keiner Verbindung zu Leica Geosystems.
