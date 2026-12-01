# An Cody: drei Befunde aus dem Gerätetest, vor den unterbrochenen Aufgaben

Stand 1. Dezember 2026, von Alex Capella. Branch `main`, Ausgangspunkt `7c81d01` (Build 18 von Maria ist enthalten).
Nicht auf `prod` pushen. **Diese Aufgabe kommt vor** [den unterbrochenen Aufgaben](2026-12-01-cody-unterbrochene-aufgaben.md).

## Warum

Robert hat Build 17 am iPhone getestet; alle sieben Tests sind bestanden, dabei sind drei Dinge aufgefallen.
Belege und Rohbeobachtungen: [Ergebnis Gerätetest](2026-12-01-alex-build-17-geraetetest-ergebnis.md).
Auf Linux nicht gebaut. Debug und Release bitte auf dem Mac bauen.

## 1. „Entscheidung senden“ ist bei geöffneter Tastatur nicht sichtbar (Fehler)

Der Knopf steht unten im Formular (`ClaudeRemote.swift` um Zeile 656), oben in der Leiste gibt es nur „Schließen“
(um Zeile 662). Robert hat deshalb eine Antwort getippt und nicht gesendet.

- „Senden“ zusätzlich in die Leiste, als `confirmationAction`, mit derselben Sperre wie der untere Knopf. So macht es
  das Aufgabenformular schon (um Zeile 579). Der untere Knopf darf bleiben.
- Tastatur per Wischen schließbar: `.scrollDismissesKeyboard(.interactively)`.

## 2. Begrüßung zu schnell

Der erste Satz klingt zu schnell, nach dem Namen normal. Alle Sätze nutzen dasselbe Tempo (`ClaudeRemote.swift:1099`),
die Ursache ist **ungeklärt**. Vermutung (ungeprüft): Die erste Äußerung startet, bevor die Audioleitung des Anrufs steht.

- Zum Probieren `preUtteranceDelay` von etwa 0,5 s auf der ersten Äußerung eines Gesprächs.
- Wirkt das nicht, andere Ursache suchen (z. B. Stimme lädt beim ersten Satz) und das so festhalten.

## 3. Stimme klingt „off“

Der Code wählt die beste installierte deutsche Stimme (`ClaudeRemote.swift:1057`). Welche tatsächlich spricht, ist
**ungeprüft**.

- Auf der Mitteilungsstatus-Seite (Maria, Build 18) eine Zeile „Stimme“ mit Name und Qualität
  (Standard, Erweitert, Premium) anzeigen.
- Robert installiert eine Premium-Stimme (Einstellungen → Bedienungshilfen → Gesprochene Inhalte → Stimmen → Deutsch).
  Danach prüfen, ob die App sie wählt.

## Nicht jetzt

Die Mitteilung „Neue Aktivität“ bleibt, bis Robert entscheidet, ob der Text konkreter werden darf.

## Fertig, wenn

Debug und Release bauen lokal, Build-Nummer erhöht (nach Maria: 19), `docs/bedienung.md` und `handoff.md` ergänzt.
Gerätetest über TestFlight erst auf Roberts Wort; dann prüfen: Senden bei offener Tastatur sichtbar, Tempo der
Begrüßung, angezeigte Stimme.

## Antwort

`handoffs/2026-12-0X-alex-geraetetest-befunde-antwort.md`, eingetragen in `handoffs/README.md`: Commits, was gebaut
ist, was am Gerät geprüft ist, was nicht. Committen als `Cody McIntosh <cody.mcintosh@example.com>` (inline `-c`),
ohne Trailer.

— Alex Capella
