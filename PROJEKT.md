# TeleKlaus (Claude Remote)

**Arbeit:** `main` (übernimmt die Rolle von `dev`; `dev` am 27.11.2026 gelöscht, Stand `67cbf2f` war vollständig in `main`).
**Live:** `prod` — Xcode Cloud baut die iOS-App aus `ios/ClaudeRemote.xcodeproj`. Der Dispatcher läuft auf Styx (teleklaus.rand.uber.space) und wird per Release-Verzeichnis und Symlink ausgerollt (`backend/README.md`), nie per Push. Beides nur auf Anweisung.

Bringt Entscheidungen aus laufenden Agenten-Aufgaben aufs iPhone: Dispatcher in `backend/`, Agent in `agent/`, App in `ios/`. Stand und nächste Schritte: `handoff.md`; Übergaben an andere Modelle in `handoffs/`.

**Zusammenarbeit:** Wer was macht und wie Übergaben laufen, steht in [ZUSAMMENARBEIT.md](ZUSAMMENARBEIT.md).

**Entscheidungen:** [docs/entscheidungen.md](docs/entscheidungen.md). **Bedienung:** [docs/bedienung.md](docs/bedienung.md).
