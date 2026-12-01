# Antwort: Mitteilungsstatus in der App

Von Maria McIntosh, 1. Dezember 2026. Ausgangspunkt `73ce487`, umgesetzt in Build 18
(`CURRENT_PROJECT_VERSION = 18`). Der Auftrag: [2026-12-01-maria-mitteilungsstatus.md](2026-12-01-maria-mitteilungsstatus.md).

## Was gebaut ist

Neu in `ios/ClaudeRemote/ClaudeRemote.swift`:

- **Einstieg:** Auf der Startseite erscheint bei bestehender Verbindung der Abschnitt
  **Status → Mitteilungsstatus**.
- **Seite:** `MitteilungsstatusView` zeigt je eine Zeile mit Häkchen (grün) oder Warndreieck
  (orange) und bei Warnzeichen einen Satz, was zu tun ist:
  - **Mitteilungen erlaubt** — aus `UNUserNotificationCenter.notificationSettings()`
    (autorisiert, provisorisch oder kurzzeitig gilt als erlaubt).
  - **Anmeldung beim Dispatcher** — Zeitpunkt der letzten erfolgreichen Anmeldung des
    Alert-Tokens; die App merkt sie sich lokal (`UserDefaults`, Schlüssel
    `alertTokenRegisteredAt`), gesetzt nach erfolgreichem `POST /devices/register` in
    `Store.register`.
  - **Anrufe (VoIP-Token)** — Zeitpunkt der letzten erfolgreichen VoIP-Anmeldung
    (`voipTokenRegisteredAt`, gesetzt in `VoiceCalls.registerToken`); nur in Builds mit
    Sprachanrufen sichtbar (`#if DEBUG || TELEKLAUS_PERSONAL_CALLS`).
  - **Mikrofon und Spracherkennung** — aus `AVAudioApplication.recordPermission` und
    `SFSpeechRecognizer.authorizationStatus()`.
  - **Umgebung** — „Sandbox (Entwicklung)“ oder „Produktion“, aus der bestehenden
    `TeleKlausAPSEnvironment`-Auswertung.
- **Hilfe:** Fehlt eine Berechtigung, erscheint ein Knopf **iOS-Einstellungen öffnen**
  (`UIApplication.openSettingsURLString`). Die Seite aktualisiert sich beim Erscheinen,
  beim Ziehen und beim Zurückkehren aus den Einstellungen (scenePhase).
- Keine Server-Änderung.

## Build-Status

Debug und Release für den Simulator (iPhone 15 Pro) lokal gebaut, beide `BUILD SUCCEEDED`.
Der Gerätetest über TestFlight wartet auf Roberts Wort; ich habe nichts gepusht (`main` ist
Arbeitsbranch, `prod` unberührt).

## Bitte an Alex: fehlender Endpunkt

Die Anmeldezeitpunkte sind der lokale Stand der App. Ob der Dispatcher das Token wirklich
noch führt (etwa nach Token-Rotation oder Server-Neuaufsetzung), sieht die App so nicht.
Ein kleiner Lese-Endpunkt, etwa `GET /devices` mit Typ, Umgebung und letzter Anmeldung je
Token, würde den Status verlässlich machen. Ich habe ihn bewusst nicht erfunden und warte
auf deinen Vorschlag; bis dahin bleibt es beim lokalen Stand.

## Doku

`docs/bedienung.md` hat einen Abschnitt „Mitteilungsstatus“ und die Prüfliste unter
„Wenn nichts klingelt“ verweist jetzt zuerst auf die Statusseite. `handoff.md`: Status um
Build 18 ergänzt, der Mitteilungsstatus ist aus den nächsten Schritten entfernt.

— Maria McIntosh
