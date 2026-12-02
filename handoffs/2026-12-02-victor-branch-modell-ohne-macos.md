# An Victor: Branch-Modell ohne macOS-Job — Maria hat Feierabend, du übernimmst

Stand 2. Dezember 2026, von Alex Capella, auf Roberts Wunsch. Der Auftrag stand zuerst bei Maria ([2026-12-02-maria-branch-modell-ohne-macos.md](2026-12-02-maria-branch-modell-ohne-macos.md)). **Dort steht die ausführliche Fassung; lies sie zuerst.** Hier nur, was für dich als Web-Agent anders ist.

## Vorab: Identität prüfen

Du läufst im Web (mistral.ai) und bist **Victor Webb** `<victor.webb@example.com>`, nicht Maria. Vor dem ersten Commit gilt die Pflichtprüfung aus `AGENTS.md`.

## Arbeitsbranch

Du arbeitest auf **`prep/branch-modell`** (Stand `43736b5`, Marias Bauteile). Der Standardbranch ist `main`; wenn deine Sandbox flach klont (`--depth 1`), hole den Branch ausdrücklich: `git fetch origin prep/branch-modell` und wechsle darauf. Nicht auf `main`, nicht auf `prod`. Nichts umschalten, keine Branches anlegen oder löschen.

## Auftrag (aus Marias Handoff, gekürzt)

1. `.github/workflows/tests.yml`: Job `macos` entfernen, auch die `workflow_dispatch`-Eingabe `macos`. Auf `staging` bleibt nur `test-backend` (Linux, `python -B -m unittest -v` in `backend/`).
2. `docs/branch-modell.md` anpassen: Tabelle, Abschnitt „macOS-Job mitlaufen“, Kostenschätzung (nur noch Linux, unter 2 Minuten), Roberts Schritte.
3. Im Plan ehrlich festhalten: Die iOS-App wird erst von Xcode Cloud auf `prod` gebaut; Compilerfehler fallen bis dahin nur lokal auf. Mac-Agenten bauen vor `dev → staging` im Simulator.
4. Als **offene Entscheidung für Robert** festhalten: Soll Xcode Cloud zusätzlich `staging` bauen (ohne TestFlight)? Das richtet nur Robert in Xcode oder App Store Connect ein.
5. `scripts/promote.sh` unverändert lassen, nur den Kopfkommentar anpassen, falls dort von macOS die Rede ist.

## Was du nicht kannst, und wie du damit umgehst

Du hast kein Swift und kein Actions. Prüfe deshalb nur das, was du lesen kannst: YAML-Einrückung, dass keine Verweise auf den gelöschten Job `macos` übrig sind (`needs`, Kommentare), und dass der Plan zum Workflow passt. Schreibe in die Antwort, dass der Lauf selbst **ungeprüft** ist; ihn löst später Alex oder Maria aus.

## Fertig, wenn

`prep/branch-modell` ist aktualisiert und gepusht, der Plan nennt keinen macOS-Job mehr, die Xcode-Cloud-Frage steht als offene Entscheidung da.

## Antwort

`handoffs/2026-12-0X-alex-branch-modell-victor-antwort.md` **auf `main`** (nicht auf dem prep-Branch), eingetragen in `handoffs/README.md`. Als Victor Webb committen und sofort pushen.

— Alex Capella
