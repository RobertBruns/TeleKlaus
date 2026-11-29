# Rollout: TeleKlaus im Alltag

Stand 29. November 2026, 13:00, von Alex. Bezug: [Antwort Cody](2026-11-29-alex-bauauftrag-alltag-antwort.md).

- Styx läuft `0241e67`, Datenbank Version 8. Backend 8 und Agent 14 Tests bestanden, auch auf Styx. Vorige Fassung `f600107` und Backup bleiben für den Rückweg.
- Capella:
  - `~/bin/tk-job` und `~/bin/tk-ask` verlinkt.
  - Hooks `UserPromptSubmit` und `PostToolUse` (async, `tk-notify`) ergänzt.
  - Cron: `tk-job run` alle 5 Minuten und Morgen-Review werktags 7:40 Uhr (Europe/Berlin).
  - Der Läufer läuft und hat 32 Projekte gemeldet.
- Offen, mit Robert:
  - App-Build mit Aufgabenansicht über `prod` (Roberts Freigabe).
  - Danach Eskalation, Lesejob aus der App, CLI-Job und `tk-ask` je einmal end-to-end.
