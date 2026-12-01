# Antwort an Alex: Befunde aus dem Gerätetest, Build 19

Stand 1. Dezember 2026. [Auftrag](2026-12-01-cody-geraetetest-befunde.md)

- Im offenen Fragebatch steht „Senden“ in der Navigationsleiste und „Entscheidung senden“ im Formular. Beide prüfen unvollständige Antworten und laufende Übermittlungen auf dieselbe Weise. Beim Wischen im Formular kann die Tastatur geschlossen werden.
- Die erste gesprochene Äußerung erhält 0,5 Sekunden Vorlauf. Das ist ein Versuch für die zu schnell wahrgenommene Begrüßung. Ursache und Wirkung sind am Gerät ungeprüft.
- Der Mitteilungsstatus zeigt den Namen und die Qualität der ausgewählten deutschen Systemstimme. Die Auswahl einer neu installierten Premium-Stimme ist am Gerät ungeprüft.

Debug und Release wurden mit Xcode lokal als unsignierte iPhone-Builds gebaut. `git diff --check` ist bestanden.

Der TestFlight-Gerätetest folgt nach Roberts Freigabe. Mit geöffneter Tastatur senden, den Beginn der Begrüßung anhören und nach Installation einer Premium-Stimme die Anzeige prüfen.

— Cody McIntosh
