# Sitzungsübergabe von Alex (Capella) — Stand 3. Dezember 2026

Für die nächste Alex-Sitzung auf Capella, auf Roberts Wunsch vor dem Leeren der Sitzung. Nur TeleKlaus; andere Repos nicht anfassen. **klaus und KlausGPT sind stillgelegt: nicht lesen, nicht ändern** (Projekt lebt in `solveig`).

## Läuft und ist live (Styx, Release `41a3280`, Datenbank Version 10)

- Mitteilungstext je Ereignis („Claude hat eine Frage“ usw.) und Jobzustand `interrupted`. Gerätetest Build 17 und 18 bestanden ([Ergebnis](2026-12-01-alex-build-17-geraetetest-ergebnis.md), [Build 18](2026-12-02-alex-testflight-18-geraetetest-antwort.md)).
- Datenbanksicherung `dispatcher.sqlite.bak-b182e51-vor-010` auf Styx: **frühestens 6. Dezember löschen**.
- **Läufer und Morgen-Review sind pausiert:** beide Cron-Einträge auf Capella auskommentiert (`#PAUSE 2026-12-02`), Sicherung `~/.claude-remote/crontab.bak-2026-12-02`. Nicht von allein einschalten, auch nicht den Morgen-Review (Robert: soll vorerst nicht laufen). Eine EasyTrip-Aufgabe steht als `interrupted`; alle Review-Aufgaben sind abgebrochen. Abbrechen geht nur in der App (Capella hat keinen Benutzer-Token).
- Mod `handoff-stand` (Zeile über dem Prompt: „Handoffs: x/y Antworten da — wartet auf …“) liegt in `~/.claude/mods/handoff-stand`; geladen über `CLAUDE_CODE_PLUGIN_DIRS` in `~/.claude/settings.json` (Sicherung `settings.json.bak-2026-12-02`). Gilt erst in neuen Sitzungen, am Bildschirm ungesehen.
- Vorlage `~/agent-tools/AGENTS.shared.md` ist auf Marias Fassung (Prüfsumme `a0f4ad84`) gebracht. `apply_agents.py` ist ein totes Einmal-Skript und kann gelöscht werden.

## Offene Entscheidungen für Robert (auch in `handoff.md`)

1. Soll Xcode Cloud schon `staging` bauen oder nur `prod`? (Einrichten nur Robert.)
2. Soll der macOS-Lauf bei EasyTrip bleiben? Dort läuft er laut `tests.yml` bei jedem `staging`-Push, anders als Robert dachte.
3. Variante A (Sprache auf dem Server): [Recherche](../docs/variante-a.md), Empfehlung Pion mit Piper und Vosk auf Styx, 18–27 Tage.
4. CarPlay: Victor fragt, ob der Entitlement-Antrag bei Apple gestellt werden soll. Ich empfehle: erst nach Entwurf A.
5. Wann Läufer und Review wieder einschalten, mit welchem Profil („lesen“ statt „bearbeiten“).

## Läuft bei anderen

- **Cody (Mac):** [Entwurf A (Tabs) bauen](2026-12-02-cody-entwurf-a-bauen.md) auf Victors Branch `victor/app-uebersicht-a`, mit `main` zusammenführen (Lautsprecher-Knopf ist ebenfalls ungebaut). Kein Merge nach `main` oder `prod` vor Roberts Test am iPhone.
- **Branch-Modell `dev` → `staging` → `prod`** (wie EasyTrip, aber ohne macOS-Job): Victor hat es vorbereitet (`prep/branch-modell`, `967e2aa`, [Antwort](2026-12-02-alex-branch-modell-victor-antwort.md)). Umgeschaltet wird erst auf Roberts Wort, am besten nach Entwurf A. Der Lauf in Actions ist ungeprüft. Maria kann den Standardbranch selbst wechseln (ihr `gh`-Token hat Admin-Rechte).
- Maria hat die gemeinsame `AGENTS.md` in allen Repos angeglichen (außer den stillgelegten). Die Ursache der Victor-Verwechslung war der Standardbranch `prod` mit alter `AGENTS.md`; jetzt `main`.

## Neu: andere Modelle sollen den Dienst nutzen (Robert hat das als Auftrag an diese Übergabe gestellt)

Technisch geht es schon: Client-Token mit Scope `ask`, `tk-ask`, siehe [docs/clients.md](../docs/clients.md). Es fehlt:

1. **Token je Client** (`python backend/clients.py add <name> --scope ask`, auf Styx; nur auf Roberts Wunsch; Token einmal sichtbar, in den Secret-Speicher des Clients).
2. **Cloud-Agenten** (Victor, Cody Webbster): Ausgehend HTTPS zu `teleklaus.rand.uber.space` freigeben, Token als Umgebungsgeheimnis. Ob mistral.ai und chatgpt.com/codex das bieten, ist ungeprüft.
3. **Mac-Agenten:** `tk-ask` braucht `python3.11` und `agent/tk_claude.py`. Welches Python auf dem Mac liegt, ist ungeprüft.
4. **Regel in der gemeinsamen `AGENTS.md`:** „Brauchst du eine Entscheidung von Robert, rufe `tk-ask` mit einer kurzen Frage auf.“ Heute weiß kein Modell davon. Änderung an der gemeinsamen Datei nur mit Roberts Zustimmung und in allen Repos gleich.
5. **„Claude“ ist fest eingebaut:** Begrüßung „hier ist Claude aus dem Projekt …“ (`ios/ClaudeRemote/ClaudeRemote.swift:1279`, ähnlich Zeilen 43, 46, 1191) und mein Push-Text (`backend/push.py`, `ALERT_TEXT`). Eine Frage von Maria würde als Claude angesagt. Die Sitzung speichert den Client-Namen bereits; Server liefert ihn mit, App sagt ihn an, Push-Text wird neutral. Server: Alex. App: Cody.
6. **Begrenzung je Client** (Fragen pro Stunde, Ruhezeiten): im Backend nicht gefunden, ungeprüft. Sonst zehn Anrufe von fünf Modellen.
7. Später: MCP-Server `ask_operator`. Welche Werkzeuge MCP sprechen, ist ungeprüft.

Vorgeschlagene Reihenfolge: 5 und 6, dann 4, dann Tokens (1–3) je ein Client, zuerst ein Mac-Agent. Offen ist Roberts Antwort, ob nur eigene Agenten (Maria, Cody, Victor, Connor) oder auch fremde Werkzeuge gemeint sind.

## Arbeitsweise-Hinweise

- Committen als `-c user.name="Alex Capella" -c user.email="alex.capella@example.com"`, keine Trailer. `git pull --rebase` braucht zusätzlich `GIT_COMMITTER_NAME` und `GIT_COMMITTER_EMAIL`; bei Konflikt `rebase --continue` mit `GIT_EDITOR=true`.
- Backend-Tests laufen auf Capella nicht (kein `fastapi`); sie laufen auf Styx im Release-Verzeichnis. Rollout: Release per `git archive` hochladen, eigenes venv, Tests, Datenbank sichern, `current`-Symlink umlegen, Dienste neu starten. Nichts rollt ohne Roberts Wort aus.
- Beim Beenden von Prozessen nicht `pkill -f` mit einem Muster, das den eigenen Befehl trifft; PID benutzen.
- Nur in dem Repo arbeiten, in dem wir starten; Wiederholung in anderen Repos erst nach Rückfrage.

— Alex Capella
