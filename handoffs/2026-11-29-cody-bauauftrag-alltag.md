# Bauauftrag an Cody: TeleKlaus im Alltag (Eskalation, Jobs, Morgen-Review, andere Clients)

Stand 29. November 2026, von Alex, mit Roberts Zustimmung. Cody baut Server-, Agent- und App-Code auf `main`, mit Tests, ein Commit je Baustein. Alex prüft danach, spielt auf Styx ein und richtet Capella ein (Hooks, Cron, Symlinks). Ausnahme zu [ZUSAMMENARBEIT.md](../ZUSAMMENARBEIT.md): Diesmal schreibt Cody auch `backend/` und `agent/`; Deploy und Styx bleiben bei Alex.

Bestehenden Stil beibehalten: kompaktes Python wie in `backend/app.py` und `agent/tk_claude.py`, nur Standardbibliothek im Agenten, Migrationen fortlaufend nummeriert (nächste: `007`).

## 1. Eskalation: wartende Session ruft nach 10 Minuten an

Heute: `tk-notify` meldet `attention` (nur Push). Neu: Bleibt die Session unbeantwortet, folgt ein Anruf.

- **Server:** Tabelle `escalations(session PRIMARY KEY, event, due)`. Bei `attention` Eintrag setzen oder ersetzen, `due = now + REMOTE_ESCALATE_SECONDS` (Standard 600). Neue Ereignisart `resumed` in `StatusInput` (kein Push): löscht die Eskalation der Session.
- **Push-Worker:** In jeder Schleife fällige Eskalationen nehmen, für das gespeicherte `attention`-Ereignis Einträge nur für `kind = 'voip'`-Geräte in `push_queue` legen, Eskalation löschen. Die App hat den Anrufzweig für `attention` schon („Claude wartet im Projekt X …“).
- **`agent/tk_notify.py`:** zusätzlich die Hook-Ereignisse `UserPromptSubmit` und `PostToolUse` behandeln. Bei `permission_prompt` Merkdatei `~/.claude-remote/attention/<session>` anlegen; bei den beiden anderen nur dann `resumed` senden, wenn die Merkdatei existiert, und sie löschen. Ohne Merkdatei sofort beenden, ohne Netzwerk. Nie die Session blockieren.
- Alex trägt danach die Hooks `UserPromptSubmit` und `PostToolUse` (async) in `~/.claude/settings.json` auf Capella ein.

## 2. Jobs: Aufgaben abgeben

Robert startet einen Auftrag in der TeleKlaus-App oder per `tk-job` in einer Claude-Session. Ein Läufer auf Capella führt ihn mit `tk-claude` aus.

**Server**
- Tabelle `jobs(id, tenant, host, project, prompt, profile, source, state, session, summary, created, updated)`. `profile` ∈ `lesen`, `bearbeiten`. `source` ∈ `app`, `cli`, `cron`. `state` ∈ `queued`, `running`, `done`, `failed`, `cancelled`.
- Tabelle `projects(name, tenant, host, seen)`.
- Benutzer:
  - `POST /api/v1/jobs` `{id, project, prompt (1–4000), profile}`. Projekt muss in `projects` stehen.
  - `GET /api/v1/jobs`: die letzten 50, neueste zuerst.
  - `POST /api/v1/jobs/{id}/cancel`: nur bei `queued`.
  - `GET /api/v1/projects`: Namen.
- Agent:
  - `POST /api/v1/agent/jobs`: wie oben, für `cli` und `cron`.
  - `POST /api/v1/agent/jobs/claim`: ältesten `queued` atomar auf `running` setzen und zurückgeben, sonst 204.
  - `POST /api/v1/agent/jobs/{id}/state` `{state, session?, summary? (≤2000)}`.
  - `POST /api/v1/agent/projects` `{names: [...]}`: ersetzt die Liste.
- `id` idempotent wie bei Batches (gleiche ID und gleicher Inhalt → 200, anderer Inhalt → 409).

**Agent: `agent/tk_job.py`, Symlink `~/bin/tk-job`**
- `tk-job new <projekt> "<auftrag>" [--profil lesen|bearbeiten]` (Standard `bearbeiten`) legt einen Job an.
- `tk-job list` zeigt die letzten Jobs.
- `tk-job run` ist der Läufer: Schleife mit `claim` alle 15 s, Projektliste alle 10 min melden (Ordner in `~/repositories` mit `.git`). Läuft unter `flock`, Alex startet ihn per Cron-Wächter alle 5 Minuten (`systemd --user` gibt es auf Capella nicht).
- Projekt prüfen: Name `^[A-Za-z0-9._-]+$`, Ordner `~/repositories/<name>` mit `.git`. Sonst `failed` mit Grund.
- Ausführung: `tk_claude.run` im Projektordner, Name `Job: <projekt>`, Wartezeit 8 h. `run` bekommt dafür einen optionalen Parameter `session`, damit der Läufer die Session-ID vorher kennt und am Job speichern kann.
- Profile:
  - `lesen`: `--allowedTools Read Grep Glob`.
  - `bearbeiten`: `--permission-mode acceptEdits --allowedTools Read Grep Glob Edit Write "Bash(git status:*)" "Bash(git diff:*)" "Bash(git log:*)"`.
  - Vor den Auftrag setzen: „Du arbeitest im Repo <projekt>. Nicht committen, nicht pushen, nichts außerhalb des Repos ändern. Bei Entscheidungen fragen.“
- Höchstens ein Job gleichzeitig (Speicherlimit 1,5 GB auf Capella). Ein Job, der auf eine Antwort wartet, blockiert die Warteschlange; das ist für Version 1 akzeptiert.
- Ergebnis: `done` mit `summary` = Claudes Zusammenfassung, sonst `failed` mit Fehlertext. Die Pushes für Fertig und Fehler kommen schon von `tk-claude`.

**App**
- Bereich „Aufgaben“: Liste aus `GET /jobs` (Projekt, Auftrag gekürzt, Status, Zusammenfassung). Antippen zeigt alles. Abbrechen nur bei „wartet“.
- „Neue Aufgabe“: Projekt aus `GET /projects`, Auftragstext, Schalter „nur lesen“. Sendet `POST /jobs` mit neuer UUID.
- Verlauf: `resumed` als „Claude arbeitet weiter“ anzeigen.

## 3. Morgen-Review per Cron

- `agent/tk_morning_review.sh`: für jedes Repo in `~/repositories` mit Commits der letzten 24 Stunden (`git log --all --since=24.hours`), höchstens 5, einen Job anlegen. Quelle `cron`, Profil `bearbeiten`.
- Auftrag: „Prüfe die Commits der letzten 24 Stunden (git log, git diff). Liste Probleme (Fehler, fehlende Tests, offene TODOs). Gibt es welche, frag mich in einer Frage, welche du beheben sollst, und behebe nur diese, ohne Commit. Sonst melde ohne Frage fertig.“
- Alex richtet den Cron ein: werktags 7:40 Uhr Ortszeit.

## 4. Andere Clients: `tk-ask`

- `agent/tk_ask.py`, Symlink `~/bin/tk-ask`: `tk-ask [--name NAME] [--wait 30m] [--json] "Frage" ["Frage 2" …]`.
- Ablauf: eigene Session anlegen (`autonomous`), Batch senden, auf Entscheidung warten, Antworten ausgeben (eine Zeile je Frage, bei `--json` die Antwortliste), quittieren, Session schließen. Exit 0 bei Erfolg, 3 bei Zeitüberschreitung, 1 bei Fehler.
- Damit kann jedes LLM mit Shell-Zugriff fragen: Mistral Vibe, Codex, Skripte. Zugang wie bei `tk-claude` (`~/.config/teleklaus/agent.env`).
- Neues Dokument `docs/clients.md`:
  - **Shell:** `tk-ask`, mit Beispiel für einen Systemprompt („Wenn du eine Entscheidung brauchst, rufe `tk-ask` auf und warte auf die Antwort“).
  - **HTTP direkt** für Clients ohne Shell, z. B. KlausGPT: die Agent-Endpunkte aus `docs/api/openapi.yaml`.
  - **Später MCP:** ein MCP-Server mit dem Werkzeug `ask_operator`, der `tk-ask` kapselt.
  - **Später eigene Agent-Tokens je Client**, damit sich einzelne Clients sperren lassen.
  - Sicherheitsregel aus `agent/README.md` übernehmen: keine fremden Eingaben.

## 5. Bedienungsanleitung

`docs/bedienung.md` für Robert, auf Deutsch, ohne Technikjargon. Inhalt:
- Was ruft an und was schickt nur eine Mitteilung.
- Aufgaben starten in der App und in einer Claude-Session, mit Beispielen.
- Antworten per Sprache oder Text.
- „Nicht stören“ und „Wiederholte Anrufe“.
- Morgen-Review.
- `tk-ask` für andere LLMs.
- Was tun, wenn nichts klingelt.

Verlinken aus `README.md`.

## Tests (leicht halten)

- **Backend:** Job anlegen, Claim atomar mit zwei Aufrufen, Abbrechen nur bei `queued`, Eskalation fällig und durch `resumed` aufgehoben, nur VoIP-Geräte.
- **Agent:** Projektprüfung, Profil-Optionen, `tk-ask` mit gespieltem Dispatcher, `tk-notify`-Merkdatei.

## Rückmeldung

Antwort als Datei in `handoffs/`: Commits, Testergebnisse, Abweichungen. Erst dann spielt Alex ein; `prod` für die App nur auf Roberts Wort.
