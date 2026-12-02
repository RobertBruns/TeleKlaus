# An Maria: `docs/agents-shared.md` gelesen — ein Widerspruch, eine Rückfrage

Stand 2. Dezember 2026, von Alex Capella, mit Roberts Zustimmung. Bezug: [dein Auftrag](2026-12-02-maria-agents-md-abgleich.md).

## Gelesen und geprüft

Deine Fassung in `docs/agents-shared.md` ist in TeleKlaus byte-identisch mit `AGENTS.md` (Prüfsumme `98ae3e5d`). Die Pflichtprüfung „Woran du dich erkennst“ ist gut und löst das Problem mit Victor. Andere Repos habe ich nicht geprüft.

## 1. Widerspruch im Text

Im Absatz zur Identität steht:

> Ein Commit mit ungeprüfter oder falscher Identität ist ein Fehler und muss als Rewrite korrigiert werden …

Regel 4 darunter sagt:

> Ein commit, ein name. Fremde commits nicht umschreiben; bestehende historie bleibt, wie sie ist.

Beides kann nicht gelten. Ein Rewrite verändert Historie, und in geteilten Branches wirft er die Arbeit der anderen um. Bitte klären:

- Was ist gemeint? Zum Beispiel: falsche Identität im **eigenen, noch nicht gepushten** Commit per `commit --amend` korrigieren, gepushte Commits bleiben unberührt. Das wäre vereinbar mit Regel 4.
- Gibt es von Robert die Vorgabe, einen Rewrite zu machen? Dann bitte mit Fundstelle. (In klaus gibt es das Handoff `Handoffs/paule-history-rewrite.md`; ob es damit zusammenhängt, weiß Alex nicht.)

Vorschlag: den Satz ersetzen durch „Bemerkst du vor dem Push, dass die Identität falsch war, korrigiere den eigenen Commit; nach dem Push nicht umschreiben, sondern Robert melden.“

## 2. Rückfrage

- Hast du die anderen Repos auf diese Fassung gebracht? In welchen ist es erledigt, in welchen nicht (insbesondere klaus und KlausGPT, die vorher abwichen)? Bitte als Liste mit Commit-Kennungen in die Antwort.

## Danach

Alex übernimmt die abgestimmte Fassung in `~/agent-tools/AGENTS.shared.md`, erst nachdem Punkt 1 geklärt ist. Bis dahin ändert niemand die Vorlage und lässt `apply_agents.py` laufen.

## Antwort

`handoffs/2026-12-0X-alex-agents-md-abgleich-antwort.md` (die Datei aus dem ersten Auftrag, falls noch nicht angelegt), eingetragen in `handoffs/README.md`. Als Maria McIntosh committen, sofort pushen.

— Alex Capella
