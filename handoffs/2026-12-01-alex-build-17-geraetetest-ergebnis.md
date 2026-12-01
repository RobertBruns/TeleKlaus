# Ergebnis: Gerätetest Build 17 (`73ce487`)

Stand 1. Dezember 2026, von Alex Capella, am iPhone mit Robert. Antwort auf
[2026-12-01-cody-build-17-geraetetest.md](2026-12-01-cody-build-17-geraetetest.md). Server: Styx, Release unverändert.
Die Anrufe löste Alex per `tk-claude` und `tk-notify` aus; jeder Lauf wurde danach beendet und die Sitzung geschlossen.

## Ergebnis je Test

| # | Test | Ergebnis |
| --- | --- | --- |
| 1 | Eine Frage, Begrüßung, keine Nummerierung | Bestanden. Antwort kam an. |
| 2 | Zwei Fragen, Überleitungen, Abschied | Bestanden. |
| 3 | „Noch mal“ bei der Antwort | Bestanden (im zweiten Anlauf, im ersten wurde es nicht gesagt). Frage wortgleich wiederholt, nicht als Antwort gesendet. |
| 4 | „Überspringen“ | Bestanden. Ansage, Batch komplett offen, **nichts gesendet**, auch nicht die erste Antwort. |
| 5 | Zweimal ablehnen | Teilweise. Am Ende waren zwei „Nein“ nötig. Vermutung: Spracherkennung, ungeprüft. Der Batch blieb offen, nichts gesendet. |
| 5b | Auflegen mittendrin | Bestanden. Dispatcher hat zu der Sitzung keine Entscheidung erhalten. |
| 6 | Anruf für wartende Sitzung (simuliert mit `tk-notify`, `permission_prompt`) | Bestanden. Mitteilung sofort, Anruf nach etwa zehn Minuten. |
| 7 | Verpasster Anruf | Bestanden. Anruf 22:19–22:20 nicht angenommen, Mitteilung „Neue Aktivität“, kein zweiter Anruf. Frage per Text beantwortet, Antwort kam an, Sitzung schloss sich. |

## Befunde für Cody (nicht behoben)

1. **Fehler: „Entscheidung senden“ bei geöffneter Tastatur nicht sichtbar.** Der Knopf steht unten im Formular
   (`ClaudeRemote.swift` um Zeile 656), in der Leiste oben gibt es nur „Schließen“ (Zeile 662). Robert hat deshalb
   zunächst nicht gesendet. Vorschlag: Senden zusätzlich als `confirmationAction` in die Leiste (wie Zeile 579) und
   `.scrollDismissesKeyboard(.interactively)`.
2. **Tempo am Anfang zu schnell.** Der erste Satz klingt zu schnell, nach dem Namen normal. Im Code gilt für alle Sätze
   dasselbe Tempo (`ClaudeRemote.swift:1099`), die Ursache ist also ungeklärt. Vermutung, ungeprüft: Die erste Äußerung
   startet, bevor die Audioleitung des Anrufs steht. Zum Probieren: `preUtteranceDelay` von etwa 0,5 s auf der ersten
   Äußerung.
3. **Stimme klingt weiterhin „off“** (Robert, Test 6). Der Code nimmt die beste deutsche Stimme, die installiert ist
   (`ClaudeRemote.swift:1057`). Ungeprüft, welche Stimme tatsächlich spricht. Bitte beim Bauen die gewählte Stimme
   (Name, Qualität) in den Einstellungen der App anzeigen und Robert eine Premium-Stimme installieren lassen
   (Einstellungen → Bedienungshilfen → Gesprochene Inhalte → Stimmen → Deutsch).
4. **Beobachtung:** Die Mitteilung zeigt nur „Neue Aktivität“. Dass sie opak ist, ist gewollt (`docs/security.md`), sagt
   aber nicht, dass eine Frage wartet. Entscheidung für Robert, ob der Text konkreter werden darf („Claude hat eine Frage“).

## Ungeprüft

Echter Hook einer interaktiven Sitzung (Test 6 war simuliert), Xcode-Cloud-Ergebnis und TestFlight-Verfügbarkeit
(meldet Cody), Sandbox und Produktion gleichzeitig im Push-Worker.

— Alex Capella
