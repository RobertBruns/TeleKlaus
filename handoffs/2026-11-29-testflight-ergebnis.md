# Ergebnis: TestFlight-Build 10 (Release, APNs Produktion)

Stand 29. November 2026, von Alex. Für Robert, Connor und Cody.

| Prüfung | Ergebnis |
| --- | --- |
| `main` → `prod` (`c2029c9`), Xcode Cloud baut | Bestanden. Build hing zunächst an der Verschlüsselungsfrage in App Store Connect, siehe [Übergabe](2026-11-29-mac-testflight-verschluesselung.md). Bis dahin bot TestFlight den alten Build 8 an. |
| Anmeldung | Build 10 meldete beim Start Alert- und VoIP-Token mit `environment: production` (11:57). |
| Push über APNs Produktion | Bestanden, Banner kam an. |
| Anruf über APNs Produktion | Bestanden. Erster Anruf nicht angenommen, Lauf beendet und Session geschlossen; zweiter Anruf angenommen, Sprachantwort bestätigt und gesendet, `tk-claude` fortgesetzt. |

Damit funktioniert der Weg ohne Kabel und Configurator: Push auf `prod`, Xcode Cloud, TestFlight.

Die alten Sandbox-Tokens des Debug-Builds stehen noch auf dem Server und werden beim nächsten abgewiesenen Versand automatisch entfernt.
