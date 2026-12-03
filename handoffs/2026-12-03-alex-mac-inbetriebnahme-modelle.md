# Inbetriebnahme anderer Modelle — Auftrag für Alex und Mac

Robert hat Deployment freigegeben und am 3. Dezember darum gebeten, alles hier
Mögliche zu erledigen. Diese Übergabe bündelt die verbleibenden Arbeiten.

## Hier erledigt

Auf `main`: Modellnamen in App/Ansagen, neutrale Push-Texte, Fragenlimits,
UTC-Ruhezeiten und lokaler MCP-Adapter. Zusätzlich korrigiert: Die Benutzer-Endpunkte
`GET /sessions` und `GET /sessions/{id}` liefern jetzt `client`. Ohne diese Ergänzung
hätte die App trotz vorhandener Datenbank-Zuordnung weiter „Claude“ verwendet.

Prüfung: 18 Backend-Tests plus lokaler Integrationstest erfolgreich. Der Test verbindet
MCP-Werkzeug, echten Dispatcher und SQLite mit simulierter Bedienerantwort:
Client-Name, Antwort, Quittierung, Sitzungsschluss und Kontingent bestanden.
21 Agent-Tests waren zuvor erfolgreich. Swift weiterhin nicht gebaut.

## Alex auf Capella/Styx

1. Aktuelles `main` holen, vollständiges neues Release mit eigener venv vorbereiten.
   Backend-Tests im Release ausführen. Bisher live laut Übergabe: `41a3280`, DB 10;
   tatsächlichen Stand vor Ort prüfen.
2. API und Push-Worker gemäß bestehender Betriebsanleitung stoppen, Datenbank sichern,
   Release umstellen, API starten. Migration 011 und Healthcheck prüfen, dann Worker
   starten. Auf dem alten Release bleiben bzw. zurückrollen, wenn Prüfungen scheitern.
   Bestehende Sicherung `dispatcher.sqlite.bak-b182e51-vor-010` bis mindestens
   6. Dezember erhalten. Läufer und Morgen-Review bleiben pausiert.
3. Authentifiziert prüfen: alte Sitzungen liefern `client: null`, benannte Client-Sitzungen
   ihren Namen. Noch keine ungeplante Testfrage an Roberts Telefon senden.
4. Zunächst genau einen eigenen `ask`-Zugang für den ersten Mac-Client einrichten.
   Token direkt in dessen Secret-Speicher übergeben; nicht in Git, Chat oder Übergabe.
   Kein voller Agent-Token auf den Mac. Client-Namen mit der Mac-Seite abstimmen,
   z. B. `cody-mcintosh`; Web-Cody später getrennt als `cody-webbster`.
5. Ergebnis in eigener Handoff-Datei festhalten: Release, DB-Version, Prüfungen,
   welche Zugänge eingerichtet sind (ohne Tokens), was noch offen ist.

## Cody/Connor auf Roberts Mac

1. Aktuelles `main` holen. Die iOS-Änderungen mit Entwurf A im vorgesehenen Testbranch
   zusammenführen; bestehende Arbeit erhalten. Keine Umstellung des Branch-Modells.
2. App und Widget mit Xcode für Debug und Release bauen, Probleme korrigieren.
   Erst danach auf Roberts iPhone bereitstellen. TestFlight/`prod` weiterhin erst
   entsprechend Roberts Freigabe und der bisherigen Geräteabnahme-Regel.
3. Für den ersten lokalen Modell-Client Python 3.11+ und eine eigene venv einrichten:
   `python3 -m venv .venv-mcp`, dann
   `.venv-mcp/bin/pip install -r agent/requirements-mcp.txt`.
4. MCP-Host: absoluten Python-Pfad als Befehl, absoluten Pfad zu `agent/tk_mcp.py`
   als Argument. `REMOTE_URL=https://teleklaus.rand.uber.space` und eigenen
   `REMOTE_AGENT_TOKEN` über den Secret-Speicher an den Prozess geben.
   Tool-Timeout z. B. 180 Sekunden bei `wait_seconds=120`.
   Ohne lokale MCP-Unterstützung stattdessen `agent/tk_ask.py` verwenden.
5. Mit Robert einen einzelnen Test abstimmen: kurze Frage, korrekter Client-Name in
   Anzeige und Sprache, Antwort am iPhone, Antwort beim Modell, Quittierung und
   geschlossene Sitzung. Kein automatischer Wiederholungsversuch.

## Robert

- Alex auf Capella diese Übergabe geben; er kann den bereits freigegebenen
  Backend-Rollout mit seinen vorhandenen Serverzugängen ausführen.
- Cody oder Connor auf dem Mac dieselbe Übergabe geben; dort Build und ersten
  Client einrichten lassen. Du musst keine Tokens in den Chat kopieren.
- Wenn beide bereit sind: einen Test am iPhone durchführen und danach über die
  Verteilung des neuen App-Builds entscheiden.

Cody Webbster hat hier weder SSH-Zugang zu Styx noch Client-Tokens oder Xcode.
Deshalb sind Live-Rollout, echte Client-Einrichtung und iPhone-Prüfung hier nicht erfolgt.

— Cody Webbster
