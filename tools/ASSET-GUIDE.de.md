# Asset-Leitfaden: Modelle, Texturen und Sounds für VanguardMod

**English:** [ASSET-GUIDE.md](ASSET-GUIDE.md)

Dieser Leitfaden ist für alle, die 3D-Modelle, Texturen oder Sounds für
[VanguardMod](https://github.com/vanguardmod/vanguard-mod) (ET: Legacy 2.83.2)
bauen. Der erste Auftrag ist die Rotationskanone **Venom** (Asset-Wunschliste
§3.3, siehe die [Venom-Checkliste](#5-venom-checkliste) unten), aber alles
hier gilt für jedes Waffenmodell.

Was in diesem Ordner liegt:

- dieser Leitfaden (Links zu den Werkzeugen, die Regeln des Spiels, die
  Venom-Checkliste);
- unsere eigenen kleinen Prüfskripte [`md3check.py`](md3check.py),
  [`tgacheck.py`](tgacheck.py) und [`wavcheck.py`](wavcheck.py)
  (MIT-Lizenz, nur Python-3.9-Standardbibliothek, nichts zu installieren).

Was hier **nicht** liegt: Programme, Add-ons, Modelle, Texturen oder Sounds
von Dritten. Wir verlinken nur die offiziellen Projektseiten. Lade die
Werkzeuge von dort, nie von Spiegeln oder Re-Uploads.

Inhalt:

1. [Herkunft und Lizenz der Assets](#1-herkunft-und-lizenz-der-assets)
2. [Werkzeuge](#2-werkzeuge)
3. [Was das Spiel erwartet](#3-was-das-spiel-erwartet)
4. [Unsere Prüfskripte](#4-unsere-prüfskripte)
5. [Venom-Checkliste](#5-venom-checkliste)

---

## 1. Herkunft und Lizenz der Assets

Alles, was in VanguardMod landet, muss **deine eigene Arbeit** sein oder
unter einer Lizenz stehen, die uns erlaubt, es im Mod-pk3 auszuliefern (zum
Beispiel CC0 oder CC-BY, mit der Namensnennung in deiner Lieferung). Die
Regeln:

- **Keine gerippten Assets.** Nichts aus anderen Spielen oder Mods
  übernehmen, abpausen, konvertieren oder „remixen“: **kein Return to Castle
  Wolfenstein** (der Quellcode ist GPL, Modelle, Texturen und Sounds sind es
  **nicht**), **kein NoQuarter, kein Jaymod, kein ETPro**, keine
  Original-W:ET-Dateien, keine kommerziellen Pakete.
- **Die Venom braucht ein eigenes Design.** Bau die RTCW-Venom nicht nach;
  die Idee in der Wunschliste ist eine „Prototyp“-Gatling aus dem
  2. Weltkrieg.
- **Original-Dateien nur als Größenvergleich.** Du darfst ein ET-Modell aus
  deiner eigenen Spielinstallation öffnen, um Größe und Ausrichtung zu
  vergleichen (siehe [Maßstab](#33-maßstab-und-einheiten)). Modellier nicht
  darauf auf, übernimm keine UVs oder Texturen und lösch es vor dem Export
  aus der Szene.
- **Fotos und Texturen:** nur Fotos, die du selbst gemacht hast, oder
  Texturen unter einer Lizenz wie CC0, die die Weitergabe in einem Spiel
  erlaubt. Schreib Quelle und Lizenz jedes fremden Teils in deine Lieferung.
- **Sounds:** selbst aufnehmen oder erzeugen, oder Samples unter einer
  Lizenz nehmen, die die Weitergabe erlaubt (CC0, CC-BY mit Nennung). Keine
  Sounds aus Filmen, Spielen oder Sample-Bibliotheken, deren Lizenz die
  Weitergabe als Rohdatei verbietet (ein pk3 ist ein Zip, das jeder öffnen
  kann).
- **Die Lizenz der Werkzeuge betrifft deine Arbeit nicht.** Blender, GIMP,
  Krita und Audacity sind GPL-Programme, aber was du damit erstellst, gehört
  dir.
- **Credits:** Assets des Projektinhabers werden als **wahke** genannt.
  Andere Mitwirkende bestimmen selbst, unter welchem Namen sie genannt werden.

Die fertigen Dateien kommen ins Mod-Repository
([vanguardmod/vanguard-mod](https://github.com/vanguardmod/vanguard-mod), Ordner
`etmain/`, Code unter GPL-3.0-or-later; Asset-Quellen unter
`assets-source/`). Gib bei der Lieferung die Lizenz an.

---

## 2. Werkzeuge

Erst die Übersicht, Details darunter. „Stand“ bezieht sich auf Dezember 2026.

| Werkzeug | Wofür | Lizenz | Plattformen | Stand |
|---|---|---|---|---|
| [Blender](https://www.blender.org/download/) | Modellieren, UVs, Baken | GPL-2.0-or-later ([Lizenzseite](https://www.blender.org/about/license/)) | Windows, macOS, Linux | gepflegt |
| [RtCW:ET Blender Model Tools](https://github.com/mino-git/rtcw-wet-blender-model-tools) | Blender-Add-on: Import/Export von MD3, MDC, MDS, MDM/MDX, TAG | GPL-2.0 | überall, wo seine Blender-Version läuft | **alt**: gebaut für Blender 2.80 (und 2.79), letztes Update Aug. 2024, keine Unterstützung für Blender 4.x |
| [Maverick Model 3D](https://clover.moe/mm3d) | Kleiner Modellierer mit eingebautem MD3-Import/-Export inkl. Tags | GPL-2.0-or-later | Windows, macOS, Linux ([Flathub](https://flathub.org/apps/moe.clover.mm3d)) | gepflegt (1.3.15, Aug. 2024) |
| [Q3 Model Tool](https://github.com/isRyven/Q3-Model-Tool) („ET Model Tool“) | Nacharbeiten: Tags setzen/drehen, Shader umbenennen, Ursprung verschieben, skalieren | MIT | Windows | **alt, nicht mehr gepflegt** (v1.6.2, Veröffentlichung 2019) |
| [MD3View](https://github.com/UberGames/MD3View) | Schneller MD3-Betrachter | GPL-3.0-or-later | Windows (nur Quellcode) | **alt, nicht mehr gepflegt** (2011), keine offizielle Programmdatei mehr |
| [Castle Model Viewer](https://castle-engine.io/castle-model-viewer) | MD3-Betrachter mit Animationswiedergabe | GPL-2.0-or-later | Windows, macOS, Linux | gepflegt (5.2.0 stabil) |
| MD3-Betrachter im Browser | – | – | – | **keiner gefunden**, den wir empfehlen können, siehe unten |
| [Audacity](https://www.audacityteam.org/download/) | Schneiden, Loopen, WAV-Export | GPL-3.0 ([Lizenz](https://github.com/audacity/audacity/blob/master/LICENSE.txt)) | Windows, macOS, Linux | gepflegt (4.0.2) |
| [GIMP](https://www.gimp.org/downloads/) | Texturen, Icons, TGA-Export | GPL-3.0-or-later ([Lizenz](https://www.gimp.org/about/COPYING)) | Windows, macOS, Linux | gepflegt (3.2.8) |
| [Krita](https://krita.org/en/download/) | Texturen malen | GPL-3.0 ([Lizenz](https://krita.org/en/about/license/)) | Windows, macOS, Linux | gepflegt |
| [NetRadiant-custom](https://garux.github.io/NRC/) | Map-Editor | GPL-2.0 / LGPL-2.1 / BSD (gemischt, siehe Repo) | Windows, Linux | gepflegt; **für Waffen nicht nötig** |

### Blender und das Add-on RtCW:ET Model Tools

Blender ist das Hauptwerkzeug. Blender selbst kann kein MD3 schreiben; das
Add-on [RtCW:ET Blender Model Tools](https://github.com/mino-git/rtcw-wet-blender-model-tools)
bringt Import und Export für MD3, MDC, MDS, MDM/MDX und TAG mit.

**Blender-Versionen (geprüft im Dezember 2026):** Die
[Download-Seite](https://mino-git.github.io/rtcw-wet-blender-model-tools/downloads.html)
des Add-ons bietet einen Build für **Blender 2.80** (v1.0.0 rc5, zuletzt
aktualisiert im August 2024) und einen reinen Import/Export-Build für
Blender 2.79. Der Code nennt Blender 2.80 als Mindestversion. Für Blender
3.x, 4.x oder 5.x gibt es keinen Build, und zwei Issues mit der Bitte um
Unterstützung für Blender 4.3 sind unbeantwortet offen
([#21](https://github.com/mino-git/rtcw-wet-blender-model-tools/issues/21),
[#22](https://github.com/mino-git/rtcw-wet-blender-model-tools/issues/22)).
Mit neueren Blender-Versionen haben wir das Add-on **nicht** selbst getestet.

Ein Ablauf, der davon nicht abhängt:

1. Modellieren, UVs und Texturen im aktuellen Blender.
2. Den offiziellen **Blender-2.80**-Build als zweite, portable Kopie
   installieren (Zip/Tar von [download.blender.org](https://download.blender.org/release/Blender2.80/);
   deine normale Installation bleibt unberührt) und dort das Add-on
   installieren (Edit → Preferences → Add-ons → Install, nach „rtcw“
   suchen, aktivieren).
3. Das Mesh als **OBJ** hinüberholen (UVs und Materialnamen bleiben
   erhalten). Neuere `.blend`-Dateien öffnen sich in altem Blender nicht
   zuverlässig.
4. In Blender 2.80: Tags hinzufügen, Materialnamen prüfen, MD3 exportieren.

Regeln des Add-ons (aus seiner [Anleitung](https://mino-git.github.io/rtcw-wet-blender-model-tools/user_guide.html)):

- Die Werkzeuge liegen in der Seitenleiste der 3D-Ansicht (N), **nur im
  Object Mode**.
- Ein **Tag** ist ein **Empty** mit Anzeigetyp **Arrows**, benannt `tag_…`
  (klein geschrieben). Der X-Pfeil des Empty ist die Vorwärtsrichtung des Tags.
- Der **Materialname ist der Shader-Name**, der im MD3 landet, z. B.
  `models/weapons2/venom/venom.tga`. Node-Setups werden ignoriert.
- Meshes vor dem Export **triangulieren**, **Modifier und Skalierung
  anwenden**; Modifier werden nicht exportiert. Nur die aktive UV-Map zählt.
- Die oberste Collection aktiv setzen; alles Sichtbare darin wird
  exportiert. Für eine statische Waffe den Frame-Bereich auf einen Frame
  stellen.
- Koordinaten werden 1:1 geschrieben: eine Blender-Einheit = eine
  Spieleinheit. Stell das Einheitensystem der Szene auf *None*, sonst
  verwirren die „Meter“.

### Maverick Model 3D

Ein kleiner, gepflegter Modellierer, der MD3 direkt liest und schreibt,
inklusive Tags (in Maverick heißen Tags **Points**; das Handbuch hat eine
[Seite zu Quake-MD3](https://clover.moe/mm3d_manual/olh_quakemd3.html)).
Gut, um einen Export zu prüfen, Tags zu korrigieren oder einfache Modelle
ohne den Blender-Versionswechsel zu bauen. Downloads für Windows, macOS und
Flathub auf [clover.moe/mm3d](https://clover.moe/mm3d); Quellcode auf
[GitHub](https://github.com/clover-moe/mm3d). Ab Version 1.3.13 braucht es
OpenGL 3; stürzt es auf einem alten Windows-PC beim Start ab, empfiehlt die
Seite 1.3.12.

### Q3 Model Tool („ET Model Tool“)

Ein Windows-Werkzeug aus der RTCW/ET-Modding-Zeit, mit Quellcode unter MIT
veröffentlicht ([Repo](https://github.com/isRyven/Q3-Model-Tool),
[Releases](https://github.com/isRyven/Q3-Model-Tool/releases),
[Dokumentation](https://isryven.github.io/Q3-Model-Tool/)). Nützlich für
Nacharbeiten an einem fertigen MD3: Tag von Hand setzen, Tag-Achsen
umkehren/tauschen, Shader und Surfaces umbenennen, Ursprung verschieben,
skalieren. **Alt und nicht mehr gepflegt** (v1.6.2, Code 2019
veröffentlicht); mach vor dem Bearbeiten eine Kopie deiner Datei.

### MD3View

Der klassische Schnellbetrachter (Build von Raven Software). Die
ursprüngliche Download-Seite gibt es nicht mehr; übrig ist ein
Quellcode-Spiegel des letzten offiziellen Builds
([UberGames/MD3View](https://github.com/UberGames/MD3View),
GPL-3.0-or-later, Visual-Studio-Projekt, Windows). **Alt (2011), nicht mehr
gepflegt, keine offizielle Programmdatei.** Nur sinnvoll, wenn du es selbst
baust; Maverick und Castle Model Viewer decken dasselbe ab.

### MD3-Animationsbetrachter: Castle Model Viewer

[Castle Model Viewer](https://castle-engine.io/castle-model-viewer)
(GPL-2.0-or-later, [Quellcode](https://github.com/castle-engine/castle-model-viewer))
öffnet MD3 und spielt die Animations-Frames ab
([MD3-Hinweise](https://castle-engine.io/md3)). Er liest eine
`animation.cfg` im Quake-3-Stil, nicht die `weapon.cfg` von ET; ohne sie
spielt er alle Frames als eine Animation ab, und das reicht, um
Hand-Animationen zu prüfen. Für die Venom brauchst du ihn nur, wenn du
eigene Hände baust (reserviert, siehe Checkliste): Die Waffe selbst ist
statisch.

### MD3-Betrachter im Browser

Wir haben **keinen gepflegten Browser-Betrachter** gefunden, der deine
eigene MD3-Datei öffnet. Der Web-Build von Castle Model Viewer ist eine
[frühe Vorabversion](https://castle-engine.io/web-demos/castle-model-viewer-mobile/)
und konnte laut letzter Ankündigung noch keine beliebigen Dateien öffnen.
Lad unveröffentlichte Assets nicht bei Online-Konvertern hoch: Dann liegt
die Datei auf einem fremden Server. Nimm einen Desktop-Betrachter und
`md3check.py`.

### Audacity (Sounds)

[Audacity](https://www.audacityteam.org/download/) zum Schneiden, für
Blenden, Loops und den Export. Exportiere als **WAV, signed 16-bit PCM,
mono**, Projektrate **22050 Hz** (siehe [Sounds](#38-sounds-wav)). Kein
32-bit-Float-Export.

### GIMP oder Krita (Texturen und Icons)

Beides geht. [GIMP](https://www.gimp.org/downloads/) exportiert TGA direkt:
Im Exportdialog **RLE-Kompression ausschalten**; Ursprung „unten links“ ist
die klassische Wahl (oben links lädt ET: Legacy auch). Alphakanal behalten
oder entfernen, je nach Datei (siehe [Texturen](#36-texturen-tga)).
[Krita](https://krita.org/en/download/) ist das bessere Malprogramm; prüf
seine TGA-Ausgabe mit `tgacheck.py` oder mach den Export in GIMP fertig.

### NetRadiant-custom

[NetRadiant-custom](https://garux.github.io/NRC/)
([Repo](https://github.com/Garux/netradiant-custom)) ist ein Map-Editor. Für
**Waffenmodelle brauchst du ihn nicht**. Er ist nur wichtig, wenn ein Modell
als `misc_model` in eine Map gesetzt wird, und das passiert mit der Venom nie.

---

## 3. Was das Spiel erwartet

Die Regeln unten stammen aus dem Quellcode von ET: Legacy (Modell-Lader
`src/renderer/tr_model.c`, Bild-Lader `src/renderercommon/tr_image_tga.c`
und `src/renderer/tr_image.c`, Sound-Lader `src/client/snd_codec_wav.c`) und
aus dem VanguardMod-Code für die Venom (`src/game/bg_vg_venom.c`,
`src/cgame/cg_vg_venom.c`, `etmain/weapons/venom.weap`).

### 3.1 Dateipfade im pk3

Ein pk3 ist eine Zip-Datei. Die Pfade darin gehen von der Wurzel aus und
haben immer **Schrägstriche nach vorn und Kleinbuchstaben**. Im
Mod-Repository liegen sie unter `etmain/` und werden beim Bauen in
`vanguard_v*.pk3` gepackt.

| Was | Pfad im pk3 |
|---|---|
| Waffenmodelle und ihre Texturen | `models/weapons2/venom/…` |
| Waffensounds | `sound/weapons/venom/…` |
| HUD-Icons | `icons/…` |
| Limbo-Menü-Karten | `gfx/limbo/…` |
| Shader-Skripte (schreiben wir) | `scripts/*.shader` |
| Waffendefinition (schreiben wir) | `weapons/venom.weap` |

Innerhalb eines pk3 ignoriert das Spiel Groß-/Kleinschreibung, Ordner auf
einem Linux-Server oder -Client aber nicht. Überall Kleinbuchstaben ersparen
Überraschungen.

**Schnelltest deiner Dateien:** Pack sie mit den Pfaden oben in ein Zip,
benenn es z. B. in `zz_venom_test.pk3` um, kopier es in den Ordner
`vanguard/` deiner ET:-Legacy-Installation und starte das Spiel mit der Mod
und einer lokalen Map (`/devmap oasis`). Pure-Server laden nur pk3s, die der
Server auch hat, also lokal testen. Lass vorher die
[Checkliste](#5-venom-checkliste) über das pk3 laufen.

### 3.2 MD3-Grundlagen

- MD3 **Version 15**, nur Dreiecke. ET nutzt auch MDC (komprimiertes MD3);
  liefere MD3, das Spiel probiert `.md3` zuerst.
- Eine statische Waffe hat **einen Frame**.
- Jede **Surface** hat einen Shader. Halte jede Surface unter **1000
  Vertices**: ET: Legacy nimmt bis 10000 und verwirft das Modell darüber,
  aber der Original-Renderer 2.60b und viele Werkzeuge hören bei etwa 1000
  auf. Teil große Meshes in mehrere Surfaces.
- Surface-Namen: klein geschrieben. Das Spiel schneidet ein `_x` am Ende
  eines Surface-Namens ab (`barrel_1` wird zu `barrel`); das ist nur für
  `.skin`-Dateien wichtig.
- Vertex-Positionen werden in 1/64-Einheiten-Schritten gespeichert, höchstens
  ±512 Einheiten vom Ursprung. Alles weiter draußen schneidet ein Exporter
  ohne Warnung ab.
- Die Frame-Grenzen (Bounds) werden fürs Culling genutzt. Exportier neu,
  statt Vertices im Hex-Editor zu ändern, sonst verschwindet das Modell am
  Bildschirmrand.

### 3.3 Maßstab und Einheiten

- **1 Spieleinheit ≈ 1 Zoll ≈ 2,54 cm.** Ein stehender Spieler ist
  72 Einheiten groß (die Bounding-Box reicht von −24 bis +48).
- Modelle für die Ich-Perspektive (`v_`) sind für die Ansicht skaliert,
  nicht auf echte Größe. Bemiss und platzier `v_venom.md3` wie das
  Original `models/multiplayer/mg42/v_mg42.md3`: Die Venom nutzt die
  Standard-Hände der MG42 und deren Animationen, und der Ursprung der Waffe
  kommt auf den `tag_weapon` der Hände. Zum Vergleich (mit `md3check.py`
  aus einem lokalen pak0 gemessen, hier nicht enthalten): `v_mg42.md3` ist
  etwa **108 × 14 × 15 Einheiten** (X × Y × Z) groß, Ursprung im
  Griffbereich, Mündung (`tag_flash`) bei etwa X = 70.
- Das Weltmodell `venom.md3` sitzt in der Hand des Spielermodells; das
  Original `models/multiplayer/mg42/mg42_3rd.md3` ist etwa
  **50 × 34 × 17 Einheiten** groß.
- Achsen: **+X nach vorn** (entlang des Laufs), **+Y nach links**,
  **+Z nach oben**.

### 3.4 Tags

Ein Tag ist ein benannter Punkt mit eigenen Achsen. Die Engine sucht Tags
über den genauen Namen, **mit Groß-/Kleinschreibung** (`tag_barrel`, nie
`Tag_Barrel`).

| Tag | In welchem Modell | Wofür |
|---|---|---|
| `tag_weapon` | im **Hand**-Modell (Original `v_mg42_hand.md3`) und im Spielermodell | dort wird der Ursprung der Waffe angehängt. In `v_venom.md3` brauchst du ihn nicht (das Original `v_mg42.md3` hat einen im Ursprung; schadet nicht). Pflicht nur in eigenen Händen `v_venom_hand.md3` (reserviert). |
| `tag_barrel` | `v_venom.md3` **und** `venom.md3` – **Pflicht** | Drehachse des Laufbündels, +X zeigt entlang der Läufe nach vorn. Die optionalen Lauf-Modelle werden hier angehängt und um +X gedreht. |
| `tag_flash` | `v_venom.md3` und `venom.md3` – dringend empfohlen | die Mündung. Das Standard-Mündungsfeuer der MG42 und der Anfang der Leuchtspur sitzen hier; ohne den Tag erscheinen beide im Ursprung des Modells. |
| `tag_brass` | Ich-Perspektive: im **Hand**-Modell (Standard-Hände der MG42); 3. Person: nicht genutzt | wo in der Ich-Perspektive die Hülsen herausfliegen. Weil die Venom die Standard-Hände nutzt, kommen die Hülsen am Auswurf der MG42 heraus: Leg den Auswurf der Venom in die Nähe (in `v_mg42.md3` sitzt der Tag bei etwa X −21, Y −7, Z −3). Ein `tag_brass` in `v_venom.md3` ist optional; er markiert uns den Auswurf. In der 3. Person ist die Hülsenposition ein fester Versatz in `venom.weap`. |

Lauf-Modelle (`v_venom_barrel.md3`, `venom_barrel.md3`) brauchen keine Tags:
Ihr **Ursprung muss genau auf der Drehachse** liegen und die Läufe müssen
entlang +X laufen, sonst eiern sie beim Drehen.

### 3.5 Polygon- und Textur-Budget

| Datei | Dreiecke | Textur |
|---|---|---|
| `v_venom.md3` (Ich-Perspektive) | ca. 1500–3000 (inkl. Läufe) | 512×512 |
| `venom.md3` (Welt) | ca. 500–1000 (inkl. Läufe) | 256×256 reicht |
| `iconw_venom.tga`, `iconw_venom_1_select.tga` | – | 128×64 mit Alpha |
| `gfx/limbo/venom_card.tga` (reserviert) | – | 256×128 |

Zum Vergleich: Die Original-MG42 in der Ich-Perspektive hat etwa
570 Dreiecke. Nimm wenn möglich eine Textur pro Modell (eine eigene
`venom_barrel.tga` für die Läufe ist in Ordnung).

### 3.6 Texturen (TGA)

- **24 Bit** (ohne Transparenz) oder **32 Bit mit Alpha** (Transparenz,
  Icons). Kein 16 Bit, keine Paletten-/indizierten Bilder: Das Spiel lehnt
  sie ab.
- **Unkomprimiert.** ET: Legacy lädt auch RLE-komprimierte TGA, manche
  Werkzeuge und ältere Engines aber nicht; unkomprimiert ist immer sicher.
- **Zweierpotenzen** (64, 128, 256, 512 …), Breite und Höhe unabhängig
  voneinander. Andere Größen werden beim Laden auf die nächste Zweierpotenz
  hochgerechnet: unscharf und verschwenderisch.
- JPG geht für undurchsichtige Skins; Icons brauchen TGA wegen des
  Alphakanals.
- Prüf jede Datei mit `tgacheck.py` (oder `md3check.py --venom` für den
  ganzen Satz).

### 3.7 Shader

Der Name in einer MD3-Surface (der Materialname in Blender) ist ein
**Shader-Name**, meist einfach der Texturpfad:
`models/weapons2/venom/venom.tga`. Definiert kein Shader-Skript diesen
Namen, lädt das Spiel das Bild selbst (erst `.tga`, dann `.jpg`). Mehr
braucht eine normale Waffe nicht.

Ein Shader-**Skript** (`scripts/*.shader`) ist nur für Effekte nötig:
durchsichtige Ausschnitte, Glanz, Leuchten. Sag uns, was du willst; das
Skript schreiben wir auf der Code-Seite. Beispiel für ein Teil mit
Alpha-Test (ausgeschnittene Kanten, beide Seiten sichtbar):

```
models/weapons2/venom/venom_grill
{
	cull none
	{
		map models/weapons2/venom/venom_grill.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}
```

Nimm nie einen Festplattenpfad wie `C:\Users\…\venom.tga` als
Materialnamen. `md3check.py` meldet das als Fehler.

### 3.8 Sounds (WAV)

- **WAV, signed 16-bit PCM, mono, 22050 Hz.** 44100 Hz lädt auch; 11025 Hz
  klingt dumpf. Mono ist wichtig: Waffensounds werden im Raum platziert.
- **Kein 32-bit Float, kein ADPCM oder anderes komprimiertes WAV.**
  ET: Legacy schaut nicht auf das Format-Feld im WAV; so eine Datei spielt
  als lautes Rauschen.
- **Loops (`venom_fire.wav`, `venom_fire_far.wav`):** Das Spiel wiederholt
  die **ganze Datei**. Loop-Punkte oder Marker in der WAV (`smpl`-/`cue`-
  Chunks) werden **ignoriert**. Schneid die Datei so, dass ihr Ende nahtlos
  in den Anfang übergeht: an Nulldurchgängen schneiden oder das Ende in den
  Anfang überblenden, und in Audacity mit Loop-Wiedergabe anhören.
  `wavcheck.py --loop` warnt vor einem hörbaren Sprung an der Nahtstelle.
- Nicht übersteuern; vergleich die Lautstärke im Spiel mit der Original-MG42.

---

## 4. Unsere Prüfskripte

Python 3.9 oder neuer, nur Standardbibliothek. Dateien können auf der Platte
oder in einem pk3 liegen (`archiv.pk3:pfad/im/pk3`), du brauchst also nie
eine entpackte Kopie der Spieldaten. Rückgabewert 0 = OK, 1 = eine Prüfung
ist fehlgeschlagen, 2 = Datei nicht lesbar.

```
python md3check.py model.md3                       # was drin ist, plus allgemeine Prüfungen
python md3check.py --require-tags tag_barrel,tag_flash v_venom.md3
python md3check.py --venom models/weapons2/venom/v_venom.md3
python md3check.py --venom zz_venom_test.pk3       # die ganze Venom-Checkliste
python tgacheck.py --need-alpha --size 128x64 icons/iconw_venom.tga
python wavcheck.py --loop sound/weapons/venom/venom_fire.wav
```

`md3check.py` zeigt Frames, Tags (Position und Achsen), Surfaces mit
Vertex- und Dreieckszahl und Shader-Namen, Summen und die Bounding-Box mit
der Größe in Einheiten und Zentimetern. Beispiel (unser eigenes
Magazin-Modell):

```
== models/vanguard/clip/clip_axis.md3 ==
MD3 v15, internal name 'models/vanguard/clip/clip_axis.md3', 9076 bytes
frames:    1
  frame 0 'clip': min (-1.59, -7.75, 0.00) max (1.59, 7.75, 2.09) radius 8.15
tags:      0
surfaces:  1
  clip               384 verts   216 tris
    shader models/vanguard/clip/clip_axis.tga
total:     216 triangles, 384 vertices
bounds:    min (-1.59, -7.75, 0.00) max (1.59, 7.75, 2.09) (frame 0 mesh)
size:      3.2 x 15.5 x 2.1 units (X x Y x Z, about 8 x 39 x 5 cm)
result:    OK (0 errors, 0 warnings)
```

`--venom` ergänzt die Venom-Regeln: `tag_barrel` vorhanden und nach vorn
gerichtet, `tag_flash` vorhanden, Dreiecks-Budget, Texturen unter
`models/weapons2/venom/`, Lauf-Modelle auf der X-Achse zentriert. Mit einem
Ordner oder pk3 geht es die ganze Checkliste unten durch und prüft auch die
TGA- und WAV-Dateien. `--strict` lässt auch Warnungen fehlschlagen.

Die Tests (`tools/tests/`) bauen winzige künstliche Dateien und brauchen
keine Spieldaten. Start: `python -m unittest discover -s tools/tests`.

---

## 5. Venom-Checkliste

Entspricht Abschnitt 3.3 der Asset-Wunschliste und der Asset-Liste in
`src/game/bg_vg_venom.c`. **Pflicht:** Fehlt eine davon, bleibt die Waffe aus
(„Venom assets not installed“). **Optional:** wird benutzt, wenn vorhanden.
**Reserviert:** ist vorgemerkt, wird derzeit nicht geladen.

**Nimm die RTCW-Venom nicht und bau sie nicht nach** – eigenes Design (siehe
[§1](#1-herkunft-und-lizenz-der-assets)).

**Modelle** (MD3, Texturen TGA/JPG als Zweierpotenz):

| Datei | Was | Status | Hinweise |
|---|---|---|---|
| `models/weapons2/venom/v_venom.md3` | Ansicht aus der Ich-Perspektive | **Pflicht** | ca. 1500–3000 Dreiecke; hängt am `tag_weapon` der Standard-MG42-Hände (`models/multiplayer/mg42/v_mg42_hand.md3`), also so ausrichten wie `v_mg42.md3`; braucht **`tag_barrel`** auf der Laufachse, Richtung nach vorn (+X) |
| `models/weapons2/venom/venom.md3` | Weltmodell (in der Hand anderer Spieler) | **Pflicht** | ca. 500–1000 Dreiecke, ebenfalls mit **`tag_barrel`** |
| `models/weapons2/venom/v_venom_barrel.md3` | rotierende Läufe (1. Person) | Optional | Ursprung genau auf der Drehachse; der Code dreht sie um +X von `tag_barrel`. Fehlen sie, gehören die Läufe einfach zum Waffenmodell (drehen sich dann nicht) |
| `models/weapons2/venom/venom_barrel.md3` | rotierende Läufe (Welt) | Optional | wie oben |
| `models/weapons2/venom/venom_pickup.md3` | Modell am Boden | Reserviert | die Venom liegt nie am Boden (kein Map-Item, wird nicht fallen gelassen) |
| `models/weapons2/venom/venom.tga` (+ optional `venom_barrel.tga`) | Texturen | über die Modelle | 512×512 für 1. Person, 256×256 reicht für die Welt; die MD3s müssen auf diese Pfade zeigen |
| `models/weapons2/venom/v_venom_hand.md3` + `models/weapons2/venom/weapon.cfg` | eigene Hände + Animationstabelle | Reserviert | nur falls eigene Hand-Animationen gewünscht sind; dann zwei Zeilen in `weapons/venom.weap` umstellen |

Animationen für die 1. Person: Der Code nutzt die **Hände und Animationen
der MG42** (Ziehen, Wegstecken, Feuern, Nachladen, Ruhe), ein statisches
Waffenmodell reicht also. Spielermodelle (3. Person) benutzen die
Animationen des mobilen MG42.

**Sounds** (`sound/weapons/venom/`, WAV mono 22050 Hz):

| Datei | Was | Status | Länge |
|---|---|---|---|
| `venom_spinup.wav` | Läufe drehen hoch | **Pflicht** | ~0,5–0,8 s (Standard-Hochdrehzeit 0,6 s) |
| `venom_fire.wav` | Dauerfeuer, **als Loop** | **Pflicht** | ~0,5–1 s, nahtlos |
| `venom_spindown.wav` | Läufe laufen aus | **Pflicht** | ~0,8–1,2 s (Standard-Auslaufzeit 1,0 s) |
| `venom_reload.wav` | Nachladen | **Pflicht** | ~3–3,5 s (Nachladezeit 3,5 s) |
| `venom_fire_far.wav` | Feuer aus der Ferne, Loop | Optional | wie `venom_fire.wav` |
| `venom_empty.wav` | Klick bei leerem Magazin | Optional (sonst Standard-Klick) | < 0,3 s |
| `venom_pickup.wav` | Aufheben | Reserviert (kein Aufheben möglich) | < 0,5 s |

**Icons / HUD** (TGA mit Alpha):

| Datei | Was | Status | Größe |
|---|---|---|---|
| `icons/iconw_venom.tga` | Waffen-Icon (HUD, Killfeed) | **Pflicht** | 128×64 |
| `icons/iconw_venom_1_select.tga` | Waffenauswahl | **Pflicht** | 128×64 |
| `gfx/limbo/venom_card.tga` | Bild für das Limbo-Waffenmenü | Reserviert (die Venom ist nie im Limbo-Menü) | 256×128 |

Brauchst du nicht zu liefern: Mündungsfeuer, Hülsen, Überhitzungs-Zischen
und Einschläge kommen aus den Standard-Dateien von ET;
`weapons/venom.weap` schreiben wir selbst, sie liegt schon im Code.

**Vor der Lieferung:**

- [ ] Alle Dateien aus den Tabellen, genaue Pfade, Kleinbuchstaben.
- [ ] `python md3check.py --venom dein.pk3` endet mit `checklist: OK`
      (übrige Warnungen in der Lieferung kurz begründen).
- [ ] `tag_barrel` (und am besten `tag_flash`) in beiden Waffenmodellen.
- [ ] `venom_fire.wav` loopt ohne Klick (mit Loop-Wiedergabe anhören).
- [ ] Herkunft und Lizenz jedes Teils notiert; nichts aus anderen Spielen
      oder Mods.
