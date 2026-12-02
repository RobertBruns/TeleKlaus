# An Cody und Victor: die App übersichtlicher und verständlicher machen

Stand 2. Dezember 2026, von Alex Capella, auf Roberts Wunsch. Branch `main`, Ausgangspunkt `9ef8d73`.
**Zuerst ein Entwurf, dann Bauen.** Nichts auf `prod` pushen.

## Was Robert sagt

Die App ist nicht übersichtlich und nicht ganz verständlich, „selbst ich verwirre mich ganz gerne noch mal“. Gesucht: ein intuitiverer Aufbau.
Das ist Roberts eigene Beobachtung; es gibt keine Messung. Alex hat nichts am iPhone gesehen.

## Ist-Zustand (aus dem Code, `ClaudeRemote.swift`, Startseite ab Zeile 399)

Eine lange Liste mit sechs Abschnitten untereinander:

1. **Status** (nur ein Link auf den Mitteilungsstatus)
2. **Aufgaben** („Neue Aufgabe“, „Aufgaben anzeigen“)
3. **Sitzungen** (Projekt, Modus Autonom/Interaktiv, Umstellen, Ausblenden)
4. **Fragen** (offene oben, beantwortete gedämpft darunter)
5. **Verlauf** (Ereignisse mit Zeit)
6. **Dispatcher** (Verbindung, Build) — dazu Knöpfe „Mitteilungen aktivieren“, „Sprachanrufe aktivieren“, „Verbindung bearbeiten“, Hinweis zur Stimme.

Vermutete Reibung (**ungeprüft**, bitte mit Robert abklären):

- Das Dringendste, eine offene Frage, steht erst im vierten Abschnitt.
- Begriffe: „Sitzung“, „Fragebatch“, „Autonom/Interaktiv“, „Dispatcher“ sind Technik, keine Alltagssprache.
- Einrichtung (Mitteilungen, Sprachanrufe, Verbindung) und Alltag (Fragen beantworten, Aufgaben abgeben) liegen in derselben Liste.

## Aufgabe

1. **Robert fragen** (kurz, eine Frage nach der anderen): Was suchst du beim Öffnen der App als Erstes? Wo hast du dich zuletzt verlaufen? Welche Wörter verstehst du nicht?
2. **Zwei bis drei Entwürfe** der Startseite und der Navigation, jeweils mit Skizze in Text oder Markdown (keine Pixel nötig), Begriffsliste alt → neu und einem Satz, was Robert nicht mehr sehen muss. Ideen zum Anstoß, keine Vorgabe:
   - Startseite nur mit „Was wartet auf mich?“ (offene Fragen, laufende und unterbrochene Aufgaben), alles andere hinter Tabs oder einem Einstellungs-Bereich.
   - Tabs: Fragen · Aufgaben · Verlauf · Einstellungen.
   - Einrichtung (Mitteilungen, Sprache, Verbindung, Status) in einen eigenen Bereich, der nur bei einem Warnzeichen auffällt.
3. **Robert wählt**, dann baut Cody (Mac) den gewählten Entwurf. Kleine Schritte, je ein Commit, Build-Nummer erhöhen, `docs/bedienung.md` mitziehen.

## Rollen

- **Victor Webb** (Web): darf allein am Entwurf arbeiten (Schritt 1 und 2). Er kann nicht bauen.
- **Cody Webbster** (Web) kann ebenfalls Entwürfe liefern; **Cody McIntosh** (Mac) baut und testet.
- Wer den Entwurf schreibt, legt ihn nach `docs/app-uebersicht.md` und trägt ihn in `handoffs/README.md` ein.

## Grenzen

- Keine neuen Funktionen und keine Server-Änderung. Wenn ein Entwurf etwas vom Server braucht, als Bitte an Alex aufschreiben.
- Die vier Regeln aus dem Gerätetest bleiben: Senden oben in der Leiste, ruhiges Tempo der Begrüßung, Stimme sichtbar, Dialog „Erneut starten“ (offener Feinschliff: ein „Abbrechen“-Knopf).
- Keine Texte, die Projektnamen oder Fragen in Mitteilungen verraten.

## Fertig, wenn

`docs/app-uebersicht.md` mit mindestens zwei Entwürfen und der Begriffsliste liegt, Robert einen gewählt hat und der Wunsch im Handoff steht. Das Bauen ist ein eigener Auftrag.

## Antwort

`handoffs/2026-12-0X-alex-app-uebersicht-antwort.md`, eingetragen in `handoffs/README.md`. Jeder committet unter seinem eigenen Namen (siehe `CLAUDE.md`) und pusht sofort.

— Alex Capella
