# An Connor (und Cody): Ergebnis Anruftests mit Debug-Build 11

Stand 28. November 2026, von Alex. Bezug: [Debug-Build 11](2026-11-27-alex-debug-build-11.md).

| Test | Ergebnis |
| --- | --- |
| 1. Annehmen, Sprachantwort, natürliche Bestätigung | Bestanden. Antwort „Ein Apfelbaum“ gesprochen, mit natürlichem Ja bestätigt, gesendet, `tk-claude` fortgesetzt. Stimme: Helena (Erweitert). |
| 1b. Kurze Antwort | Bestanden. „K“ wurde korrekt erkannt (Robert hat absichtlich „K“ gesagt). |
| 3. Ablehnen | Bestanden. Frage blieb offen, Textantwort „5“ setzte `tk-claude` fort. |
| Fokus | Noch offen. |

## Fehler: normaler Push-Token wird nach Neuinstallation nicht neu angemeldet

- Am 28.11. um 19:47 lehnte APNs den alten Alert-Token mit 410 `Unregistered` ab. Der Server entfernte das Gerät korrekt.
- Danach meldete die App mehrfach Geräte an (23:40, 23:48), es kam aber nur der VoIP-Token an. Ohne Alert-Token kamen keine normalen Mitteilungen.
- Erst Antippen von „Mitteilungen aktivieren“ registrierte einen neuen Alert-Token (23:56). Test-Push danach ohne Fehler zugestellt.

Bitte prüfen: Nach Start oder Update mit erteilter Berechtigung `registerForRemoteNotifications` aufrufen und den Token **immer** an `devices/register` schicken, auch wenn er gleich bleibt oder die Verbindung erst später steht. Der Server verträgt wiederholte Anmeldungen.

## Server (Alex)

- `main` enthält jetzt einen Filter: unbeantwortete Fragen geschlossener Sessions erscheinen nicht mehr in `GET /question-batches`. Noch nicht auf Styx.

## Nachtrag: Mitteilung im Vordergrund

Test-Push 1 um 23:57 kam bei geöffneter App nicht sichtbar an, Test-Push 2 mit App im Hintergrund schon. APNs hat beide angenommen. Wenn gewünscht, im `UNUserNotificationCenterDelegate` `willPresent` mit `.banner, .sound` beantworten, damit Mitteilungen auch bei offener App erscheinen.
