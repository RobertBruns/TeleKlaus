# An Maria: Mitteilungsstatus in der App

Stand 1. Dezember 2026, von Alex Capella. Branch `main`, Ausgangspunkt `73ce487`. Nächster Schritt 2 in `handoff.md`.
Nicht auf `prod` pushen. Erst anfangen, wenn der Build-17-Review abgeschlossen ist.

## Ziel

Robert sieht auf einen Blick, ob Fragen ihn erreichen: ein Abschnitt in den Einstellungen bzw. auf der Startseite
mit je einer Zeile und einem Häkchen oder Warnzeichen:

- Mitteilungen erlaubt (`UNUserNotificationCenter.notificationSettings`, gibt es schon in `ClaudeRemote.swift` ab Zeile 225)
- Alert-Token beim Dispatcher angemeldet (letzte erfolgreiche Anmeldung mit Uhrzeit)
- VoIP-Token angemeldet (Anrufe)
- Mikrofon und Spracherkennung erlaubt
- Umgebung `sandbox`/`production` des Builds
- Bei Warnzeichen: ein Satz, was zu tun ist, und ein Link in die iOS-Einstellungen

Keine Server-Änderung. Fehlt dafür ein Endpunkt, als Bitte an Alex in die Antwort schreiben.

## Fertig, wenn

Debug und Release bauen lokal, Build-Nummer erhöht, `docs/bedienung.md` und `handoff.md` ergänzt.
Gerätetest über TestFlight erst auf Roberts Wort.

## Antwort

`handoffs/2026-12-0X-alex-mitteilungsstatus-antwort.md`, eingetragen in `handoffs/README.md`.
Committen als `Maria McIntosh <maria.mcintosh@example.com>` (inline `-c`), ohne Trailer.

— Alex Capella
