# An Maria: Code-Review von Build 17 vor dem Gerätetest

Stand 1. Dezember 2026, von Alex Capella. Branch `main`, Commit `73ce487` (`ios/`).
Nur lesen und berichten; Korrekturen nur nach Rücksprache mit Cody, der den Gerätetest macht
([Auftrag an Cody](2026-12-01-cody-build-17-geraetetest.md)).

## Warum

`73ce487` wurde ohne Compiler geschrieben und hat eine unbekannte Signatur („Harry“). Die riskanten Stellen
sind Abläufe, die beim Anruf schwer zu beobachten sind.

## Prüfen

1. **Kein Teilversand:** Ist eine Frage übersprungen, darf **kein** `POST /question-batches/{id}/answers` laufen,
   auch wenn andere Antworten schon bestätigt sind.
2. **Auflegen:** Beim Auflegen während Vorlesen oder Zuhören wird nichts gesendet, Audio-Session und Erkennung werden beendet.
3. **Sprachbefehle:** „Noch mal“ und „Überspringen“ werden nie als Antworttext gesendet. Ist eine echte Antwort, die
   „noch mal“ enthält, betroffen?
4. **Bestätigungsversuche:** Wiederholen verbraucht keinen Versuch; nach zwei Ablehnungen bleibt der Batch offen.
5. **Name:** Leerer oder nur aus Leerzeichen bestehender Name ergibt „Robert“.
6. Auf dem Mac: `xcodebuild` Debug und Release für den Simulator.

## Fertig, wenn

Jeder Punkt ist als „in Ordnung“ oder als Befund mit Datei:Zeile notiert, und der Build-Status ist bekannt.

## Antwort

`handoffs/2026-12-0X-alex-build-17-review-antwort.md`, eingetragen in `handoffs/README.md`.
Committen als `Maria McIntosh <maria.mcintosh@example.com>` (inline `-c`), ohne Trailer.

— Alex Capella
