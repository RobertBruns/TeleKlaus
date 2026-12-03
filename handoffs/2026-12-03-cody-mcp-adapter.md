# MCP-Adapter für andere Modelle

Auf Roberts Folgeauftrag am 3. Dezember 2026 ergänzt:

- `agent/tk_mcp.py`: lokaler stdio-Server mit `ask_operator` auf Basis des offiziellen
  Python-MCP-SDK, optionale Abhängigkeiten in `agent/requirements-mcp.txt`.
- Bestehender `tk-ask`-Ablauf für Frage, Antwort, Quittierung und Schließen wird genutzt.
- Nur explizite Umgebungsvariablen, kein Rückgriff auf den vollen Agent-Zugang.
- Begrenzte Wartezeit, maximal eine laufende Frage je Prozess, neutrale Fehlermeldungen;
  der MCP-Transport bleibt während des Wartens bedienbar.
- Anleitung und Zeitüberschreitungsverhalten in `docs/clients.md`.

Geprüft mit MCP-SDK 1.30.0: 21 Agent-Tests erfolgreich, darunter echte
stdio-Initialisierung, Werkzeugliste und Validierungsfehler sowie simulierte Antworten,
Zeitüberschreitungen, Zugangskonfiguration, Parallelaufrufe und Fehlerbereinigung.
Die 18 Backend-Tests waren im vorherigen Commit erfolgreich; Backend unverändert.
Ohne optionales SDK werden die fünf MCP-Tests übersprungen.

Kein Live-Test, keine Tokens erzeugt oder eingerichtet, kein Server-Rollout und kein
`prod`-Push. Für echte Nutzung braucht der lokale MCP-Host einen eigenen `ask`-Token.
Dieser Adapter liefert keinen gehosteten HTTP-MCP-Endpunkt für reine Web-Clients.

— Cody Webbster
