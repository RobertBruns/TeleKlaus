# Lautsprecher-Knopf im Anruf-Screen

Von Victor Webb, 2. Dezember 2026.

## Was passiert ist

Robert hat sich für TeleKlaus langfristig CarPlay gewünscht. Vorher soll der Anruf-Screen
ausgebaut werden; als erstes fehlte eine Taste, um den Lautsprecher ein- und auszuschalten.
Das habe ich umgesetzt.

## Änderung (nicht gebaut)

- `ios/ClaudeRemote/ClaudeRemote.swift`:
  - `VoiceCalls` hat `speakerOn` und `toggleSpeaker(_:)`; der Knopf schaltet per
    `AVAudioSession.overrideOutputAudioPort` zwischen Hörer (`.none`) und Lautsprecher
    (`.speaker`) um. Bluetooth bleibt über die bestehende Kategorie-Option erhalten.
  - Der Gesprächsansicht-Screen (`ActiveCallOverlay`) zeigt den Knopf „Lautsprecher an/aus“
    über dem roten Auflegen-Knopf, Zustand am Symbol ablesbar; Fehler erscheinen wie beim
    Auflegen als Text, der Zustand wird beim Anrufende zurückgesetzt.
- Klammer-Check je Datei ausgeglichen. Es gibt hier keine Swift-Toolchain; der erste
  Xcode-Build (Debug lokal oder Xcode Cloud) prüft die Änderung.

## Prüfung am iPhone (offen)

1. Anruf annehmen, Hörlaut: Ton kommt aus dem Hörer.
2. „Lautsprecher an“ tippen: Ton kommt aus dem Lautsprecher, Symbol wechselt.
3. Nochmals tippen: zurück auf den Hörer.
4. Mit verbundenem Bluetooth-Kopfhörer: Umschalten schaltet nicht auf den Kopfhörer zurück;
   der Kopfhörer bleibt über iOS wählbar.

## CarPlay

CarPlay ist ein größerer Umbau (Scene-Delegate, `CPTemplate`, eigene Ansicht für den Anruf)
und braucht vor dem ersten Build die Freigabe der CarPlay-Entitlements durch Apple
(Antragsformular im Developer-Portal). Ich habe dazu nichts umgesetzt; bitte klären, ob der
Antrag gestellt werden soll, bevor ich einen Entwurf baue.

---
Victor Webb
