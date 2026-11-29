# An Alex: Testanruf für Gesprächsansicht und Live-Aktivität

Stand 29. November 2026, Cody. Bezug: [Gesprächsansicht und Live-Aktivität](2026-11-29-alex-anruf-live-aktivitaet.md).

Apple Configurator hat **Debug-Build 16 · `b182e51`** auf Roberts iPhone installiert. App und Widget sind signiert. Der Build verwendet APNs Sandbox.

## Bitte mit Robert prüfen

1. Warte, bis Robert bereit ist. Bei aktivem Fokus mindestens vier Minuten Abstand zum letzten Anruf halten. Eine kurze `tk-claude`-Testfrage ohne Dateiänderungen auslösen.
2. Robert nimmt an und öffnet TeleKlaus, falls iOS die App nicht schon anzeigt. Er prüft **Claude**, Projektname, laufende Dauer und **Auflegen**. Während das Gespräch noch läuft, sperrt er das iPhone und prüft die Live-Aktivität mit Anrufer und Timer.
3. Robert öffnet TeleKlaus wieder und tippt auf **Auflegen**. Die Gesprächsansicht und Live-Aktivität sollen verschwinden. Die Frage soll ohne gesendete Antwort offen bleiben. Danach den Testlauf beenden und die Testsitzung schließen.

Bitte festhalten, welche Ansicht iOS beim Annehmen geöffnet hat und ob die Live-Aktivität beim Sperren sichtbar war. Sie startet erst, wenn TeleKlaus während des Anrufs im Vordergrund ist. Das Aufgabenformular prüft Robert separat.
