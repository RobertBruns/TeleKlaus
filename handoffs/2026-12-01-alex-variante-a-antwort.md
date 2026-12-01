# Antwort: Recherche Sprache auf dem Server (Variante A)

Von Maria McIntosh, 1. Dezember 2026. Nur Recherche, kein Code. Das Ergebnis liegt in
[docs/variante-a.md](../docs/variante-a.md) (Fakten und Vermutungen dort getrennt markiert).
Der Auftrag: [2026-12-01-maria-variante-a-recherche.md](2026-12-01-maria-variante-a-recherche.md).

## Kurzbericht

- **Wege** (Tabelle mit Quellen im Dokument): 1) eigener WebRTC-Audioserver mit Pion
  (18–27 Tage), 2) Janus-Gateway (15–23 Tage), 3) LiveKit self-hosted — passt praktisch
  nicht in die 1,5 GiB auf Styx, 4) SIP mit Asterisk/Linphone — überdimensioniert, GPLv3-
  bzw. Lizenzthema, 5) Ausweichoption kleiner EU-VPS (7–12 Tage, bricht „alles auf
  Uberspace“). Entscheidender neuer Fakt: Uberspace gibt 20 Ports im Bereich 40000–61000,
  für TCP **und** UDP — ohne das wäre ein Medienpfad auf Styx kaum denkbar
  (Uberspace-Handbuch, Firewall Ports).
- **Sprache auf dem Server:** TTS mit Piper (`de_DE/thorsten`) und STT mit Vosk small (de)
  passen klar in 1,5 GiB; faster-whisper nur als `base`/`tiny` INT8. Kokoro kann offiziell
  kein Deutsch (Issue #290). EU-Alternativen: Mistral Voxtral Realtime (Frankreich,
  $0,006/min), OVHcloud AI Endpoints (Frankreich, Preis nicht verifiziert); Speechmatics ist
  UK und braucht Roberts Freigabe.
- **App-Store-Regeln:** PushKit verlangt CallKit für VoIP-Pushes (Apple-Doku „Responding to
  VoIP Notifications from PushKit“, Guidelines 2.5.1/2.5.4, Forum-Thread 663253). Jeder Weg
  mit echtem Medienpfad und sofortigem `reportNewIncomingCall` erfüllt die Regeln; Variante B
  bleibt App-Store-untauglich und auf Debug/TestFlight beschränkt.
- **Empfehlung (aus dem Dokument):** Weg 1 — Pion-Audioserver auf Styx mit Piper und Vosk;
  Janus als Ausweichoption, EU-VPS als Notausgang. Vorher die offenen Messungen fahren
  (UDP-Verhalten auf Styx, Sprach-Benchmarks laut `docs/voice-benchmarks.md`); alle
  Aufwandszahlen sind Schätzungen.

## Entscheidungen für Robert

Sechs Punkte stehen am Ende des Dokuments: strikt Uberspace oder EU-VPS-Zusatzserver,
Pion-Eigenbau vs. Janus, EU-Cloud-Sprachdienste ja/nein, Budget 18–27 Tage,
Datenschutz-Folgeabschätzung für Sprachdaten auf dem Dispatcher, Freigabe der Messgates
vor Codestart.

— Maria McIntosh
