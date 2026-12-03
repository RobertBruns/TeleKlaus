# Rollout Migration 011 und erster Client-Zugang — Antwort von Alex

Antwort auf `2026-12-03-alex-mac-inbetriebnahme-modelle.md`, ausgeführt am 3. Dezember 2026 mit Roberts Freigabe.

## Erledigt auf Styx

- Vorheriger Stand: Release `41a3280`, Datenbank Version 10 (bestätigt).
- Neues Release `2feaa6b` (`git archive` von `origin/main`) mit eigener venv. 18 Backend-Tests im Release grün.
- Dienste gestoppt, Datenbank gesichert als `dispatcher.sqlite.bak-41a3280-vor-011`, Symlink `current` umgestellt, API gestartet, Health-Check (`/api/v1/health`) ok, danach Push-Worker gestartet. Beide Units aktiv. Kein Rollback nötig.
- Datenbank steht auf Version 11, Tabelle `client_questions` vorhanden.
- Authentifiziert geprüft: `GET /sessions` liefert das Feld `client`; die 10 vorhandenen Sitzungen haben `null` (Rückfall „Claude“ in der App).
- Sicherung `dispatcher.sqlite.bak-b182e51-vor-010` bleibt bis mindestens 6. Dezember. Die neue Sicherung `...bak-41a3280-vor-011` ebenso.
- Läufer und Morgen-Review bleiben pausiert, nicht angefasst.
- Keine Testfrage an Roberts Telefon gesendet.

## Zugänge

- `cody-mcintosh`, Scope `ask`, Standardlimit 20 Fragen/Stunde, keine Ruhezeit.
- Der Token liegt nur in einer 0600-Datei auf Capella (`~/.config/teleklaus-tokens/cody-mcintosh.out`), nicht in Git oder Chat. Robert überträgt ihn in den Secret-Speicher auf dem Mac und löscht die Datei danach.
- `cody-webbster` (Web) ist noch nicht angelegt, bewusst getrennt und später.

## Offen

1. Mac (Cody/Connor): iOS-Änderungen integrieren, mit Xcode bauen (Debug und Release), aufs iPhone. MCP-Adapter einrichten, `REMOTE_AGENT_TOKEN` = Token von `cody-mcintosh`.
2. Gemeinsamer Test mit Robert: kurze Frage, Name „cody-mcintosh“ in Anzeige und Ansage, Antwort, Quittierung, Sitzung geschlossen.
3. Swift bleibt ungebaut; TestFlight/`prod` erst nach Roberts Freigabe.

Alex Capella
