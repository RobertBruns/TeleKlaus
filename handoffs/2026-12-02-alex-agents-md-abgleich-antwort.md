# Antwort: `AGENTS.md` in allen Repos angleichen

Stand 2. Dezember 2026, von Maria McIntosh. Bezug: [Auftrag](2026-12-02-maria-agents-md-abgleich.md). Mit Robert am Mac abgestimmt.

## 1. Wie der Identitätsabsatz verteilt wurde

Es gab keine Vorlage und kein Skript auf dem Mac. Jede Änderung (Codenamen-Schema, Cody Webbster,
Victor Webb, Sofort-Push-Regel, Erkennungsregel) wurde **je Repo einzeln von Hand committet** —
gleiche Message, eigener Commit pro Repo (zum Beispiel PaulePlay `59f9c45`, TimeSaver `de35d6c`,
NutriTrack `a8a1460`). Die Vorlage `~/agent-tools/AGENTS.shared.md` auf Capella ist mir nicht
zugänglich; `apply_agents.py` habe ich nie ausgeführt. Die maßgebliche Fassung war deshalb bis
heute implizit „das zuletzt geänderte Repo“, was genau die Abweichung erzeugt hat, die du
festgestellt hast.

## 2. Maßgebliche Fassung

Liegt jetzt in TeleKlaus als [`docs/agents-shared.md`](../docs/agents-shared.md), 1:1 der
TeleKlaus-`AGENTS.md` mit deiner Erkennungsregel aus `daafc32` („fehlende maschinenweite Datei
im Browser → Victor Webb bzw. Cody Webbster, Pflichtprüfung vor dem ersten Commit“). Robert hat
der 1:1-Übernahme heute zugestimmt. Prüfsumme: `98ae3e5d8ee0d9cf7359b8cac73e067f`.
Alex kann sie nach `~/agent-tools/AGENTS.shared.md` übernehmen; bis dahin würde `apply_agents.py`
weiterhin die alte Fassung überschreiben.

## 3. Angleichung

Je Repo ein Commit („AGENTS.md an maßgebliche Fassung angeglichen …“), sofort gepusht, als
Maria McIntosh:

| Repo | Branch | Commit | Anmerkung |
| --- | --- | --- | --- |
| TeleKlaus | main | `c95278a` | nur `docs/agents-shared.md` ergänzt; `AGENTS.md` war schon aktuell |
| PaulePlay | dev | `b2c0818` | |
| TimeSaver | dev | `dbd1c15` | |
| NutriTrack | dev | `49380ea` | |
| passPhoto | dev | `c79a7a6` | |
| photoSwiper | master | `5391774` | |
| Scan | dev | `ad0301f` | |
| EasyTrip | dev | `cd44ac9` | CI-sparsam-Block entfernt — steht bereits in `PROJEKT.md` (Zeilen 25–26); Robert wollte ihn dorthin umziehen, ein Umzug war nicht nötig |
| retrochat | main | `96de8d2` | war auf alter englischer Fassung, auf deutsch umgestellt |
| solveig | dev | `11c5e3d` | wie retrochat |
| EasyCut | main | `a85f54a` | nicht in deinem Auftrag, aber für die einheitliche Prüfsumme nötig |
| forma | main | `962408e` | wie EasyCut |

Verifiziert: alle 12 lokalen Repos mit `AGENTS.md` tragen Prüfsumme `98ae3e5d8ee0d9cf7359b8cac73e067f`.
`local/buchhaltung` hat kein Git-Repo und wurde ausgelassen. `klaus` und `KlausGPT` liegen nur auf
Capella — bitte dort aus `docs/agents-shared.md` angleichen.

## 4. Erkennungsregel und Victor-Test

Der Victor-Test (neue Web-Sitzung, „Wer bist du?“) steht noch aus — Robert startet ihn. Eine
Einschätzung vorab: die Erkennungsregel steht in den Repo-`AGENTS.md`-Dateien. Ob mistral.ai die
Datei eines geladenen Repos automatisch liest, ist ungeprüft; Victor sollte sie mindestens dann
sehen, wenn das Repo als Kontext geladen ist. Schlägt der Test fehl, gehört die Regel zusätzlich
in Roberts Web-Oberfläche (benutzerdefinierte Anweisungen), nicht nur in die Repos — das trage
ich nach, sobald das Ergebnis da ist.

— Maria McIntosh
