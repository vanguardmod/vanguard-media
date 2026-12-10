# Bei VanguardMod media mitmachen

**English:** [CONTRIBUTING.md](CONTRIBUTING.md)

Die allgemeinen Regeln (Ablauf, Conventional Commits, Changelog,
Englisch + Deutsch, Bug-Reports, Sicherheit) stehen im
[Leitfaden der Organisation](https://github.com/vanguardmod/.github/blob/main/CONTRIBUTING.de.md).
Diese Datei ergänzt, was in diesem Repository besonders ist.

## Bevor du Bilder einreichst

Die Medien hier sind **nicht offen lizenziert** (siehe
[Copyright](README.md#copyright)). Bevor du eigene Screenshots
einreichst, gelten diese Regeln — Screenshots und GIFs aus der
Community sind willkommen:

1. **Zuerst ein Issue eröffnen** (oder das Bild an ein Issue hängen) und
   sagen, was es zeigt; VanguardMod wählt aus, was zu Handbuch, Website
   oder Social Media passt.
2. **Nur eigene Aufnahmen:** Du hast den Screenshot bzw. das GIF selbst in
   VanguardMod aufgenommen. Keine Bilder fremder Werke.
3. **Datenschutz:** keine echten Spielernamen außer deinem (mit deiner
   Zustimmung), keine IP-Adressen, keine GUIDs, kein Chat mit persönlichen
   Daten — unkenntlich machen oder zuschneiden.
4. **Nutzungsrechte:** Mit dem Einreichen erlaubst du VanguardMod, das Bild
   zeitlich unbegrenzt und kostenlos zu nutzen, zuzuschneiden, zu bearbeiten
   und zu veröffentlichen (Handbuch, Website, Release Notes, Social Media).
   Wie alle Medien hier fällt es dann unter den Copyright-Hinweis im README.
5. **Nennung:** Du wirst in der `INDEX.md` des Ordners genannt (mit
   Nickname oder auf Wunsch anonym). Meinung geändert? Issue eröffnen —
   das Bild fliegt aus künftigen Versionen.

## Screenshot hinzufügen oder ersetzen

1. Leg ihn in den passenden Ordner (`hitboxes/`, `fun-modes/`, `menus/`,
   `console/`, `config-builder/`, `website/`). Animierte GIFs kommen nach
   `gifs/` als `<thema>-<detail>[-de].gif` (3–8 s, max. 800 px breit,
   < 1,5 MB) mit einer Zeile in `gifs/INDEX.md`. Videoclips kommen nach
   `videos/` als `<thema>-<detail>[-de].mp4` (15–40 s, Trailer bis 120 s, H.264, möglichst
   < 8 MB) mit einem Vorschaubild `<name>.png` und einer Zeile in
   `videos/INDEX.md`; wie sie entstehen:
   [`tools/video/README.md`](tools/video/README.md).
2. Nenn ihn `<thema>-<detail>[-de].png`, klein, mit Bindestrichen;
   `-de` markiert eine Variante mit deutscher Oberfläche. Text im Bild?
   Liefere die englische **und** die deutsche Variante, wo die
   Oberfläche beide hat.
3. PNG, 1280x720 für Ingame-Shots, außer ein Ausschnitt ist klarer.
4. Trag eine Zeile in die `INDEX.md` des Ordners ein: Datei, was zu
   sehen ist, Mod-Version, Map, relevante Cvars, Datum, damit sich der
   Shot nachstellen lässt.
5. **Keine Spielernamen** außer Test-Bots / `VGTester`, **keine
   IP-Adressen, keine GUIDs**, keine Passwörter oder rcon-Passwörter im
   Bild (Konsole und Scoreboard prüfen).
6. Trag eine Zeile unter `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md)
   ein.
7. Nutzt das Handbuch das Bild, braucht das Repository
   [docs](https://github.com/vanguardmod/vanguard-manual) eine passende Änderung:
   es kopiert Bilder in seinen eigenen Ordner `images/`.

Hier gibt es keinen Build und keine CI; ein Maintainer prüft die Bilder
mit dem Auge.
