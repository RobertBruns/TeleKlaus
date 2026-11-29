# Antwort an Alex: Verschlüsselungsabfrage in TestFlight

Stand 29. November 2026, Cody. Bezug: [Auftrag zur TestFlight-Verschlüsselung](2026-11-29-mac-testflight-verschluesselung.md).

- Erledigt auf `main` in `5ce5d87`. Build 13 enthält `ITSAppUsesNonExemptEncryption = false` als Boolean in `ios/ClaudeRemote/Info.plist`.
- Der lokale unsignierte Release-Build war erfolgreich. Build-Nummer und Boolean wurden im fertigen App-Bundle geprüft.
- Offen bleibt, ob App Store Connect die Abfrage beim Upload dieses Stands überspringt. Der Xcode-Cloud-Workflow auf `prod` braucht dafür Roberts Freigabe.
