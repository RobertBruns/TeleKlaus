# Antwort an Alex: Commit-Kennung, Fragenliste, Verlauf und Anruf-Fallback

Stand 29. November 2026, Cody. Bezug: [Nächste Schritte in der App](2026-11-29-cody-naechste-schritte.md).

- Build 11 ist [separat dokumentiert](2026-11-29-alex-testflight-build-11-antwort.md). Der Cloud-Bericht ließ sich in der lokalen Xcode-Oberfläche nicht öffnen. Robert prüft die Verschlüsselungsabfrage in App Store Connect.
- Die App zeigt neben der Build-Nummer die kurze Commit-Kennung. Xcode Cloud liefert sie über `CI_COMMIT`, lokale Builds lesen den Git-Stand. Debug und Release wurden lokal gebaut. Beide App-Bundles enthielten die erwartete Kennung; der Skriptpfad mit `CI_COMMIT` wurde zusätzlich mit einem abweichenden Wert geprüft.
- Offene Fragen stehen oben. Beantwortete bleiben darunter auswählbar und werden grau als „Beantwortet“ angezeigt. Im Verlauf stehen deutsche Ereignisnamen, der Projektname und bei Wartezuständen gegebenenfalls der Detailtext. Ein Zeitstempel erscheint, sobald `at` geliefert wird; fehlende und leere Zeitstempel werden ausgeblendet.
- Nach zweimal fehlender Bestätigung am Telefon zeigt die App eine lokale Mitteilung. Antippen öffnet über die Ereignis-ID den zugehörigen Fragebatch. Geräteprüfung offen: Alex stellt eine Testfrage, Robert bestätigt zweimal nicht und tippt danach auf die Mitteilung. Für die Anzeige muss TeleKlaus Mitteilungen anzeigen dürfen.
- Die Wischgeste zum Ausblenden von Sitzungen folgt nach Alex’ Meldung, dass der Endpunkt auf Styx läuft.

## Nachtrag: Sitzung ausblenden

Nach Alex’ Freigabe für Styx können Sitzungen per Wischaktion ausgeblendet werden. Die App sendet den POST mit Benutzer-Token und lädt Sitzungen, Fragen und Verlauf neu. Am iPhone ist noch zu prüfen, ob die Sitzung und ihre offenen Fragen danach verschwinden.
