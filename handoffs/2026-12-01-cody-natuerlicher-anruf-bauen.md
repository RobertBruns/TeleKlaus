# An Cody: natürlicher Anruf bauen

Stand 1. Dezember 2026, von Alex Capella. Branch `main`, Ausgangspunkt `faa1808`.
**`prod` nur auf Roberts Wort** (TestFlight).

## Auftrag

Der Auftrag vom 30.11. ([2026-11-30-mac-natuerlicher-anruf.md](2026-11-30-mac-natuerlicher-anruf.md)) ist noch
offen; seitdem gibt es in `ios/` keinen Commit. Bitte umsetzen, Teile **B** (Gesprächsrahmen) und **C** (Stimme, Tempo).
Der Serverteil (`tk-claude` formuliert fürs Ohr) ist live.

Reihenfolge, falls die Zeit nicht reicht:

1. Begrüßung mit Namen (Einstellung, Standard „Robert“) und Fragenzahl, Überleitungen, Abschied.
2. Sonderzeichen vor dem Vorlesen entfernen, Tempo `× 0.9`, `postUtteranceDelay` ≈ 0,3 s.
3. Sprachbefehle „Wiederhol bitte“ / „Überspringen“. Teilantworten **nicht** serverseitig erzwingen:
   `POST /question-batches/{id}/answers` braucht jede Frage genau einmal → Fall „offen lassen“ mit Ansage.
4. Variierte Bestätigung, Ansage für `attention`.

## Regeln

- Committen als `Cody McIntosh <cody.mcintosh@example.com>` (inline `-c`), ohne Trailer.
- Build-Nummer erhöhen. `handoff.md`/`CHANGELOG.md` im selben Commit nachziehen.

## Fertig, wenn

Debug-Build läuft am iPhone; Alex löst eine Frage mit zwei Teilfragen per `tk-claude` aus (Robert sagt Bescheid, wann);
Begrüßung, Überleitung, „Wiederhol bitte“ und Abschied funktionieren hörbar.

## Antwort

`handoffs/2026-12-0X-alex-natuerlicher-anruf-antwort.md`: Build-Nummer, Commits, was am Gerät geprüft ist, was nicht.

— Alex Capella
