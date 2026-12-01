# Variante A — Sprache auf dem Server, echter VoIP-Medienpfad

Stand: 1. Dezember 2026 · Recherche laut [Handoff von Alex](../handoffs/2026-12-01-maria-variante-a-recherche.md) · Nur Recherche, kein Code.

## Ausgangslage

Die Anrufe laufen als Variante B: CallKit klingelt, TTS und STT laufen auf dem iPhone. Das ist laut
`handoff.md`, Abschnitt „Unverhandelbare Regeln“, nur für persönliche Debug- und TestFlight-Builds
freigegeben (Entscheidung Robert vom 24. November 2026). Vor App-Store-Verteilung braucht es Variante A:
der Dispatcher (Uberspace-Host Styx) spricht und erkennt, das iPhone telefoniert über einen echten
Medienpfad. Kein PushKit für simulierte lokale Anrufe.

**Kennzeichnung:** Aussagen mit *(Fakt, Quelle)* sind belegt, Aussagen mit *(Vermutung)* sind meine
Einschätzung ohne eigenen Messnachweis. Sprach- und Medienpfad-Messungen fehlen bislang komplett
([docs/voice-benchmarks.md](voice-benchmarks.md): „Es liegen keine Sprachmessungen vor“).

---

## 0. Rahmenbedingungen Uberspace (Fakten, maßgeblich für alle Wege)

- Styx: cgroup v2 `memory.max` = 1.500 MiB (1,5 GiB), `cpu.max` = 3 Kerne, kein Root, kein Docker
  ([docs/feasibility.md](feasibility.md), Abschnitt „Dispatcher-Uberspace“).
- Uberspace-Firewall: Standardmäßig nur 80/443 eingehend. Pro Uberspace können **20 zusätzliche Ports**
  geöffnet werden, automatisch vergeben im Bereich 40000–61000, jeweils **für TCP und UDP**. Die
  Anwendung muss auf `0.0.0.0`/`::` lauschen.
  *(Fakt: [Uberspace-Handbuch, Firewall Ports](https://manual.uberspace.de/basics-ports/))*
- 443 gehört Apache; eigene Dienste werden per [Web-Backends](https://manual.uberspace.de/web-backends/)
  (HTTP/WebSocket-Proxy auf lokalen Ports) erreichbar gemacht. Direkte TLS-Terminierung außerhalb von
  Apache ist möglich, aber der Host-Ausweis geht dann an `*.uber.space`.
- Es gibt UberLab-Guides für TURN-Server (eturnal, coturn) und WebRTC-Anwendungen auf Uberspace —
  die Plattform ist grundsätzlich WebRTC-tauglich.
  *(Fakt: [eturnal-Guide](https://lab.uberspace.de/guide_eturnal/), [coturn-Guide](https://lab.uberspace.de/guide_coturn/), [Screego-Guide](https://lab.uberspace.de/guide_screego/))*
- **Offen (ungeprüft):** UDP-Durchsatz und Jitter auf dem Shared Host; Verhalten bei Nachbarnlast;
  Persistenz der Dienste über Neustarts (steht ebenfalls in `feasibility.md` als offenes Gate).

---

## 1. Wege für einen echten VoIP-Medienpfad zu CallKit

Voraussetzung in allen Fällen: Das iPhone hat einen **echten** Medienkanal (RTP/SRTP) zum Server. Der
Server sendet die TTS-Ausgabe als Audiospur und empfängt das Mikrofon des iPhones für die STT.

| # | Weg | Prinzip | Läuft auf Uberspace ohne Root/Docker? | App-Seite | Erfüllt PushKit/CallKit-Regeln? | Aufwand Server | Aufwand App | Bewertung |
|---|-----|---------|--------------------------------------|-----------|--------------------------------|----------------|-------------|-----------|
| 1 | **Eigener WebRTC-Server mit Pion** (Go, nur Audio, 1 Peer) | Signaling über die bestehende FastAPI (WebSocket), Medien direkt über 1 freigegebenen UDP-Port; ICE/DTLS/SRTP von Pion. TURN-Fallback über eturnal/coturn auf Uberspace (Guides vorhanden). | Ja *(Fakt für Ports/TURN-Guides; Pion braucht keinen Daemon mit Root)* *(Vermutung: RAM << 200 MiB für reines Audio)* | `GoogleWebRTC`-Pod (libwebrtc), `RTCPeerConnection` → Audio an CallKit | Ja — echter Medienpfad, Anruf wird bei Push-Empfang per `CXProvider.reportNewIncomingCall` gemeldet | **8–12 T** *(Vermutung)*: Pion-Dienst, Signaling-Anbindung, TURN, ICE-Checks, Deployment, Stabilitätstests | **10–15 T** *(Vermutung)*: libwebrtc einbinden, Audio-Session/CallKit-Gliederung, Unterbrechungen, Tests auf Gerät | Geringster Server-Footprint, volle Kontrolle, aber eigener Medienpfad-Code = Wartungsrisiko. Codebasis klein, weil nur Audio und ein Peer. |
| 2 | **Janus WebRTC-Gateway** | Ausgereifter C-Server, Plugin-Architektur (AudioBridge), kleines Footprint-Profil; Kompilieren im Home-Verzeichnis ohne Root. | Grundsätzlich ja *(Fakt: [„small footprint“ laut EuroStack-Beschreibung](https://euro-stack.com/solutions/janus-webrtc); kein offizieller Uberspace-Guide — Vermutung: Kompilieren und Betrieb im Home möglich)* | `GoogleWebRTC`-Pod, Janus-Protokoll (WebSockets) | Ja, wie Weg 1 | **5–8 T** *(Vermutung)*: Bauen ohne Root, AudioBridge-Konfiguration, Event-Handler an FastAPI, TURN | **10–15 T** *(Vermutung)*: wie Weg 1, zusätzlich Janus-Protokoll-Client | Bewährte Software statt Eigenbau; dafür Fremdcode, den wir nicht kontrollieren, und kein Uberspace-Guide als Blaupause. |
| 3 | **LiveKit (SFU, self-hosted)** | Vollständige SFU inkl. SDKs; offizielle Empfehlung für Voice-AI-Betrieb: **4 Kerne, 8 GB** pro Agent-Server. | **Nein, praktisch ausgeschlossen:** 1,5 GiB RAM auf Styx stehen gegen die 4-Kern-/8-GB-Empfehlung *(Fakt: [LiveKit-Doku](https://docs.livekit.io/deploy/custom/deployments/); die 1,5 GiB sind Fakt aus `feasibility.md`)* | LiveKit iOS SDK (relativ komfortabel) | Ja | 2–4 T — **aber der Dienst passt nicht in den RAM** *(Vermutung: evtl. Notbetrieb mit einem einzigen Audio-Peer, ungetestet)* | 5–8 T *(Vermutung)* | Nur sinnvoll, wenn der Medienpfad auf einen größeren EU-VPS ausweicht (siehe Punkt für Robert). LiveKit Cloud wird von LiveKit, Inc. (USA) betrieben → **nicht ohne Roberts Freigabe**. |
| 4 | **SIP: Asterisk/FreeSWITCH + SIP-Client** | Klassische Telefonie-Software; Server ruft App per PushKit, App antwortet mit SIP-INVITE, RTP-Medienpfad. | Theoretisch (Asterisk läuft unprivilegiert), aber: kein Uberspace-Guide, viele UDP-Ports, hohes Konfigurationsrisiko auf Shared Host *(Vermutung)* | Linphone SDK (liblinphone) mit CallKit — **GPLv3-Duallizenz: App-Store-Verteilung mit proprietärem Code braucht eine kommerzielle Lizenz von Belledonne** *(Fakt: [linphone.org](https://www.linphone.org/en/liblinphone-voip-sdk/))*, Kosten auf Anfrage | Ja | **8–15 T** *(Vermutung)*: für einen einzigen Peer-Call überdimensioniert | **10–20 T** *(Vermutung)* | Für 1:1-Audio disproportional aufwendig; Lizenzkosten und GPL-Risiko. Nur wählen, falls später echte Telefonie (PSTN) gewünscht wird. |
| 5 | **Medienpfad auf ausgelagertem EU-VPS** (z. B. Hetzner, LiveKit oder Janus) | Dispatcher bleibt auf Styx, Medien-/Speech-Server auf eigenem kleinen EU-Root-Server (ab ca. 4–5 €/Monat). | Entfällt auf Uberspace — bewusste Architektur-Ausnahme | je nach Weg 1–4 | Ja | 2–4 T (LiveKit auf eigenem VPS mit Docker) | 5–8 T (LiveKit SDK) *(Vermutung)* | Technisch der einfachste saubere Weg, aber ein zweiter selbst verwalteter Server (Betrieb, Updates, Secrets) und eine Abweichung von „alles auf Uberspace“ — **Entscheidung Robert**. |

**Gemeinsam für alle Wege (Fakt):** Der VoIP-Push darf erst nach `reportNewIncomingCall` das Klingeln
auslösen, und der Medienaufbau beginnt parallel dazu
([Apple: Responding to VoIP Notifications from PushKit](https://developer.apple.com/documentation/pushkit/responding-to-voip-notifications-from-pushkit)).

---

## 2. Sprachausgabe und -erkennung auf dem Server

Budget: 1,5 GiB RAM **gesamt**, davon gehen bereits ~40 MiB+ für den laufenden Dispatcher-Slice ab;
der Pion-/Janus-Prozess und die Speech-Modelle teilen sich den Rest. *(Fakt: RAM-Limit; Vermutung:
Größenordnung der Prozesse — Messung steht aus, siehe `docs/voice-benchmarks.md`.)*

### Text-zu-Sprache (TTS) — Server, CPU

| Modell | Deutsch? | RAM/Größe | Passt in 1,5 GiB? | Beleg |
|--------|----------|-----------|-------------------|-------|
| **Piper** (VITS/ONNX) | Ja, u. a. Stimme `de_DE/thorsten` (medium), auch `thorsten_emotional` | Modell `thorsten/medium` im niedrigen zweistelligen MB-Bereich; läuft laut Projekt in Echtzeit auf Raspberry-Pi-Klasse-Hardware | **Ja** *(Fakt: [Voices-Repo mit de_DE](https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE); [Piper-Projekt: „optimized for Raspberry Pi 4“](https://github.com/rhasspy/piper)) — exakte Peak-RSS auf Styx ungeprüft *(Vermutung)* | Erste Wahl für TTS: leicht, schnell, gut genug für kurze Entscheidungssätze. |
| **Kokoro-82M** | **Offiziell nein** — Deutsch ist ein offener Feature-Wunsch ([hexgrad/kokoro Issue #290](https://github.com/hexgrad/kokoro/issues/290)); Community-Fine-Tunes existieren (z. B. [German-Martin](https://huggingface.co/aufklarer/Kokoro-82M-German-Martin-CoreML)), aber nicht als gepflegte Piper-kompatible Server-Voices | ~82 M Parameter, ~80 MB INT8 *(Fakt: [Soniqo-Guide](https://soniqo.audio/guides/kokoro))* | RAM ja, **Deutsch nein** (offiziell) | `feasibility.md` nennt Kokoro — für Deutsch aktuell ungeeignet; nur mit Community-Stimme vertretbar. |
| **Coqui XTTS v2** | Ja | Modell > 1,5 GB, RAM-Bedarf deutlich über dem Limit | **Nein** *(Vermutung, begründet mit Modellgröße)* | Fällt weg; Coqui als Firma existiert ohnehin nicht mehr. |

**TTS-Fazit:** Piper mit `de_DE/thorsten` ist der einzige Weg, der ohne Kompromisse in 1,5 GiB passt.

### Spracherkennung (STT) — Server, CPU

| Modell | Deutsch? | RAM | Streaming? | Passt? | Beleg |
|--------|----------|-----|------------|--------|-------|
| **Vosk small de** | Ja | Small-Modelle ~50 MB | Ja (echtes Streaming, niedrige Latenz) | **Ja, komfortabel** *(Fakt: [Vosk-Modellliste](https://github.com/alphacep/vosk-space/blob/master/models.md): „Most small models … are ideal for mobile applications“, Größenordnung ~50 MB)* | Beste Latenz für den Dialog; Erkennungsgenauigkeit unter Whisper-Niveau *(Vermutung)*. |
| **faster-whisper small, INT8** | Ja | ~1,5 GB RAM laut Projekt-Benchmark (7,6× Echtzeit auf 8 Threads Desktop-i7) | Nein (Chunking nötig) | **Grenzwertig/nein** — allein würde es das RAM-Budget sprengen, sicher nicht neben Dispatcher + TTS *(Fakt: [Benchmark-Angabe](https://github.com/SYSTRAN/faster-whisper), zitiert u. a. bei [ssdnodes](https://www.ssdnodes.com/learn/lang/pcm/self-hosted-speech-to-text-and-tts))* | Nur mit `base` oder `tiny` realistisch. |
| **faster-whisper base/tiny, INT8** | Ja | Großenordnung 200–400 MB *(Vermutung; exakte Messung offen)* | Nein | Ja, aber Genauigkeit niedriger als small | Kandidat für zweiten Versuch, wenn Vosk zu ungenau ist. |
| **whisper.cpp base/tiny** | Ja | ähnlich faster-whisper *(Vermutung)* | Nein | Ja | Alternative Runtime, gleiche Abwägung. |

**STT-Fazit:** Start mit **Vosk small de** (Streaming, klein, deutsche Modelle vorhanden),
faster-whisper `base` INT8 als Upgrade-Pfad. Die endgültige Wahl muss über die offenen Benchmarks in
`docs/voice-benchmarks.md` (Kaltstart, Peak-RSS, Echtzeitfaktor, deutsche Referenzaufnahmen) fallen.

### EU-Dienste als Alternative (keine US-Dienste ohne Robert-Freigabe)

| Dienst | Sitz/Hosting | Angebot | Preis (Recherchestand) | Beleg |
|--------|--------------|---------|------------------------|-------|
| **Mistral AI (Voxtral)** | Frankreich, EU | STT, auch Realtime; offene Gewichte verfügbar | Voxtral Realtime **$0,006/Minute** *(Fakt: [mistral.ai/news](https://mistral.ai/news/voxtral-transcribe-2/))* | EU-Sitz, EU-Hosting; gilt als EU-Option. |
| **OVHcloud AI Endpoints** | Frankreich, EU („hosted and run in the European Union“) | STT-Endpunkte (u. a. Whisper large-v3-turbo, OpenAI-kompatible API) | Preis pro Minute im Katalog gelistet; **konkreter Betrag im Zuge dieser Recherche nicht verifiziert** — vor einer Entscheidung im Katalog nachlesen *(Fakt: [Katalog](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/), [Billing-Doku](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-billing))* | EU-Hosting ausdrücklich dokumentiert; interessante Alternative, falls Server-STT zu schwach ist. |
| **Speechmatics** | Cambridge, **UK — europäisch, aber nicht EU** | STT real-time (u. a. „Enhanced“) | Real-time Enhanced ~ **$0,43/Stunde** ≈ $0,007/Minute *(Fakt: [UsagePricing-Notiz vom 06.07.2026](https://www.usagepricing.com/blueprint/activity/speechmatics-2026-07-06-realtime-stt-price-cut))* | Benötigt **Roberts Freigabe**, weil UK ≠ EU. |
| **ReadSpeaker** | Niederlande, EU | TTS-Cloud | Keine öffentlichen Preise, Enterprise/„auf Anfrage“ *(Fakt: keine Preisliste auffindbar in der Recherche)* | Nur mit Verkaufskontakt kalkulierbar. |
| **Acapela Group** | Belgien, EU | TTS-Cloud/On-Prem | Preise auf Anfrage *(Fakt: ebenso)* | Wie ReadSpeaker. |
| ElevenLabs, OpenAI, Deepgram, Azure, Google | **USA** | — | — | **Ausgeschlossen ohne Roberts Freigabe** (Vorgabe aus dem Handoff). |

---

## 3. App-Store-Regeln: PushKit nur für echte VoIP-Anrufe

**Fakt, mit Quellen:**

1. Apple-Doku zu PushKit-VoIP:
   - *„For apps built using the iOS 13 SDK or later, PushKit requires you to use CallKit when handling VoIP calls.“*
   - *„If you are unable to support CallKit in your app, you cannot use PushKit to handle push notifications.“*
   - *„VoIP apps must use CallKit to present the system’s call-related interfaces.“*
     Quelle: [Responding to VoIP Notifications from PushKit](https://developer.apple.com/documentation/pushkit/responding-to-voip-notifications-from-pushkit) ([PKPushType/voip](https://developer.apple.com/documentation/pushkit/pkpushtype/voip)).
2. App-Review-Guidelines:
   - **2.5.1**: „Apps should use APIs and frameworks for their intended purposes.“
   - **2.5.4**: „Multitasking apps may only use background services for their intended purposes: VoIP, audio playback, …“
     Quelle: [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) (Stand dieser Recherche; die ausdrückliche PushKit-Klausel steht in der Framework-Doku, nicht im Guidelines-Text).
3. Apple-Entwicklerforum (Apple-Mitarbeiter): VoIP-Pushes dürfen **für keinen anderen Zweck** als echte
   VoIP-Funktion genutzt werden.
   Quelle: [Developer Forums, Thread 663253](https://developer.apple.com/forums/thread/663253).
4. Verstoßfolgen: Ohne Meldung an CallKit terminiert iOS die App und blockiert künftige VoIP-Pushes
   (Verhalten seit iOS 13; s. o. PushKit-Doku und [Stack-Overflow-Diskussion](https://stackoverflow.com/questions/61696390/ios-13-xcode-11-pkpushkit-and-apns-in-one-app)).

**Welcher Weg erfüllt welche Regel:**

| Konstellation | PushKit VoIP erlaubt? | CallKit-Pflicht erfüllt? | App-Store-tauglich? |
|---------------|----------------------|--------------------------|---------------------|
| Variante B (lokal TTS/STT, kein Medienpfad) — aktueller Stand | Nein | Nein | **Nein** — nur Debug/TestFlight (Roberts Ausnahme vom 24.11.2026) |
| Weg 1–5: VoIP-Push → sofort `reportNewIncomingCall` → echter Medienpfad zum Server | Ja | Ja | **Ja** |
| VoIP-Push ohne Anruf (z. B. nur „Daten holen“) | Nein | Nein | **Nein** — klassische 2.5.1/2.5.4-Rejektion |
| Normaler APNs-Push für Text-Ereignisse (heutiger Alltagsstand) | — (wird nicht genutzt) | — | Ja, unverändert zulässig |

*(Vermutung, praxisnah):* Die sichere Reihenfolge bei jedem VoIP-Push ist: Push empfangen →
`CXProviderConfiguration` prüfen → `reportNewIncomingCall(with:update:completion:)` sofort melden →
parallel Signaling/Medienaufbau. Genau diese Gliederung sollte die App-Integration (Weg 1–4) abbilden.

---

## 4. Aufwand in Tagen (Schätzungen — alle Werte sind Vermutungen, keine Messungen)

Annahmen: 1:1-Audiotelefonie, ein gleichzeitiger Anruf, bestehender Dispatcher und bestehendes
CallKit-Klingeln aus Variante B bleiben als Grundlage; Neubau ist der Medienpfad und die Server-Sprache.

| Weg | Server (Tage) | App (Tage) | Gesamt | Hauptunsicherheit |
|-----|---------------|------------|--------|-------------------|
| 1 Pion eigener WebRTC-Server | 8–12 | 10–15 | 18–27 | UDP-Stabilität auf Shared Host; libwebrtc-Integration |
| 2 Janus | 5–8 | 10–15 | 15–23 | Bauen ohne Root; Janus-Protokoll-Client in Swift |
| 3 LiveKit self-hosted | — (RAM-Konflikt) | 5–8 | n/a auf Uberspace | nur über Weg 5 realistisch |
| 4 SIP (Asterisk + Linphone) | 8–15 | 10–20 | 18–35 | Lizenzkosten, Konfigurationsrisiko |
| 5 EU-VPS + LiveKit/Janus | 2–4 | 5–8 | 7–12 | zweiter Server (Betrieb), Architektur-Abweichung |
| Server-Sprache (TTS Piper + STT Vosk, gilt für Weg 1/2/4) | 3–5 | 0 | 3–5 | Benchmarks laut `docs/voice-benchmarks.md` noch offen |

Dazu in allen Fällen: Testphase auf physischem iPhone mit echtem Netz (WLAN + Mobilfunk), Unterbrechungs-,
Echo- und Latenztests (Gate „VoIP“ in `docs/feasibility.md`) — ca. 3–5 Tage *(Vermutung)*.

---

## Empfehlung (drei Sätze)

Wir bauen Variante A als Weg 1: einen eigenen, minimalen WebRTC-Audioserver mit Pion auf Styx —
Signaling über die bestehende FastAPI, ein freigegebener UDP-Port, TURN-Fallback über eturnal —
und nutzen dort Piper (`de_DE/thorsten`) für TTS und Vosk small (de) für STT, beides nachweislich
leicht genug für die 1,5-GiB-Grenze. Janus ist die begründete Ausweichoption, falls der Eigenbau im
Probebetrieb nicht hält, und ein kleiner EU-VPS (Weg 5) bleibt der Notausgang, falls Uberspace für
echtes Medienprotokoll zu instabil ist. Bevor irgendetwas davon umgesetzt wird, müssen die offenen
Messungen laufen (UDP-Verhalten auf Styx, Sprach-Benchmarks laut `docs/voice-benchmarks.md`), denn
alle Aufwandszahlen hier sind Schätzungen.

## Punkte, die Robert entscheiden muss

1. **Architektur-Enge:** Bleibt es strikt bei „Medienpfad auf Uberspace“, oder ist ein kleiner
   zusätzlicher EU-Root-Server (ca. 4–5 €/Monat, Weg 5) als Ausweichoption genehmigt?
2. **Eigenbau vs. Fremdsoftware:** Pion (eigener kleiner Code, volle Kontrolle, Wartungsrisiko) oder
   Janus (bewährt, aber Fremdcode ohne Uberspace-Guide)?
3. **Cloud-Sprachdienste:** Sind EU-Dienste (Mistral Voxtral, OVHcloud AI Endpoints) überhaupt
   gewollt, oder soll Sprache komplett selbst gehostet bleiben? UK-Dienste (Speechmatics) nur mit
   ausdrücklicher Freigabe; US-Dienste bleiben ohne Freigabe ausgeschlossen.
4. **Budget/Zeitfenster:** Geschätzt 18–27 Tage für Weg 1 inkl. Server-Sprache — passt das in das
   geplante Zeitfenster vor App-Store-Einreichung?
5. **Datenschutz im Anruf:** Die STT-Übertragung bedeutet, dass gesprochene Inhalte auf dem Dispatcher
   landen — Daten­schutz-Folgenabschätzung für Variante A gewünscht?
6. **Freigabe der Messungen:** Stop/Go hängt an den offenen Gates (UDP auf Styx, Speech-Benchmarks,
   Medienpfad auf physischem iPhone) — sollen diese vor dem Codestart beauftragt werden?

## Wichtigste Quellen

- [Uberspace-Handbuch: Firewall Ports](https://manual.uberspace.de/basics-ports/) ·
  [Web-Backends](https://manual.uberspace.de/web-backends/) ·
  [UberLab eturnal](https://lab.uberspace.de/guide_eturnal/) ·
  [UberLab coturn](https://lab.uberspace.de/guide_coturn/)
- [Piper (GitHub)](https://github.com/rhasspy/piper) ·
  [Piper-Voices de_DE](https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE) ·
  [faster-whisper (GitHub)](https://github.com/SYSTRAN/faster-whisper) ·
  [Vosk-Modelle](https://github.com/alphacep/vosk-space/blob/master/models.md) ·
  [Kokoro Issue #290 (Deutsch)](https://github.com/hexgrad/kokoro/issues/290)
- [LiveKit self-hosted Doku](https://docs.livekit.io/deploy/custom/deployments/) ·
  [Janus „small footprint“](https://euro-stack.com/solutions/janus-webrtc) ·
  [Linphone SDK/Lizenz](https://www.linphone.org/en/liblinphone-voip-sdk/)
- [Apple: Responding to VoIP Notifications from PushKit](https://developer.apple.com/documentation/pushkit/responding-to-voip-notifications-from-pushkit) ·
  [PKPushType/voip](https://developer.apple.com/documentation/pushkit/pkpushtype/voip) ·
  [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) ·
  [Apple Developer Forums 663253](https://developer.apple.com/forums/thread/663253)
- [Mistral Voxtral Realtime](https://mistral.ai/news/voxtral-transcribe-2/) ·
  [OVHcloud AI Endpoints](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/) ·
  [Speechmatics-Preisnotiz](https://www.usagepricing.com/blueprint/activity/speechmatics-2026-07-06-realtime-stt-price-cut)
