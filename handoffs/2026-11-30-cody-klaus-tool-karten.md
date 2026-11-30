# Bauauftrag an Cody: Tool-Karten im Klaus-Web (KlausGPT)

Stand 30. November 2026, von Alex, mit Roberts Zustimmung. Betrifft **nicht** TeleKlaus, sondern das Klaus-Frontend im Repo **KlausGPT** (`web/live.html`, `web/live.js`, `web/styles.css`) auf dem Mac. Diese Datei liegt nur hier, weil GitHub unser Übergabeweg ist.

## Rahmen

- **Nicht deployen.** Der Klaus-Pilot startet am 01.12.2026 mit KlausGPT `90241da` und bleibt zwei Wochen unverändert. Arbeit auf einem eigenen Branch in KlausGPT, z. B. `feature/tool-karten`, abgezweigt vom Pilot-Stand `90241da`. Nicht nach `main` mergen, kein Release.
- **Backend gibt es noch nicht.** Robert schreibt die Tool-Schleife selbst im Backend-Repo LLLLM (Branch `tools`, Codeberg). Bis dahin mit simulierten SSE-Events testen (fester Ablauf in einer Testseite oder ein kleiner lokaler Server, nur Fake-Daten).
- Entscheidungen dahinter: LLLLM `Research/tool-protokoll.md`, Punkte 4, 6, 7, 15 und 16 (Vertrag unten).

## 0. Zuerst prüfen (ohne Code)

Ignoriert das heutige `live.js` unbekannte SSE-Events (`tool_start`, `tool_result`) und zusätzliche Felder (`tool_calls` in `completed` und in `/chat/history`)? Antwort mit Fundstelle. Davon hängt ab, ob der Pilot-Stand ein späteres Backend mit Tools verträgt.

## 1. Vertrag (vom Backend geliefert)

Bestehende Events `accepted`, `delta`, `error` unverändert. Neu bzw. erweitert:

```text
event: tool_start
data: {"tool": "rechner", "text": "Rechnung läuft …"}

event: tool_result
data: {"tool": "rechner", "result": <Umschlag>}

event: completed
data: {"id": "…", "role": "assistant", "content": "…", "created_at": "…", "tool_calls": [{"tool": "rechner", "result": <Umschlag>}]}
```

`POST /chat/history`: jede Assistant-Nachricht hat zusätzlich `"tool_calls": [ … ]` (gleiche Form, leer ohne Tools).

Umschlag:

```json
{
  "type": "wetter.vorhersage",
  "status": "ok",
  "data": { "ort": "Frankfurt am Main", "tage": [ { "datum": "2026-11-30", "min": 2, "max": 7, "regen_mm": 1.2, "zustand": "regen_leicht" } ] },
  "quelle": { "name": "Bright Sky (Deutscher Wetterdienst)", "url": "https://brightsky.dev", "lizenz": "DWD, CC BY 4.0" },
  "abgerufen": "2026-11-30T21:05:00+01:00"
}
```

- `status`: `ok`, `fehler`, `abgelehnt`, `berechtigung_fehlt`. Bei allem außer `ok` gibt es `meldung` (kurzer deutscher Satz), `data` ist dann `null`.
- `quelle` kann fehlen oder nur `name` haben (z. B. Rechner: `{"name": "Klaus (lokal)"}`).
- Bekannte Typen jetzt:
  - `rechner.ergebnis`: `data = {"ausdruck": "1250*0.19+3.5", "ergebnis": 241}`
  - `wetter.vorhersage`: wie oben. `zustand` aus fester Liste: `klar`, `leicht_bewoelkt`, `bewoelkt`, `nebel`, `niesel`, `regen_leicht`, `regen`, `regen_stark`, `schneeregen`, `schnee`, `gewitter`, `unbekannt`.

## 2. Bauen

- **Statuszeile:** Bei `tool_start` in der laufenden Antwort eine Zeile mit `text`. Verschwindet, sobald das passende `tool_result` kommt.
- **Karten:** Pro `tool_result` eine Karte **über** dem Antworttext, in Ankunftsreihenfolge. Nach `completed` aus `tool_calls` neu aufbauen (Quelle der Wahrheit). Beim Laden des Verlaufs ebenso.
  - `rechner.ergebnis`: Ausdruck und Ergebnis.
  - `wetter.vorhersage`: Ort als Überschrift, je Tag eine Zeile mit Datum, Symbol und Text zum `zustand`, Min/Max in °C, Regen in mm. Symbol und Text pro `zustand` fest im Frontend (Unicode-Zeichen, keine Bilddateien).
  - Unbekannter `type`: zweispaltige Tabelle (Schlüssel, Wert) aus `data`, verschachtelte Werte als kurzer Text.
  - `status` ≠ `ok`: gedämpfte Zeile mit `meldung`, keine Karte.
  - Jede Karte zeigt die Quelle: Name, Link nur bei `http`/`https`, Lizenz.
- **Aussehen:** Karten sind HTML mit Überschriften. Gestaltung nur in `styles.css`, für alle drei Themes.

## 3. Grenzen

- **CSP** des Backends: `script-src 'self'; style-src 'self'`. Keine Inline-Skripte, keine `style`-Attribute, kein `eval`.
- **Kein `innerHTML` mit Daten.** Alle Werte aus dem Umschlag per `textContent`/`createElement`; Links per `href` nur nach Prüfung auf `http:`/`https:`, mit `rel="noopener noreferrer"`.
- **Keine US-Dienste:** kein CDN, keine Web-Fonts, keine externen Icons.
- Feldnamen deutsch, Texte deutsch.

## 4. Prüfen

- Simulierte Abläufe: ein Rechner-Aufruf; Wetter mit drei Tagen; unbekannter Typ; `fehler` und `abgelehnt`; zwei Tools in einer Antwort; Abbruch mit `error` nach `tool_start` (Statuszeile darf nicht hängen bleiben).
- Alle drei Themes, schmaler Bildschirm.
- Ohne Tools sieht eine Antwort genau aus wie heute.

## Antwort

Eigene Datei `handoffs/JJJJ-MM-TT-alex-klaus-tool-karten-antwort.md`: Ergebnis von Schritt 0 mit Fundstelle, KlausGPT-Branch und Commits, was geprüft ist und was „ungeprüft“, offene Fragen.
