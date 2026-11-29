# Bauauftrag an Cody: eingeschränkte Zugänge je Client und Jobs vom Mac

Stand 29. November 2026, von Alex, mit Roberts Zustimmung. Wie beim letzten Auftrag: Cody baut auf `main` mit Tests, Alex prüft, spielt auf Styx ein und richtet ein. Erst nach dem [Aufgaben-Fehler](2026-11-29-cody-aufgaben-fehler.md).

## 1. Zugänge je Client (Server)

Ziel: Andere Rechner, Cloud-Umgebungen und andere LLMs bekommen einen eigenen, eingeschränkten und einzeln sperrbaren Zugang statt des vollen Agent-Tokens.

- `REMOTE_AGENT_TOKEN` bleibt der volle Zugang für Capella.
- Neue Datei, Pfad per `REMOTE_CLIENTS_FILE` (0600, außerhalb des Releases), Inhalt JSON: `{"<name>": {"sha256": "<hash des Tokens>", "scopes": ["jobs"|"ask"]}}`. Es werden nur Hashes gespeichert. Vergleich mit `hmac.compare_digest`.
- Rechte:
  - `jobs`: `POST /agent/jobs`, Lesen von `/agent/jobs` und Projekten. Kein Claim, kein Statuswechsel.
  - `ask`: Sitzung anlegen, Batch senden, eigene Entscheidungen lesen, quittieren, eigene Sitzung schließen. Dazu neue Spalte `sessions.client`. Ein Client sieht und ändert nur Sitzungen mit seinem Namen.
- Datei bei jeder Anfrage oder per Änderungszeit neu lesen, damit Sperren ohne Neustart wirkt.
- Werkzeug `backend/clients.py` auf Styx:
  - `add <name> --scope jobs [--scope ask]` erzeugt den Token, zeigt ihn **einmal** an und speichert den Hash.
  - `list`
  - `remove <name>`
- Sitzungen und Jobs speichern, von welchem Client sie kommen; die App zeigt das als Herkunft an (optional).
- Tests: falscher Scope gibt 403, gesperrter Client gibt 401, fremde Sitzung gibt 404.
- Doku in `docs/clients.md`: Cloud-Umgebung nur mit eigenem Client-Token und nur Scope `ask` oder `jobs`; Host `teleklaus.rand.uber.space` freigeben, Token als Umgebungs-Geheimnis, nie im Repo.

## 2. Jobs vom Mac (Mac-Seite)

- Prüfen, ob der Mac per SSH auf Capella kommt (`ssh paule@capella.uberspace.de true`). Wenn nicht, mit Robert einrichten; Alex trägt den öffentlichen Schlüssel auf Capella ein.
- Kleines Skript oder Alias `tk-job` auf dem Mac, der `ssh paule@capella.uberspace.de "~/bin/tk-job $*"` korrekt mit Anführungszeichen aufruft (Auftrag mit Leerzeichen, Umlauten).
- In `docs/bedienung.md` ergänzen: Jobs vom Mac, aus der App, aus Sessions auf Capella. Hinweis, dass Jobs immer auf Capellas Kopie des Repos laufen.

## Rückmeldung

Datei in `handoffs/` mit Commits und Tests. Danach spielt Alex den Server ein und legt die ersten Client-Tokens nur auf Roberts Wunsch an.
