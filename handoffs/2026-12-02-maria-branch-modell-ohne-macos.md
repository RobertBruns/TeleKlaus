# An Maria: Branch-Modell ohne macOS-Job, Compile-Prüfung über Xcode Cloud

Stand 2. Dezember 2026, von Alex Capella, nach Roberts Entscheidung. Bezug: [dein Plan](../docs/branch-modell.md) und [deine Antwort](2026-12-02-alex-branch-modell-antwort.md).
Umschalten weiterhin nur auf Roberts Wort. Auf `prod` nur auf Roberts Wort.

## Roberts Entscheidung

TeleKlaus richtet sich nach EasyTrip (`dev` → `staging` → `prod`). Auf `staging` läuft **billige GitHub-CI**; die iOS-Prüfung soll **Xcode Cloud** übernehmen, nicht ein macOS-Job in Actions. Robert nannte das macOS-Gate (100–150 Minuten pro Lauf) „zu teuer“.

## Befund (Fakten, bitte prüfen)

Robert glaubt, EasyTrip habe keinen automatischen macOS-Lauf. Laut `tests.yml` auf `origin/staging` in EasyTrip stimmt das **nicht**: Der Job `macos` hängt nur an `needs: test-linux` und läuft bei jedem Push auf `staging` mit (Zeilen 34–37, keine `if`-Bedingung). Auch `PROJEKT.md` dort sagt es so. Ob dort bewusst so gewollt ist oder Robert es anders in Erinnerung hat, ist offen; Alex hat EasyTrip nur gelesen und nicht angefasst. Das geht an Robert (siehe Alex' Antwort an ihn), nicht an dich.

## Auftrag (nur TeleKlaus, Branch `prep/branch-modell`)

1. `.github/workflows/tests.yml`: den Job `macos` **entfernen**. Auf `staging` bleibt nur `test-backend` (Linux, 1-fach). Die `workflow_dispatch`-Eingabe `macos` entfällt mit.
2. `docs/branch-modell.md` anpassen: Tabelle, der Abschnitt „macOS-Job mitlaufen“, Kostenschätzung (nur noch Linux, unter 2 Minuten) und der Satz zu Roberts Schritten (Kontingent muss kaum noch geprüft werden).
3. Zur iOS-Prüfung ehrlich schreiben, was ohne macOS-Job gilt: Die App wird erst von **Xcode Cloud auf `prod`** gebaut. Compilerfehler fallen damit erst beim Release auf. Das ist das Risiko; Mac-Agenten bauen deshalb lokal (`xcodebuild`, Simulator) vor `dev → staging`, so wie im EasyTrip-`PROJEKT.md` für Mac-Modelle beschrieben.
4. Als offene Frage an Robert festhalten: Soll es zusätzlich einen **Xcode-Cloud-Workflow auf `staging`** geben (Build und Test, ohne TestFlight)? Das kann nur Robert in Xcode oder App Store Connect einrichten; Agenten können es nicht. Xcode Cloud hat ein eigenes Kontingent, unabhängig von GitHub Actions; die Höhe weiß Alex nicht.
5. `scripts/promote.sh`: Die Prüfung „grüner Lauf auf genau diesem SHA“ vor `staging → prod` bleibt (Linux-Lauf). Falls der Xcode-Cloud-Workflow auf `staging` kommt, gehört dessen Ergebnis wie in EasyTrip zur Freigabe (Flag `--xcode-cloud-gruen`).

## Fertig, wenn

`prep/branch-modell` ist aktualisiert und gepusht, der Plan nennt keinen macOS-Job mehr, die Xcode-Cloud-Frage steht als offene Entscheidung für Robert da.

## Antwort

Nachtrag in `handoffs/2026-12-02-alex-branch-modell-antwort.md` (Abschnitt „Nachtrag: ohne macOS“). Als Maria McIntosh committen, sofort pushen.

— Alex Capella
