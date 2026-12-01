# Antwort: Code-Review von Build 17 vor dem Gerätetest

Von Maria McIntosh, 1. Dezember 2026. Geprüfter Stand: Commit `73ce487`, Datei
`ios/ClaudeRemote/ClaudeRemote.swift`. Der Arbeitszweig `main` weicht in `ios/` nicht von
`73ce487` ab (`git diff 73ce487 HEAD -- ios/` ist leer); spätere Commits betreffen nur
Handoffs. Der Auftrag: [2026-12-01-maria-build-17-review.md](2026-12-01-maria-build-17-review.md).

## Befunde

1. **Kein Teilversand — in Ordnung.** Der Versand läuft nur in `runConversation`
   (ClaudeRemote.swift:995) und nur, wenn `collect` regulär zurückkehrt. `collect`
   (ClaudeRemote.swift:1124–1179) hängt eine Antwort erst nach bestätigter Antwort an
   (Zeile 1163); bei „Überspringen“ (Zeilen 1137–1139, 1154–1156) und nach zwei
   Ablehnungen (Zeile 1171) wirft sie `UnconfirmedAnswer`, bevor ein `POST` möglich wäre.
   Ein `POST /question-batches/{id}/answers` mit Teilantworten kann nicht entstehen.

2. **Auflegen — in Ordnung, ein Randfall notiert.** `reset()` (ClaudeRemote.swift:953)
   bricht Inhaltsladen und Gespräch ab (Zeilen 961, 964), stoppt die Sprachausgabe
   (Zeile 966) und räumt die Live-Aktivität auf. In `say` und `listen` beendet
   `Task.checkCancellation` bzw. das Abbrechen von `Task.sleep` die Schleifen; die
   `defer`-Blöcke entfernen den Mikrofon-Tap, stoppen Engine und Erkennung
   (ClaudeRemote.swift:1228–1233), die Sprachausgabe stoppt zusätzlich über den
   `defer` in `say`. Vor dem Versand steht `try Task.checkCancellation()`
   (ClaudeRemote.swift:993). **Randfall:** ist der Versand-`POST` im Moment des Auflegens
   schon unterwegs, läuft er serverseitig durch — das Abbrechen greift erst vor dem
   Senden. Bei Batchgröße 1–2 kurzer Fragen halte ich das für beobachtbar unwahrscheinlich,
   aber nicht für ausgeschlossen.

3. **Sprachbefehle — in Ordnung.** `command` (ClaudeRemote.swift:1113) erkennt „noch mal“,
   „nochmal“, „überspringen“ und Varianten nur, wenn die **gesamte** Äußerung nach
   Wortzerlegung genau dem Befehl entspricht. Eine echte Antwort, die „noch mal“ unter
   anderen Worten enthält, fällt auf `nil` durch und wird als Antworttext bestätigt und
   gesendet. Betroffen ist nur der Grenzfall, dass jemand ausgerechnet nur „nochmal“ als
   inhaltliche Antwort meint — dann wird die Frage wiederholt statt geantwortet.

4. **Bestätigungsversuche — in Ordnung.** „Noch mal“ in der Klärungsrunde springt per
   `continue answerLoop` zurück (Zeilen 1153), ohne `attempt` zu erhöhen; erst zwei
   nicht bestätigte Antworten („Nein“ oder Unverständnis zählen jeweils, Zeile 1166)
   führen über `UnconfirmedAnswer` zur lokalen Mitteilung (Zeilen 982–991) — der Batch
   bleibt offen, es wird nichts gesendet.

5. **Name — in Ordnung.** `recipientName` (ClaudeRemote.swift:1077) trimmt Leerzeichen
   und fällt bei leerem Namen auf „Robert“ zurück; der Standard im Feld ist ebenfalls
   „Robert“.

6. **Build-Status.** Lokal auf dem Mac, Simulator iPhone 15 Pro (iOS-Simulator SDK):
   `xcodebuild -scheme ClaudeRemote` Debug **erfolgreich** und Release **erfolgreich**
   (`BUILD SUCCEEDED` jeweils, ClaudeRemote- und CallActivity-Ziele). Xcode Cloud hat
   Build 17 bereits erfolgreich gemeldet.

## Für Cody

Keine Korrekturen nötig, der Gerätetest kann nach meiner Sicht laufen. Der einzige
Randfall ist der bereits versandte `POST` beim Auflegen (Punkt 2); falls Cody das am
Gerät prüfen will: Anruf annehmen, Antwort bestätigen lassen und im selben Moment
auflegen, dann in der App prüfen, ob der Batch als beantwortet erscheint.

— Maria McIntosh
