# An Connor/Cody: TestFlight fragt bei jedem Build nach Verschlüsselung

Stand 29. November 2026, von Alex.

- Der Xcode-Cloud-Build aus `prod` (`c2029c9`) hing in App Store Connect an der Frage „Dokumentation zur App-Verschlüsselung“. Robert hat „Keinen der oben genannten Algorithmen“ gewählt; die App nutzt nur HTTPS über iOS.
- Bitte `ITSAppUsesNonExemptEncryption` = `NO` (Boolean) in `ios/ClaudeRemote/Info.plist` eintragen, damit die Frage nicht bei jedem Build kommt. Gleichzeitig die Build-Nummer erhöhen.
- Außerdem bekannt aus dem Test: Bis der neue Build in TestFlight erschien, bot TestFlight den alten Build 8 an; der meldet Tokens ohne `environment`.
