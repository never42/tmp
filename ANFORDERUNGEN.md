# Geschenk-App: „Rate, was du bekommst!" (Streamlit)

## 1. Ziel & Kontext

Ich schenke einer Person einen **Paar-Tanzkurs**. Dem Geschenk liegt eine Karte mit einem **gedruckten QR-Code** bei, der auf diese gehostete Streamlit-App verweist.
Die App führt die beschenkte Person durch eine kurze, **lustige und interaktive Experience**. Sie soll zuerst **erraten**, was sie geschenkt bekommt. Der Reveal erfolgt erst am Ende. Danach sieht sie **Kacheln mit Paar-Tanzkursen in Münster** und kann sich einen aussuchen.

**Wichtig:** Das Geschenk darf bis zum Reveal nicht verraten werden. Das gilt auch für Seitentitel, URL-Parameter, Dateinamen und den Browser-Tab (neutraler Titel, z. B. „Eine Überraschung für dich 🎁").

## 2. Zielgruppe & Rahmenbedingungen

- Nutzer: **eine** beschenkte Person, die die App einmalig auf dem **Smartphone** öffnet (QR-Scan). Mobile-first, Desktop muss ebenfalls funktionieren.
- Sprache: **Deutsch**, Anrede **„du"**, Ton: warmherzig, albern, selbstironisch. Kein Sarkasmus auf Kosten der Person.
- Kein Login, keine Datenbank, keine Tracking-/Analytics-Dienste, keine personenbezogenen Daten.
- Dauer der Experience: **ca. 3–5 Minuten**.
- Platzhalter für Personalisierung (in `config.py` oder `config.yaml`, nicht im Code verstreut): `RECIPIENT_NAME`, `SENDER_NAME`, `PERSONAL_MESSAGE`.

## 3. Ablauf der Experience (Story-Flow)

Die App ist ein **linearer Schritt-Flow** mit `st.session_state["step"]`. Ein „Weiter"-Button wechselt zum nächsten Schritt. Ein Reload darf nicht abstürzen und startet bei Schritt 0.

| # | Schritt | Inhalt / Interaktion |
|---|---------|----------------------|
| 0 | **Intro** | Begrüßung mit Namen, Teaser („Jemand hat sich etwas für dich ausgedacht …"), großer Start-Button. |
| 1 | **Warm-up-Quiz** | 3–4 Multiple-Choice-Fragen mit **bewusst harmlosen, falsch lenkenden Hinweisen** (z. B. „Es ist nichts zum Essen", „Du brauchst bequeme Schuhe", „Man braucht dafür zu zweit Koordination"). Jede Antwort gibt lustiges Feedback (Meme/GIF + Spruch). Es gibt keine „falschen" Antworten, der Fortschritt geht immer weiter. |
| 2 | **Hinweise-Eskalation** | Hinweise werden **schrittweise konkreter** (z. B. Rhythmus → Musik → Bewegung → zu zweit). Pro Hinweis ein Reveal-Element (`st.expander`, `st.progress` o. Ä.). |
| 3 | **Rate-Runde** | Freitext-Eingabe „Was glaubst du, bekommst du?". Die Eingabe wird **tolerant** ausgewertet (Groß-/Kleinschreibung, Umlaute, Stichwörter wie *tanz, tanzen, tanzkurs, salsa, walzer, …*). Bei falscher Eingabe gibt es einen lustigen Hinweis und es sind beliebig viele Versuche möglich. Ein Button „Ich gebe auf" führt direkt zum Reveal. |
| 4 | **Reveal** | Großes Finale: Konfetti (`st.balloons()` oder `st.snow()`), Text „Du bekommst einen **Paar-Tanzkurs**! 💃🕺", Tanz-Meme, persönliche Nachricht. |
| 5 | **Kurs-Kacheln** | Auswahl an Paar-Tanzkursen in Münster (siehe Abschnitt 5). |

Mindestens **zwei Mini-Interaktionen** außer Quiz und Freitext (Ideen: „Tanz-Level-Meter" per Slider, „Welcher Tanz-Typ bist du?", Mini-Rhythmus-Spiel mit Buttons, Emoji-Wahl). Bitte kreativ sein, aber den Flow nicht überladen.

## 4. Memes & Medien (Urheberrecht beachten)

Gewünschte Motive: **tanzende Minions** und **Pengu** (blauer und rosa Pinguin). Gemeint sind Tanz- und Party-Szenen.

- **Keine Meme-Dateien ins Repo kopieren** und keine Bilder ungeprüft von beliebigen Webseiten einbetten.
- Erlaubte Wege, in dieser Reihenfolge:
  1. **GIPHY-/Tenor-Embeds oder -Links** (offizielle Embed-URLs). Die URLs stehen zentral in `assets/media.py` bzw. `media.yaml` als Liste mit `key`, `url`, `alt`, `used_in_step`.
  2. Falls ein Embed nicht lädt: **Fallback** auf Emojis und ASCII-Art (💃🕺🐧🍌), damit die App nie ein kaputtes Bild zeigt.
- Alle Medien brauchen einen **`alt`-Text**. Pro Schritt maximal 1–2 Medien, damit die Ladezeit mobil niedrig bleibt.
- Ich (Auftraggeber) kann die URLs später austauschen. Der Agent soll deshalb **geprüfte Platzhalter-URLs** eintragen und in der Übergabe-Notiz markieren, welche ich kontrollieren muss.

## 5. Kurs-Kacheln (Abschluss-Seite)

- Mindestens **4, ideal 6** **Paar-Tanzkurse bzw. Tanzschulen in Münster** (Anfängerkurse für Paare, z. B. Gesellschaftstanz, Salsa, Discofox, Swing/Rock'n'Roll, Tango, Hochzeitstanz).
- **Layout:** Raster aus Kacheln (`st.columns`, 3 Spalten Desktop, 1 Spalte mobil; `st.container(border=True)` und/oder CSS via `st.markdown(..., unsafe_allow_html=True)`).
- **Pro Kachel:** Name der Schule/des Kurses, Tanzstil, Kurzbeschreibung (1–2 Sätze), Format (z. B. „Anfänger-Paarkurs"), optional Preis und Termin, Emoji oder Icon, Button **„Zum Kurs →"** (`st.link_button`) mit Link in neuem Tab.
- **Datenquelle:** Die Kurse stehen **nicht im UI-Code**, sondern in `data/courses.yaml` (oder `.json`) mit den Feldern `name`, `style`, `description`, `url`, `price` (optional), `address` (optional), `source_checked_on` (Datum).
- **Recherche-Pflicht:** Der Agent recherchiert die Kurse **per Websuche** und verwendet nur **real existierende Anbieter in Münster**. Jede URL wird aufgerufen und auf **HTTP 200** und thematische Passung geprüft. Preise, Termine und Details werden **nicht erfunden**. Ist etwas unklar, bleibt das Feld leer.
- Hinweis unter den Kacheln: „Angaben ohne Gewähr – bitte direkt beim Anbieter prüfen."
- Optional: kleine Filter-Chips nach Tanzstil (nur wenn der Aufwand gering bleibt).

## 6. Technische Vorgaben

- **Python ≥ 3.10**, **Streamlit** (aktuelle stabile Version, in `requirements.txt` fixiert). Weitere Abhängigkeiten nur, wenn nötig (z. B. `pyyaml`).
- Projektstruktur:
  ```
  app.py                # Einstieg, Routing über step
  config.yaml           # Name, Nachrichten, Schalter
  data/courses.yaml     # Kursdaten
  media.yaml            # Meme-/GIF-Quellen
  content/steps/        # optional: ein Modul pro Schritt
  tests/                # pytest
  requirements.txt
  README.md             # Start, Konfiguration, Deployment
  .streamlit/config.toml  # Theme (fröhlich, kontrastreich)
  ```
- **State:** ausschließlich `st.session_state`. Texte und Inhalte getrennt von der Logik, damit ich sie ohne Code-Kenntnisse ändern kann.
- **Design:** Eigenes Theme in `.streamlit/config.toml`, große Touch-Targets, gut lesbar, Streamlit-Standard-Menü und -Footer per CSS ausblenden (Geschenk-Look). Zentrierte, schmale Spalte (`layout="centered"`).
- **Barrierefreiheit:** ausreichender Farbkontrast, `alt`-Texte, keine Information nur über Farbe, kein Auto-Play-Ton. Wenn Audio genutzt wird, nur per Klick.
- **Performance:** Keine schweren Abhängigkeiten, Medien lazy pro Schritt laden, `st.cache_data` für das Laden von YAML.
- **Robustheit:** Fehlende/ungültige Config oder Kurslinks dürfen die App nicht crashen (verständliche Fallback-Anzeige).
- **Hosting:** Ziel ist **Streamlit Community Cloud** (alternativ Docker). Die App muss mit `streamlit run app.py` lokal starten und ohne Secrets laufen. Eine kurze Deployment-Anleitung kommt in die README.
- **QR-Code:** Zusätzlich ein Skript `tools/make_qr.py` (Lib `qrcode`), das aus einer URL ein **druckfertiges PNG/SVG** erzeugt (hohe Fehlerkorrektur Level `H`, ausreichend Quiet Zone, mindestens 300×300 px, besser SVG).

## 7. Qualitätskriterien / Akzeptanz

Die Aufgabe ist erledigt, wenn:

1. `pip install -r requirements.txt` und `streamlit run app.py` laufen fehlerfrei.
2. Der komplette Flow Schritt 0 → 5 lässt sich durchklicken, auch auf **Mobile-Viewport (~390 px Breite)**. Der Agent prüft das, z. B. per Playwright-Screenshot.
3. Vor dem Reveal (Schritt 0–3) kommt **nirgends** das Wort „Tanz"/„Tanzkurs" in sichtbaren Texten, Titeln oder Hinweisen vor, außer in der Eingabe der Person. Die Erkennungs-Stichwörter selbst stehen nur im Code und nie in der UI. Ein Test prüft das.
4. Die Rate-Logik hat **pytest-Tests** (korrekt, falsch, Groß-/Kleinschreibung, Umlaute, leere Eingabe, Aufgeben).
5. Alle Kachel-Links sind **geprüft und erreichbar**. Das Prüfdatum steht in `courses.yaml`.
6. Kein Meme-Asset liegt im Repo. Alle Medien kommen aus `media.yaml` und haben Fallback und `alt`.
7. Die App enthält keine Secrets, keine Tracker und keine personenbezogenen Daten.
8. Die README beschreibt: Konfiguration (Name/Nachricht), Kurse und Medien austauschen, Deployment, QR-Code erzeugen.

## 8. Vorgehen für den Agenten

1. Zuerst einen **kurzen Plan** und eine **Rückfrage-Liste** ausgeben (siehe Abschnitt 9). Offene Punkte nicht blockieren, sondern mit dem genannten Default weiterarbeiten.
2. Gerüst und Flow mit Platzhalter-Inhalten bauen, dann Inhalte, Memes und Kurse ergänzen und danach das Styling verfeinern.
3. Kursrecherche per Web, Links verifizieren, Ergebnisse in `courses.yaml` speichern.
4. Tests schreiben und ausführen, App lokal starten, Mobile-Ansicht prüfen.
5. Abschluss-Notiz: was gebaut wurde, welche Annahmen getroffen wurden, welche Medien-URLs ich kontrollieren soll, wie man deployt.

Nicht tun: Features außerhalb dieses Umfangs (Login, Datenbank, Tracking, Zahlungen, Buchungsfunktion), erfundene Kursdaten, kopierte Meme-Dateien.

## 9. Offene Punkte (mit Default, falls keine Antwort)

| Frage | Default |
|-------|---------|
| Name der beschenkten Person / Absender? | Platzhalter `RECIPIENT_NAME` / `SENDER_NAME` in der Config |
| Persönliche Schlussnachricht? | Kurzer Platzhaltertext, den ich ersetze |
| Bevorzugte Tanzstile oder Vorkenntnisse? | Gemischt, Anfängerkurse |
| Stadtteil/Radius in Münster? | Gesamtes Stadtgebiet |
| Ist das Budget/ein bestimmter Kurs bereits gebucht? | Nein, die Kacheln sind nur Inspiration |
| Hosting-Ziel? | Streamlit Community Cloud |
| Soll Musik/Ton vorkommen? | Nein |
