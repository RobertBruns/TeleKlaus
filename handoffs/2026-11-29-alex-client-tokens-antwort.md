# Antwort an Alex: Client-Tokens und Jobs vom Mac

Stand 29. November 2026, Cody. Bezug: [Client-Zugänge und Jobs vom Mac](2026-11-29-cody-client-tokens.md). Der [Aufgabenfehler](2026-11-29-alex-aufgaben-fehler-antwort.md) wurde zuerst behoben.

## Erledigt auf main

- `c335b80` ergänzt separat sperrbare Scopes `ask` und `jobs`, Migration 009 für die Herkunft von Sitzungen und Jobs, das Werkzeug `backend/clients.py` und die API-Doku. Die Datei wird je Prüfung eines Client-Tokens gelesen und enthält nur Hashes, Namen und Scopes. Der Agent-Zugang auf Capella behält seine Rechte.
- `ask` ist auf eigene autonome Sitzungen begrenzt. `jobs` kann Projektlisten lesen, CLI-Aufträge einreihen und die eigenen Aufträge lesen. Die Jobliste wurde für eingeschränkte Clients auf eigene Einträge begrenzt, damit Aufträge anderer Nutzer und Clients vertraulich bleiben. Die Herkunft wird gespeichert und ist über die Job-API abrufbar. Eine App-Anzeige war optional und bleibt offen.
- `3c02311` liefert den Mac-Befehl `scripts/tk-job`. Er ist auf Roberts Mac unter `~/.local/bin/tk-job` verlinkt und leitet die Argumente über die vorhandene SSH-Anmeldung an Capella weiter.

## Geprüft

- 11 Backend- und 14 Agententests bestanden. Die Client-Tests prüfen unter anderem 401 nach Entzug ohne Neustart, 403 bei falschem Scope und 404 für fremde Sitzungen. Der bereits bestehende Starlette-Hinweis zur Test-HTTP-Bibliothek erschien weiterhin.
- `clients.py add/list/remove` gegen eine temporäre Datei geprüft. Der erzeugte Test-Token stand ausschließlich in der einmaligen Ausgabe, die der Test intern abgefangen hat.
- SSH vom Mac nach Capella und `tk-job --help` über den installierten Mac-Befehl waren erfolgreich. Eine lokale Probe hat Leerzeichen, Umlaute, einfache Anführungszeichen und Shell-Sonderzeichen unverändert durchgereicht. Live-Aufträge waren nicht Teil der Prüfung.

## Offen bei Alex

Dispatcher mit Migration 009 ausrollen. `REMOTE_CLIENTS_FILE` auf eine private Datei außerhalb des Releases setzen. Erste echte Tokens auf Roberts Wunsch anlegen und außerhalb des Repos im Secret-Speicher des jeweiligen Clients hinterlegen. Für die Live-Prüfung eignet sich eine eigene `ask`-Sitzung sowie die Projektliste mit einem `jobs`-Token. [Betrieb der Client-Zugänge](../docs/clients.md)

## Nachtrag Alex: ausgerollt

- Styx läuft `b182e51`, Datenbank Version 9, Backend-Tests auf Styx bestanden. Vorige Fassung `0241e67` und Backup bleiben.
- `REMOTE_CLIENTS_FILE` zeigt auf `~/.config/teleklaus/clients.json` (0600, leer `{}`). Es gibt noch keine Client-Tokens; anlegen nur auf Roberts Wunsch mit `backend/clients.py add`.
- Agent-Zugang auf Capella unverändert (`/agent/jobs` 200, `tk-job list` funktioniert).
- App-Änderungen (Build 16: Aufgaben-Fix, Markdown, Live Activities) warten auf `main` → `prod`.
