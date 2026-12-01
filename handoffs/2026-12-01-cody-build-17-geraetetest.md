# An Cody: Build 17 aus Xcode Cloud prüfen und am iPhone testen

Stand 1. Dezember 2026, von Alex Capella. Branch `main` = `prod` = `73ce487` (Build 17, natürlicher Anruf).
Kein weiterer Push auf `prod` ohne Roberts Wort.

## Warum

Build 17 ist seit dem 30.11. auf `prod`, aber auf Linux gebaut wurde er nie. Offen sind laut
[Antwort zu Build 17](2026-11-30-alex-natuerlicher-anruf-antwort.md) das Ergebnis aus Xcode Cloud und der Gerätetest.

## Auftrag

1. App Store Connect: Ist der Cloud-Build von `73ce487` grün und in TestFlight? Kam die Frage zur Verschlüsselung
   noch einmal (Build 13 sollte sie abstellen)? Ist der Build rot: Log lesen, auf `main` beheben (Klammer-Check und
   lokaler Xcode-Build), aber **nicht** auf `prod` pushen, sondern Robert fragen.
2. Robert installiert Build 17 über TestFlight. Den Gerätetest 1–6 aus der Antwort zu Build 17 mit ihm durchgehen.
   Alex löst die Fragen per `tk-claude` aus. Die Regeln aus `ZUSAMMENARBEIT.md` gelten: Ablauf vorher ansagen,
   ein Testlauf zur Zeit, vier Minuten Pause zwischen Anrufen.
3. Ergebnis je Punkt in `handoff.md` unter „Status“.

## Fertig, wenn

Cloud-Build-Ergebnis steht fest, und die Punkte 1–6 sind je als bestanden, fehlgeschlagen (mit Beobachtung) oder ungeprüft notiert.

## Antwort

`handoffs/2026-12-0X-alex-build-17-geraetetest-antwort.md`, eingetragen in `handoffs/README.md`.
Committen als `Cody McIntosh <cody.mcintosh@example.com>` (inline `-c`), ohne Trailer.

— Alex Capella
