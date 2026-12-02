# Zusammenarbeit in TeleKlaus

Stand 1. Dezember 2026. Gilt für alle, die in diesem Repo arbeiten. Robert entscheidet, die LLMs arbeiten ihm zu.

## Wer macht was

| Bereich | Zuständig | Nur dort |
| --- | --- | --- |
| Dispatcher (`backend/`), Agent und Skripte (`agent/`, `tk-claude`, `tk-notify`) | Alex (Claude Code auf Capella) | Deploy auf Styx, Prüfungen auf Styx, Test-Pushes, Test-Fragen per `tk-claude` |
| iOS-App (`ios/`) | Mac-Seite: Connor, Cody | Builds, Signierung, Installation per Apple Configurator, Xcode Cloud |
| Code-Reviews, Recherchen, Doku | Maria (Mistral Vibe auf Roberts Mac) | — |
| Entscheidungen, Tests am iPhone, alles Live | Robert | Push auf `prod`, Server-Updates freigeben, iPhone bedienen |

Was im Bereich eines anderen liegt, wird nicht selbst erledigt, sondern per Übergabe erbeten. Das gilt auch für Prüfungen: Die Mac-Seite prüft nichts auf Styx, Alex installiert nichts aufs iPhone.

## Übergaben

- Jede Bitte und jede Antwort ist eine Datei in `handoffs/`, Name `JJJJ-MM-TT-an-wen-thema.md`, eingetragen in `handoffs/README.md`.
- Wer eine Übergabe erstellt, committet sie samt Verzeichniseintrag und pusht sie direkt auf `dev`, damit der Empfänger sie abrufen kann.
- Jede Übergabe wird mit einer eigenen Datei beantwortet: erledigt, nicht erledigt mit Grund, offene Fragen. Ergänzungen als „Nachtrag“ in derselben Datei.
- Fakten von Vermutungen trennen. Was nicht geprüft ist, heißt „ungeprüft“.
- Wer einen Punkt abschließt, trägt ihn unter „Status“ in `handoff.md` ein.

## Git

- `dev` ist der Arbeitszweig. Vor der Arbeit `git pull`, vor dem Push `git pull --rebase`.
- Freigaben laufen über `staging`: `scripts/promote.sh dev staging` startet den Tests-Lauf; `scripts/promote.sh staging prod` befördert nur einen grünen Lauf (Fast-Forward, Trockenlauf als Standard).
- `prod` startet Xcode Cloud. Nur auf Roberts Ansage `staging` nach `prod` (Fast-Forward).
- Die LLM-Namen sind Codenamen für die Modelle, der Nachname nennt den Ort: `Alex` = Claude Code auf dem Capella-Server → **Alex Capella**, `Cody` = Codex auf Roberts Mac → **Cody McIntosh**, `Cody` im Web (chatgpt.com/codex) → **Cody Webbster**, `Maria` = Mistral Vibe auf Roberts Mac → **Maria McIntosh**, `Connor` = Claude Code auf Roberts Mac → **Connor McIntosh**, `Victor` im Web (Mistral Vibe, mistral.ai) → **Victor Webb**. Die Mac-Agenten committen mit Platzhalter-Adresse (`alex.capella@example.com`, `cody.mcintosh@example.com`, `maria.mcintosh@example.com`), Connor als `connor.mcintosh@example.com`, jeweils per Inline-Override (`git -c user.name="..." -c user.email="..." commit`). Die Git-Konfiguration bleibt nichtswegen unverändert; fremde Commits nicht umschreiben.

## Tests am iPhone

- Robert hat das iPhone in der Hand. Vor jedem Test ansagen, was passieren soll.
- Immer nur ein Testlauf zur Zeit. Wer einen `tk-claude`-Lauf startet, beendet ihn danach und schließt seine Session, damit keine verwaisten Fragen in der App stehen.
- Zwischen zwei Anruftests mindestens vier Minuten Pause, sonst greift „Wiederholte Anrufe“ bei aktivem Fokus.

## Sicherheit

- Keine Tokens, Schlüssel oder Passwörter in Repo, Übergaben oder Chat.
- Kein `tk-claude` für Skripte mit fremden Eingaben (siehe `agent/README.md`).
