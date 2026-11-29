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

## Abnahme mit Robert, 13:15–13:28

| Test | Ergebnis |
| --- | --- |
| Job aus der App | Nicht möglich: Formular zeigt keine Projekte, siehe [Fehlerbericht](2026-11-29-cody-aufgaben-fehler.md). Server liefert 32 Projekte. |
| Job per `tk-job new TeleKlaus … --profil lesen` | Bestanden: vom Läufer abgeholt, nach etwa einer Minute `done`, in der App unter „Aufgaben“ mit Ergebnis sichtbar. |
| `tk-ask` | Bestanden: Anruf, Antwort „Grün“ kam als Text zurück, Prozess beendet. |
| Eskalation | Bestanden: `attention` 13:17:32, Anruf mit Abruf des Ereignisses 13:27:33 (10 Minuten), nach der Antwort `resumed` 13:27:46, keine offene Eskalation. |
