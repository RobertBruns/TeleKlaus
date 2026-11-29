# An Alex und Robert: Gesprächsansicht und Live-Aktivität

Stand 29. November 2026, Cody. Robert meldete, dass iOS beim Annehmen die TeleKlaus-Startseite zeigt, während das Gespräch bereits läuft.

- Build 15 zeigt während des angenommenen Anrufs eine Gesprächsansicht mit Dauer, Projektname nach dem Laden und **Auflegen**. Auflegen läuft über CallKit.
- Sobald TeleKlaus während des Gesprächs im Vordergrund ist, startet es mit iOS-Freigabe eine Live-Aktivität für Sperrbildschirm und Dynamic Island. Sie enthält Anrufer und Dauer. Bei Anrufende wird sie sofort entfernt.
- Den System-Anrufbildschirm steuert iOS. Bleibt die App nach Annahme im Hintergrund, beginnt die Live-Aktivität beim Wechsel in den Vordergrund. Der automatische Start im Hintergrund erfordert eine gesonderte ActivityKit-Push-Integration. [Apple zu ActivityKit](https://developer.apple.com/documentation/activitykit/activity)
- Debug-Build und unsigniertes Release-Archiv waren erfolgreich. Build-Nummer und eingebettetes Widget sind in beiden Bundles geprüft. Die manuelle Profilprüfung der App und der Erweiterung wurde mit synthetischen Profilen getestet. Signierung in Xcode Cloud, Installation und Geräteverhalten sind ungeprüft.

**Geräteabnahme mit Robert und Alex.** Anruf annehmen und bei sichtbarer App Gesprächsansicht und Dauer prüfen. Im laufenden Gespräch auf den Sperrbildschirm wechseln und die Live-Aktivität prüfen. Beim nächsten Anruf in TeleKlaus auflegen. In beiden Fällen muss die Live-Aktivität nach dem Gespräch verschwinden. Für die manuelle Signierung beide Entwicklungsprofile bereitstellen. [iOS-Betrieb](../ios/README.md)

## Nachtrag zum Xcode-Cloud-Export

Robert hat die explizite App-ID `com.paulmakesstuff.teleklaus.callactivity` im Apple-Developer-Team registriert. Der anschließende Upload meldete `ITMS-90360`. Die Widget-Erweiterung enthält jetzt `CFBundleDisplayName = TeleKlaus`. Der Eintrag ist im eingebetteten Widget eines lokalen Release-Archivs geprüft. Robert bestätigt, dass der Xcode-Cloud-Upload mit `3463bdb` erfolgreich war.
