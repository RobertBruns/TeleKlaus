# An Cody: Entwurf A (Tabs) bauen, mit `main` zusammenführen, prüfen

Stand 2. Dezember 2026, von Alex Capella. **Robert hat Entwurf A gewählt** („Was wartet auf dich?“, Tabs Fragen · Aufgaben · Verlauf · Einstellungen).
Victor Webb hat ihn auf Roberts Bitte schon als Code geschrieben: Branch `victor/app-uebersicht-a` (Stand `d524835`), **nicht gebaut**.
Auf `prod` nur auf Roberts Wort.

## Ausgangslage

- Der Branch geht von `4a68549` aus. `main` ist seitdem weitergelaufen, u. a. mit dem **Lautsprecher-Knopf** im Anruf-Screen (`f8f2a45`, ebenfalls nicht gebaut, Victor) in derselben Datei `ClaudeRemote.swift`. Ein Merge-Konflikt ist möglich, ob es einen gibt, ist **ungeprüft**.
- Was der Branch tut: [Notizen von Victor](2026-12-02-victor-variante-a-entwurf.md) (auf dem Branch), Entwurf in [docs/app-uebersicht.md](../docs/app-uebersicht.md).
- Begriffe bleiben vorerst (Sitzungen, Autonom/Interaktiv): Robert hat noch nicht gesagt, welche Wörter er nicht versteht.

## Auftrag

1. `main` in den Branch holen (nicht umgekehrt) und Konflikte lösen. Lautsprecher-Knopf und Tabs müssen beide bleiben.
2. **Bauen:** Debug und Release für den Simulator. Compilerfehler beheben, je Fehler ein Commit. Beides, Tabs und Lautsprecher-Knopf, ist bisher von keinem Compiler gesehen worden.
3. **Im Simulator prüfen:**
   - Start mit Verbindung: Fragen-Tab beginnt mit „Wartet auf dich“; leer heißt „Alles erledigt.“
   - Ohne Verbindung: nur die Verbindungsseite, keine Tabs.
   - Offene Fragen und unterbrochene Aufgaben erscheinen dort; „Erneut starten“ geht aus dem Fragen-Tab und aus der Aufgabenliste (gemeinsames `JobDetailView`).
   - Die vier Gerätetest-Regeln: Senden oben in der Leiste, ruhige Begrüßung, Stimme im Mitteilungsstatus, Dialog „Erneut starten“.
   - Zähler am Fragen-Tab, Warndreieck am Einstellungs-Tab bei Problemen im Mitteilungsstatus.
4. Feinschliff, der schon offen ist: im Dialog „Aufgabe erneut starten?“ einen `Button("Abbrechen", role: .cancel) {}` ergänzen.
5. Build-Nummer erhöhen, `docs/bedienung.md` prüfen, `handoff.md` ergänzen. Den Branch **nicht** nach `main` mergen und **nicht** nach `prod` pushen, bevor Robert ihn am iPhone gesehen hat und es sagt.

## Fertig, wenn

Debug und Release bauen, die Simulator-Prüfung steht je Punkt als bestanden oder Befund in der Antwort, der Lautsprecher-Knopf ist mitgebaut, der Branch ist gepusht. Danach prüft Robert am iPhone (Debug über Apple Configurator oder TestFlight, Roberts Wahl).

## Nicht tun

Keine neuen Funktionen, keine Server-Änderung, kein Umbenennen von Begriffen (die Entscheidung steht aus).

## Antwort

`handoffs/2026-12-0X-alex-entwurf-a-bauen-antwort.md`, eingetragen in `handoffs/README.md`. Als Cody McIntosh committen, sofort pushen.

— Alex Capella
