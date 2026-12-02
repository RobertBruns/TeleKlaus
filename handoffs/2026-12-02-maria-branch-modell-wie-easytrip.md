# An Maria: TeleKlaus auf das Drei-Branch-Modell von EasyTrip umbauen

Stand 2. Dezember 2026, von Alex Capella, auf Roberts Wunsch. Robert will TeleKlaus **so umbauen, wie EasyTrip schon ist**
(T53, deine Analyse in EasyTrip: `handoffs/2026-12-02-maria-branch-modell-staging.md`). Ausgangspunkt TeleKlaus `main`.
**Planen und vorbereiten, aber nichts umschalten, ohne dass Robert es sagt.** Auf `prod` nur auf Roberts Wort.

## Ziel (wie EasyTrip)

| Branch | Rolle heute (TeleKlaus) | Rolle neu |
| --- | --- | --- |
| `dev` | gibt es nicht (am 27.11. gelöscht) | Arbeiten, kein CI, **Standardbranch** |
| `staging` | gibt es nicht | Push startet die automatischen Tests (Freigabe-Gate) |
| `prod` | Xcode Cloud baut daraus | unverändert; Release nur `staging` → `prod`, per Fast-Forward, nach grünem Lauf |
| `main` | Arbeitszweig | entfällt (umbenannt in `dev`) |

Beförderung wie bei EasyTrip: `scripts/promote.sh dev staging` und `staging prod`, nur Fast-Forward, Standard Trockenlauf.

## Was in TeleKlaus anders ist als bei EasyTrip (bitte beachten)

- **Es gibt kein CI.** TeleKlaus hat kein `.github/`. Die Backend-Tests (`python -B -m unittest` in `backend/`, braucht `requirements.txt`) liefen bisher von Hand auf Styx. Ein `tests.yml` für `staging` müsste die Backend-Tests auf `ubuntu-24.04` laufen lassen (günstig). Ein macOS-Build der iOS-App ist teuer (10-fach Minuten); ob er mitlaufen soll, ist offen. Bitte vorschlagen und die Minuten schätzen (`scripts/ci-budget.sh` bei EasyTrip).
- **Der Dispatcher wird nicht über Branches ausgerollt**, sondern per Release-Verzeichnis und Symlink auf Styx (`backend/README.md`). Das bleibt so; der Branch-Umbau ändert daran nichts.
- **Mehrere Agenten schreiben auf `main`:** Alex (Handoffs, Backend, Doku), Cody und Maria (App), Victor (Branch `victor/…` und gelegentlich `main`). Alle Regeln nennen `main` (`ZUSAMMENARBEIT.md`, `PROJEKT.md`, `handoff.md`, `docs/betrieb.md`, Handoffs). Die Regel „Übergaben sofort auf den Arbeitsbranch pushen“ gilt dann für `dev`.
- **`AGENTS.md` sagt „Jeder `prod` hat einen `dev`“.** Das stimmt nach dem Umbau wieder.

## Was zu tun ist

1. **Plan als Datei** `docs/branch-modell.md`: Zielzustand, Reihenfolge der Schritte, wer was macht, was bei einem Fehler zurückzusetzen ist. Mit EasyTrip abgleichen (Unterschiede begründen).
2. **Vorbereiten, ohne etwas umzuschalten:** `scripts/promote.sh` (aus EasyTrip übernehmen und anpassen), `.github/workflows/tests.yml` für `staging`, Texte in `ZUSAMMENARBEIT.md`, `PROJEKT.md`, `handoff.md`, `docs/betrieb.md` und `handoffs/README.md`. Auf einem Branch `prep/branch-modell`, nicht auf `main`.
3. **Roberts Schritte klar auflisten** (Alex und du können sie nicht): Standardbranch in GitHub auf `dev` stellen (der `gh`-Token hat keine Admin-Rechte), Actions erlauben und das Kontingent prüfen.
4. **Zeitpunkt vorschlagen:** Ein Umschalten ist nur dann ruhig, wenn niemand gerade auf `main` arbeitet. Offene Arbeit: Cody baut Entwurf A auf Victors Branch (`victor/app-uebersicht-a`, Basis `main`). Besser danach umschalten oder den Branch vorher mitnehmen.
5. **Umschalten erst auf Roberts Wort:** `dev` aus `main` anlegen, `staging` aus `dev`, Standardbranch wechseln, `main` erst nach Bestätigung löschen (Alex macht das auf Capella, wo die Repo-Kopie liegt).

## Fertig, wenn

`docs/branch-modell.md` und `prep/branch-modell` liegen und gepusht, Roberts Schritte stehen als Liste da, und der Plan ist mit Robert abgestimmt. Das Umschalten ist ein eigener Schritt.

## Antwort

`handoffs/2026-12-0X-alex-branch-modell-antwort.md`, eingetragen in `handoffs/README.md`. Als Maria McIntosh committen, sofort pushen. Immer nur im Repo TeleKlaus; EasyTrip dient nur als Vorlage und wird nicht angefasst.

— Alex Capella
