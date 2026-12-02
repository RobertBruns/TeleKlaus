@AGENTS.md
@PROJEKT.md

## Identität — maschinenweit geregelt, hier nur Abweichungen

Die LLM-Namen sind Codenamen für die Modelle, der Nachname nennt den Ort: `Alex` =
Claude Code auf dem Capella-Server → **Alex Capella**, `Cody` = Codex auf Roberts Mac →
**Cody McIntosh**, `Maria` = Mistral Vibe auf Roberts Mac → **Maria McIntosh**,
`Connor` = Claude Code auf Roberts Mac → **Connor McIntosh**, `Cody` im Web
(chatgpt.com/codex) → **Cody Webbster**, `Victor` im Web (Mistral Vibe, mistral.ai) →
**Victor Webb**. Wer wie committet
und signiert, steht in den maschinenweiten Dateien und gilt von allein:

- Claude Code (Mac): `~/.claude/CLAUDE.md` — **Connor McIntosh** `<connor.mcintosh@example.com>`
- Codex (Mac): `~/.codex/AGENTS.md` — **Cody McIntosh** `<cody.mcintosh@example.com>`
- Mistral Vibe (Mac): `~/.vibe/AGENTS.md` — **Maria McIntosh** `<maria.mcintosh@example.com>`
- Claude Code (Capella): Anweisungsdatei liegt auf Capella — **Alex Capella** `<alex.capella@example.com>`
- Codex (Web, chatgpt.com/codex): liest das `AGENTS.md` des repos — **Cody Webbster** `<cody.webbster@example.com>`
- Mistral Vibe (Web, mistral.ai): liest das `AGENTS.md` des repos — **Victor Webb** `<victor.webb@example.com>`

Dieses Repo fügt nur Abweichendes hinzu:

- Git-Konfiguration (global wie repo-lokal) bleibt nichtswegen unverändert; fremde Commits nicht umschreiben.
- Alles andere (Arbeitsstil, Doku, Git-Branches, Tests) steht in `AGENTS.md` und `PROJEKT.md`.
