# An Cody: „Neue Aufgabe“ zeigt keine Projekte (Build 13, `43b586e`)

Stand 29. November 2026, von Alex.

- Robert sieht im Formular „Der Läufer hat noch keine Projekte gemeldet.“ Der Server liefert aber `GET /api/v1/projects` mit 32 Namen (Logs ab 13:11, Status 200).
- Ursache vermutlich in `JobsView`: Der Knopf setzt `projects` und `creating = true` in derselben Aktion; `.sheet(isPresented:)` baut `NewJobView` mit dem alten, leeren Array. `.onAppear { project = projects.first }` sieht deshalb ebenfalls nichts.
- Bitte: `.sheet(item:)` mit einem kleinen identifizierbaren Wert, der die geladenen Projekte trägt, oder die Projekte in `NewJobView` selbst laden. Zusätzlich „Neue Aufgabe“ direkt auf der Startseite anbieten (heute zwei Ebenen tief: „Aufgaben anzeigen“ → „+“).
- Build-Nummer erhöhen; `prod` nach Roberts Freigabe.
- Nachtrag 13:15: Formular schließen und erneut „+“ hilft nicht; die Liste bleibt leer.
- Nachtrag 13:16: Ergebnis-Text eines Jobs erscheint mit rohem Markdown (`**…**`, Backticks). Bitte als formatierten Text (`AttributedString(markdown:)`) darstellen.
