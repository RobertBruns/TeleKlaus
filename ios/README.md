# Claude Remote für iOS

`ClaudeRemote.xcodeproj` öffnen. Das Target erfordert iOS 17. Für die Geräteprüfung im Target das eigene Signing Team und eine eindeutige Bundle-ID setzen. Dieselbe App-ID im Apple Developer Account für Push Notifications freischalten und ein passendes Provisioning Profile wählen. Debug verwendet APNs Development, Release APNs Production. Der Dispatcher benötigt zum Profil passende Umgebung, Bundle-ID als Topic, Team-ID, Key-ID und einen privaten APNs-Schlüssel. [Apple APNs-Registrierung](https://developer.apple.com/documentation/UserNotifications/registering-your-app-with-apns)

Auf dem iPhone die HTTPS-Adresse und das Benutzer-Token eingeben, verbinden und Mitteilungen aktivieren. Einen Batch erzeugen und prüfen, ob Antippen der Mitteilung nach Authentifizierung den passenden Batch öffnet. Das Benutzer-Token liegt im gerätegebundenen Schlüsselbund. Textbetrieb ist auch über die Fragenliste verfügbar.

Bei bereits erteilter Berechtigung fordert die App bei jedem Start den APNs-Token erneut an. Sie meldet jeden von iOS zurückgegebenen Token beim Dispatcher, auch wenn er gleich geblieben ist. Kommt der Token vor dem Verbinden an, wird er beim Verbinden gemeldet. Für den Gerätetest die App aktualisieren und starten, ohne erneut „Mitteilungen aktivieren“ zu wählen. Einen normalen Test-Push bei offener App und einen im Hintergrund auslösen. Bei offener App sind Banner und Ton gemäß iOS-Einstellungen vorgesehen.
# TeleKlaus

## Sprachanrufe lokal testen

Im Debug-Build nach dem Verbinden **Sprachanrufe aktivieren** und Mikrofon sowie Spracherkennung erlauben. Fragebatches werden erst nach Bestätigung aller Antworten gesendet. Bei einer wartenden interaktiven Session sagt TeleKlaus nur an, welches Projekt wartet.

Für den Simulator die App mit dem Startargument `-TeleKlausVoiceTest` starten und **Sprachtest** antippen. Der Test nutzt eine Beispielfrage und braucht keine Dispatcher-Verbindung. PushKit und das Klingeln bei gesperrtem iPhone werden am Gerät geprüft.

`ios/scripts/archive-device.sh` erzeugt ein Debug-Archiv und exportiert eine Development-IPA mit APNs Sandbox. Bei manueller Signierung `TELEKLAUS_PROFILE_PATH` für die App und `TELEKLAUS_CALL_ACTIVITY_PROFILE_PATH` für `com.paulmakesstuff.teleklaus.callactivity` angeben. Beide Profile müssen das Zielgerät und dasselbe Entwicklungszertifikat abdecken. Das Skript signiert zuerst die Erweiterung und dann die App. Die IPA über Apple Configurator installieren.

Für einen persönlichen TestFlight-Build kann die Anruffunktion in Release mit `SWIFT_ACTIVE_COMPILATION_CONDITIONS=TELEKLAUS_PERSONAL_CALLS` und `VOICE_INFOPLIST_FILE=ClaudeRemote/Info.plist` aktiviert werden. Release verwendet APNs Production.

Wenn iOS TeleKlaus während eines angenommenen Anrufs öffnet, zeigt die App die Gesprächsansicht mit Dauer und **Auflegen**. Ist TeleKlaus im Vordergrund, startet es eine Live-Aktivität für Sperrbildschirm und Dynamic Island. Bei Annahme im Hintergrund beginnt sie, sobald TeleKlaus während des Anrufs in den Vordergrund kommt.
