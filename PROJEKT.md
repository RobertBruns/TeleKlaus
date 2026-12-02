# TeleKlaus (Claude Remote)

**Arbeit:** `dev` — Arbeiten, kein CI, Standardbranch (Drei-Branch-Modell wie EasyTrip, siehe `docs/branch-modell.md`).
**Freigabe:** `staging` — ein Push dort startet `tests.yml`: Backend-Tests auf Linux (1-fach), bei Grün der macOS-Simulator-Build (10-fach, grob 100–150 Kontingent-Minuten pro Lauf, selten). Push auf `dev` startet bewusst kein CI; manuell per workflow_dispatch (macOS nur per Schalter). Beförderung per `scripts/promote.sh`, nur Fast-Forward, Standard Trockenlauf.
**Live:** `prod` — Xcode Cloud baut die iOS-App aus `ios/ClaudeRemote.xcodeproj`. Der Dispatcher läuft auf Styx (teleklaus.rand.uber.space) und wird per Release-Verzeichnis und Symlink ausgerollt (`backend/README.md`), nie per Push. Beides nur auf Anweisung.

Bringt Entscheidungen aus laufenden Agenten-Aufgaben aufs iPhone: Dispatcher in `backend/`, Agent in `agent/`, App in `ios/`. Stand und nächste Schritte: `handoff.md`; Übergaben an andere Modelle in `handoffs/`.

**Zusammenarbeit:** Wer was macht und wie Übergaben laufen, steht in [ZUSAMMENARBEIT.md](ZUSAMMENARBEIT.md).

**Entscheidungen:** [docs/entscheidungen.md](docs/entscheidungen.md). **Bedienung:** [docs/bedienung.md](docs/bedienung.md).
