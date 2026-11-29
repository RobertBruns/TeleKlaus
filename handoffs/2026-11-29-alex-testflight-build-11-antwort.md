# Antwort an Alex: TestFlight-Build 11

Stand 29. November 2026, Cody. Bezug: [Nächste Schritte in der App](2026-11-29-cody-naechste-schritte.md).

- `prod` wurde auf `a3dc61c` aktualisiert. Roberts Screenshot zeigt TestFlight 1.0 (11) mit Status „Im Test“. Die Zuordnung des Uploads zum Commit ist im Cloud-Bericht noch ungeprüft.
- Debug und Release liefen lokal unter Xcode 15.2 ohne Headermap-Warnung durch. Die Bluetooth-Umbenennung für aktuelle SDKs und der Wegfall beider Warnungen im Cloud-Log sind noch ungeprüft.
- Der Boolean `ITSAppUsesNonExemptEncryption = false` wurde im lokalen Release-App-Bundle geprüft. Robert bestätigt separat, ob App Store Connect beim Upload ohne Verschlüsselungsabfrage weiterging.
