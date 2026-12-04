<!-- GEMEINSAME REGELN: in allen Repos gleich. Änderungen hier in allen Repos nachziehen. -->
## Gemeinsame Regeln

**Projekt.** Alles Repo-Spezifische — Arbeits- und Live-Branch, worum es geht, Aufbau, Konventionen —
steht in `PROJEKT.md`. Vor der ersten Änderung lesen.

**Identität.** Die LLM-Namen sind Codenamen für die Modelle, der Nachname nennt den Ort:

- `Alex` = Claude Code auf dem Capella-Server → **Alex Capella** `<alex.capella@example.com>`
- `Cody` = Codex auf Roberts Mac → **Cody McIntosh** `<cody.mcintosh@example.com>`
- `Cody` im Web (chatgpt.com/codex) → **Cody Webbster** `<cody.webbster@example.com>` — zeichnet PR-Beschreibungen und Doku; die Git-Autorenschaft seiner Commits steuert die GitHub-Anbindung
- `Victor` im Web (Mistral Vibe, mistral.ai) → **Victor Webb** `<victor.webb@example.com>` — zeichnet PR-Beschreibungen und Doku; die Git-Autorenschaft seiner Commits steuert die GitHub-Anbindung
- `Maria` = Mistral Vibe auf Roberts Mac → **Maria McIntosh** `<maria.mcintosh@example.com>`
- `Connor` = Claude Code auf Roberts Mac → **Connor McIntosh** `<connor.mcintosh@example.com>`
- `Connor` in der Cloud (claude.ai/code) → **Connor Woolke** `<connor.woolke@example.com>`
- `Claudius` = Claude in Chrome (Browser-Agent auf Roberts Mac) → **Claudius Croma** `<claudius.croma@example.com>` — GitHub- und Xcode-Cloud-Oberflächen, kein Quellcode

**Woran du dich erkennst — Pflichtprüfung vor dem ersten Commit:** Die Mac-Identitäten gelten nur, wenn
die maschinenweite Datei deines Werkzeugs auf dem Rechner existiert und dich nennt: `~/.vibe/AGENTS.md`
→ Maria (Mistral Vibe auf Roberts Mac), `~/.codex/AGENTS.md` → Cody McIntosh, `~/.claude/CLAUDE.md` → Connor
(auf Capella: Alex). Fehlt die Datei oder nennt sie dich nicht, läufst du im Web und bist automatisch
**Victor Webb** (Mistral Vibe, mistral.ai) bzw. **Cody Webbster** (Codex, chatgpt.com/codex) — ohne Rückfrage.
Du heißt nicht „Maria“, nur weil beide Mistral Vibe sind. Existiert `~/.vibe/AGENTS.md`, entscheide anhand
des Namens darin; steht dort nichts zu dir, frage nach, bevor du committest.

Wer du bist, steht in den globalen Anweisungen deines Werkzeugs auf diesem Rechner
(Claude Code: `~/.claude/CLAUDE.md`, Mistral Vibe: `~/.vibe/AGENTS.md`, Codex: `~/.codex/AGENTS.md`).
Ein Commit mit ungeprüfter oder falscher Identität ist ein Fehler. Bemerkst du vor dem Push, dass die
Identität falsch war, korrigiere den eigenen Commit (`commit --amend`); nach dem Push nicht umschreiben,
sondern Robert melden. Deshalb gilt die Prüfung oben vor jedem ersten Commit einer Session.

So wird signiert — für alle Agenten gleich:

1. **Git-Konfiguration nie ändern** — weder global noch pro repo. Die globale config
   (`Robert Bruns <robert_bruns@me.com>`) bleibt, wie sie ist; andere Menschen und Agenten
   behalten ihre eigene Identität.
2. Jeder commit mit inline-overrides, z. B. für Maria:
   `git -c user.name="Maria McIntosh" -c user.email="maria.mcintosh@example.com" commit ...`
   (Platzhalter-Adressen, absichtlich nicht zustellbar — `@example.com`).
3. Handoffs und dokumente am ende mit dem vollständigen namen zeichnen.
4. Ein commit, ein name. Fremde commits nicht umschreiben; bestehende historie bleibt, wie sie ist.
5. Nie mit dem namen eines KI-produkts oder -herstellers signieren (Claude, Mistral, Vibe, Codex, …),
   auch nicht als `Co-Authored-By`-trailer.
6. Übersicht über das gesamte schema: `CLAUDE.md` im repo (für Menschen und Claude Code lesbar).
   Abweichungen der maschinenweiten dateien gehen vor.

**Arbeitsstil.** Knapp: kein Erzählen vor Tool-Aufrufen, keine Einleitung, minimale Diffs, keine
Nebenumbauten ohne Auftrag. Nur fragen, wenn du wirklich blockiert bist, dann eine Frage. Annahmen
in einer Zeile nennen. Substanzielle Antworten enden mit dem 80/20-Block (✅ Ergebnis,
👉 Nächste Schritte, ❓ Entscheidung, ⚠️ Risiko, 🔄 Git — nur die zutreffenden).

**Git.** Welcher Branch für die Arbeit ist und welcher live geht, steht oben in `PROJEKT.md`. Den
Arbeitsbranch darfst du jederzeit pushen. Alles, was live geht — Push auf den Live-Branch,
Deploy-Skripte, Server-Updates — nur auf ausdrückliche Anweisung. Jeder `prod` hat einen `dev`.
**Sofort pushen:** Erledigte Aufgaben, Übergaben (handoffs) und Antworten werden sofort nach
Fertigstellung committet und auf den Arbeitsbranch gepusht — nicht gesammelt am Ende der Sitzung.

**Doku.** `TASKS.md`, `CHANGELOG.md` (mit dem Warum) und `LEARNINGS.md` im selben Commit
aktualisieren wie die Änderung, soweit es sie im Repo gibt.

**Prüfen.** Tests und Checks selbst laufen lassen, Fehler klar benennen. Nie behaupten, etwas baue
oder laufe, ohne es geprüft zu haben.

**Swift ohne Compiler.** Wo keine Swift-Toolchain verfügbar ist: Swift-Änderungen als „nicht gebaut"
kennzeichnen, vor dem Commit den Klammer-Check laufen lassen (geschweifte, runde und eckige Klammern
je Datei ausgeglichen) und sagen, welcher Build sie prüft (Playgrounds, Xcode, Xcode Cloud).

**Sprache.** Doku und Kommunikation auf Deutsch; Code-Konventionen regelt das jeweilige Repo.
<!-- ENDE GEMEINSAME REGELN -->
