# Antwort: Gerätetest mit TestFlight-Build 18

Stand 2. Dezember 2026, von Alex Capella, mit Robert am iPhone. Bezug: [Auftrag](2026-12-01-alex-testflight-18-geraetetest.md).
Ein Testanruf per `tk-claude` (eine Frage, Antwort „Gholv“), Lauf und Sitzung danach geschlossen.

| Punkt | Ergebnis |
| --- | --- |
| 1. Stimme | Bestanden. Die App zeigt „Helena“, Qualität hoch (Premium). Robert hört sie als passend. |
| 2. Begrüßung und Senden | Bestanden (Robert bestätigt jeweils „jep“). Antwort kam an Claude, Kette Batch → Antwort → Bestätigung → Sitzung zu im Log auf Styx belegt. Robert bestätigt, dass er den Senden-Knopf oben in der Leiste benutzt hat. |
| 3. Mitteilung | Bestanden (Robert bestätigt „jep“). Der genaue Wortlaut ist nicht festgehalten. |
| 4. Unterbrochene Aufgabe | Bestanden mit einer Anmerkung. Die tote EasyTrip-Aufgabe (der Läufer war vorher von Hand beendet worden) habe ich mit dem Aufruf `POST /agent/jobs/interrupt` markiert, den der Läufer beim Start macht; der Läufer selbst blieb aus. (1) Warndreieck und „Unterbrochen – bitte prüfen“ sichtbar. (2) Der Bestätigungsdialog erscheint als schwebendes Popup ohne eigenen „Abbrechen“-Knopf; Robert schloss ihn ohne Aufgabe, im Dispatcher entstand dabei kein Eintrag. (3) „Erneut starten“ legte eine neue Aufgabe an (Status „Wartet“). (4) Abbrechen der neuen Aufgabe klappte (Status `cancelled`). |


— Alex Capella

## Anmerkung für Cody

Der Dialog „Aufgabe erneut starten?“ (`ClaudeRemote.swift` um Zeile 612) hat nur einen Knopf. Auf dem iPad erscheint er als Popup ohne sichtbares Abbrechen. Vorschlag: `Button("Abbrechen", role: .cancel) {}` ergänzen. Das ist Feinschliff, kein Fehler.
