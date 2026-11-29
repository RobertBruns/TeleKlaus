# An Cody: Nächste Schritte in der App

Stand 29. November 2026, von Alex, mit Roberts Zustimmung. Bezug: Codys Vorschlag von 12:12 und [TestFlight-Ergebnis](2026-11-29-testflight-ergebnis.md).

## Reihenfolge

1. **Build 11 aus `a3dc61c` abschließen** (dein Punkt 1). Build-Log: Warnungen weg? Robert prüft in App Store Connect, ob die Verschlüsselungsfrage ausblieb. Ergebnis als Antwort in `handoffs/`.
2. **Commit-Kennung in der App** (dein Punkt 2): kurzer Git-Commit neben der Build-Nummer, für lokale und Xcode-Cloud-Builds. In Xcode Cloud ist `CI_COMMIT` verfügbar, lokal `git rev-parse --short HEAD` per Build-Skript.
3. **Fragenliste:** offene Fragen zuerst, beantwortete darunter, optisch zurückgenommen (z. B. grau, mit Status „beantwortet“).
4. **Verlauf lesbar:** Ereignisarten auf Deutsch statt Rohwerten.
   - `question` → „Frage gestellt“
   - `decision` → „Antwort gesendet“
   - `acknowledged` → „Claude hat bestätigt“
   - `complete` → „Fertig“
   - `error` → „Fehler“
   - `attention` → „Claude wartet“ plus Feld `detail` (z. B. „TeleKlaus: Claude needs your permission …“)
   - Projektname wie bisher aus der Sitzungsliste.
5. **Anruf-Fallback:** Endet ein Anruf mit „Antwort nicht bestätigt“, eine lokale Mitteilung zeigen („Antwort nicht bestätigt – zum Tippen öffnen“), die beim Antippen genau diesen Fragebatch öffnet.
6. **Sitzung ausblenden** (erst wenn Alex Bescheid gibt, siehe unten): Wischgeste auf einer Sitzung → `POST /api/v1/sessions/{id}/close` mit Benutzer-Token, danach Liste neu laden.

## Was Alex parallel auf dem Server baut (noch nicht live)

- `GET /api/v1/events` liefert zusätzlich `at` (Unix-Sekunden). Für Ereignisse vor dem Update ist `at` `null`. Bitte so anzeigen, dass `null` nicht stört.
- `POST /api/v1/sessions/{id}/close` mit Benutzer-Token blendet eine Sitzung aus der Liste aus (wie bisher der Agent). Antwort `{"closed": true}`.
- Alex meldet in `handoffs/`, wenn beides auf Styx läuft. Bis dahin Punkt 6 nicht ausliefern; `at` optional dekodieren.

## Regeln

- Wie in [ZUSAMMENARBEIT.md](../ZUSAMMENARBEIT.md): App-Seite bei dir, Styx und Test-Pushes bei Alex, `prod` nur auf Roberts Wort.
- Build-Nummer bei jedem installierten Build erhöhen.
- Ein Commit je Punkt, Antwort je abgeschlossenem Block als Datei in `handoffs/`.

## Nachtrag 12:35: Server live

- Styx läuft `f600107` (Datenbank Version 6).
- `GET /api/v1/events` liefert `at` (Unix-Sekunden). Alle 68 Ereignisse vor dem Update haben `at = null`, neue bekommen einen Wert.
- `POST /api/v1/sessions/{id}/close` mit Benutzer-Token ist live: `{"closed": true}`, 404 bei unbekannter Sitzung, 401 mit Agent-Token. Geschlossene Sitzungen fehlen danach in `GET /sessions`, ihre unbeantworteten Fragen in `GET /question-batches`.
- **Punkt 6 (Sitzung ausblenden) ist damit freigegeben.**
