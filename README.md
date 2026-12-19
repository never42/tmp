# Geschenk-App: „Rate, was du bekommst!"

Streamlit-App für eine Geschenk-Überraschung. Die beschenkte Person scannt einen QR-Code, löst ein kleines Quiz, sammelt Hinweise, rät und sieht am Ende das Geschenk samt passenden Angeboten in Münster. Die ursprüngliche Aufgabenbeschreibung steht in [ANFORDERUNGEN.md](ANFORDERUNGEN.md).

> Vor dem Reveal darf nichts verraten werden: Seitentitel, Dateinamen, Texte und Medien-Beschreibungen sind neutral. Das prüft ein Test.

## Start (lokal)

Python ≥ 3.10 wird benötigt.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Die App läuft ohne Secrets und ohne Datenbank unter http://localhost:8501.

## Projektstruktur

```
app.py                  Einstieg, Routing über st.session_state["step"]
config.yaml             Name, alle Texte, Schalter
media.yaml              Meme-/GIF-Quellen (nur externe Links)
data/courses.yaml       Kursdaten für die Kacheln
content/steps/          ein Modul pro Schritt (0 Intro … 5 Kacheln)
gift/                   Logik (Rate-Auswertung, Flow, Laden der YAML-Dateien, Medien)
tools/make_qr.py        QR-Code erzeugen
tools/check_links.py    alle Kurs- und Medien-Links auf HTTP 200 prüfen
tests/                  pytest
.streamlit/config.toml  Theme
```

## Konfiguration (ohne Code-Kenntnisse)

Alles Persönliche steht oben in [config.yaml](config.yaml):

| Schlüssel | Bedeutung |
|-----------|-----------|
| `RECIPIENT_NAME` | Name der beschenkten Person (wird im Intro verwendet) |
| `SENDER_NAME` | dein Name (wird in Texten als Platzhalter verwendet) |
| `features.show_media` | `false` zeigt überall Emojis statt GIFs |
| `features.snow` | Schneeflocken beim Reveal an/aus |
| `features.balloons` | Ballons beim Reveal an/aus |

Alle anderen Texte (Quiz, Hinweise, Rate-Antworten, Reveal) stehen darunter im Abschnitt `texts`. Platzhalter: `{RECIPIENT_NAME}`, `{SENDER_NAME}`.

**Wichtig:** In den Abschnitten `intro`, `quiz`, `hints` und `guess` darf das Geschenk nicht vorkommen (keine Wörter mit „Tanz“, „Kurs“ usw.). `pytest` meldet es, falls doch.

## Kurse austauschen

Die Kacheln stammen aus [data/courses.yaml](data/courses.yaml). Pro Eintrag:

```yaml
- name: "Name der Schule / des Kurses"
  style: "Discofox"            # steuert die Filter-Chips
  description: "1–2 Sätze"
  url: "https://…"
  format: "Anfängerkurs, 4 × 50 Minuten"   # optional
  price: "90 € pro Person"                 # optional, nur eintragen, wenn belegt
  date: "Start: 20.01.2027"                # optional
  address: "Straße, PLZ Münster"           # optional
  emoji: "🕺"                              # optional
  source_checked_on: 2026-12-14            # Prüfdatum
```

Leere Felder werden nicht angezeigt. Nach Änderungen die Links prüfen:

```powershell
python tools/check_links.py
```

## Medien austauschen

Es liegen **keine** Meme-Dateien im Repo. [media.yaml](media.yaml) enthält nur Links (aktuell GIPHY). Pro Eintrag: `key`, `url`, `alt` (Pflicht), `used_in_step`, `fallback` (Emoji, wenn das Bild nicht lädt). Einfach die `url` ersetzen; in `config.yaml` wird über den `key` darauf verwiesen. Bis Schritt 3 darf der `alt`-Text das Geschenk nicht verraten.

## Tests

```powershell
pip install -r requirements-dev.txt
pytest
```

Getestet werden die Rate-Logik (richtig, falsch, Groß-/Kleinschreibung, Umlaute, leer, Aufgeben), der komplette Flow (Streamlit `AppTest`), keine Spoiler vor dem Reveal, gültige Medien/Kurse und fehlerhafte Config-Dateien.

## Deployment (Streamlit Community Cloud)

1. Projekt in ein GitHub-Repository pushen (`.venv` nicht mit einchecken).
2. Auf [share.streamlit.io](https://share.streamlit.io) mit GitHub anmelden → **Create app**.
3. Repository und Branch wählen, als Main file path `app.py` eintragen.
4. Python ≥ 3.10 wählen, **Deploy** klicken. Secrets sind nicht nötig.
5. Die Adresse sollte **keinen Hinweis auf das Geschenk** enthalten (z. B. `ueberraschung-fuer-dich.streamlit.app`). Das lässt sich in den App-Settings ändern.

Alternativ per Docker: `pip install -r requirements.txt` und `streamlit run app.py --server.port 8501 --server.address 0.0.0.0`.

## QR-Code erzeugen

```powershell
pip install -r requirements-dev.txt
python tools/make_qr.py https://deine-app.streamlit.app                     # qr.svg (empfohlen für den Druck)
python tools/make_qr.py https://deine-app.streamlit.app --format png --out karte.png
```

Fehlerkorrektur Level H, 4 Module Quiet Zone, PNG mindestens 300 × 300 px. Vor dem Druck mit dem Smartphone testen.
