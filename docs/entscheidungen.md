# Entscheidungen

Robert hat entschieden, Stand 29. November 2026. Begründungen und Belege stehen in den verlinkten Übergaben.

| Datum | Entscheidung | Warum |
| --- | --- | --- |
| 24.11. | Dispatcher auf Styx unter `teleklaus.rand.uber.space`, Agent auf Capella | Trennung von Claude-Sitzungen und Dienst; Speicherlimit auf Capella |
| 24.11. | `tk-claude` als Ersatz für `claude -p` in Cron-Skripten; worüber gefragt wird, steht im Prompt des Skripts | Die feste Anweisung bleibt nachsichtig, sonst fragt Claude zu viel |
| 24.11. | Interaktive Sitzungen melden Wartezustände nur (Hook `tk-notify`), geantwortet wird in der Claude-App | Keine Eingabe in laufende Sitzungen (Regel im Handoff) |
| 24.11. | Anruf per CallKit mit Sprache auf dem iPhone (Variante B), nur persönliche Builds; Variante A (Sprache auf dem Server) vor App-Store-Verteilung | Schnell nutzbar; Apple-Richtlinie für PushKit |
| 27.11. | Arbeitszweig `main`, `prod` nur auf Roberts Wort (startet Xcode Cloud); `dev` gelöscht | Keine unnötigen Cloud-Builds |
| 27.11. | Anrufe nur für Fragen (`question`); wartende Sitzungen nur Push | Sonst klingelt jede Rückfrage jeder Sitzung |
| 27.11. | Kein `tk-claude` für Skripte mit fremden Eingaben; die imagePipeline bleibt bei `claude -p` | Präparierte Inhalte könnten Anrufe mit untergeschobenen Fragen auslösen |
| 29.11. | „Nicht stören“ bleibt maßgeblich, kein eigener Fokus-Code | iOS filtert die Anrufe; nur „Wiederholte Anrufe“ innerhalb von 3 Minuten kommen durch ([Befund](../handoffs/2026-11-29-fokus-befund.md)) |
| 29.11. | Rollen: Alex Server, Agent, Styx; Connor und Cody App und Builds; Robert entscheidet ([ZUSAMMENARBEIT.md](../ZUSAMMENARBEIT.md)) | Keine Doppelarbeit |
| 29.11. | Wartende Sitzung ruft nach 10 Minuten an (Eskalation); Jobs per App, `tk-job` (Capella und Mac über SSH); Morgen-Review werktags 7:40; `tk-ask` für andere Clients | Aufgaben abgeben statt Sitzungen offen halten |
| 29.11. | Höchstens ein Job gleichzeitig; Jobs ändern Dateien, committen aber nicht | Speicherlimit; Robert prüft Änderungen selbst |
| 29.11. | Andere Rechner und Cloud-Umgebungen nur mit eigenem, eingeschränktem Client-Zugang (`jobs` oder `ask`); angelegt nur auf Roberts Wunsch | Volles Agent-Passwort bleibt auf Capella |
| 29.11. | TeleKlaus im Alltag nutzen; nächste Verbesserungen siehe [handoff.md](../handoff.md) | Kernabläufe sind am iPhone getestet |
| 30.11. | `tk-claude` weist Claude an, die Aufgabe vorauszuplanen und alle absehbaren Fragen in einer Runde zu stellen (bis zu zehn); später nur Unvorhersehbares | Weniger Anrufe; eine Anruf-Pause auf dem Server ist vorerst nicht nötig |
| 30.11. | Anrufe natürlicher: Claude formuliert Fragen fürs Ohr (`tk-claude`), die App bekommt Begrüßung mit Namen, Überleitungen, abwechselnde Bestätigungen, „Wiederhol bitte“ und „Überspringen“, ruhigeres Tempo | Vorgelesene Pfade und starre Sätze wirken hölzern |
| 01.12. | Mitteilungstext je Ereignis: „Claude hat eine Frage“, „Claude wartet auf dich“, „Claude ist fertig“, „Claude meldet einen Fehler“; sonst „Neue Aktivität“. Kein Projektname, kein Fragetext | Der Alert sollte sagen, worum es geht, ohne Inhalte durch Apples Server zu schicken |
