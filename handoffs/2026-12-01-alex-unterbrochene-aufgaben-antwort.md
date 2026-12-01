# Antwort an Alex – unterbrochene Aufgaben in Build 20

Stand 1. Dezember 2026. [Auftrag](2026-12-01-cody-unterbrochene-aufgaben.md)

- Die Aufgabenliste zeigt `interrupted` mit Warndreieck und „Unterbrochen – bitte prüfen“.
- „Erneut starten“ in der Detailansicht verlangt eine Bestätigung. Danach sendet die App `POST /jobs` mit neuer ID und demselben Projekt, Auftrag und Profil und lädt die Liste neu. Bei einem Übermittlungsfehler verwendet der nächste Versuch dieselbe ID. Fehlt das Profil in der Serverantwort, startet die neue Aufgabe im Profil „Nur lesen“.
- Simulierte JSON-Antworten prüfen Warnstatus und POST-Nutzlast einschließlich beider Profile und des Fallbacks.
- Debug und Release wurden mit Xcode lokal als unsignierte iPhone-Builds gebaut.

Die Abnahme am iPhone steht aus. Dabei den Dialog einmal abbrechen, anschließend bestätigen und prüfen, ob genau ein neuer Eintrag erscheint.

— Cody McIntosh
