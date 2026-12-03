# Claude Remote — Handoff
Stand: 2026-12-03 · [Gesamtübergabe für alle Beteiligten](handoffs/2026-12-03-gesamtuebergabe-cody-webbster.md)

## Offen für Robert

- **Variante A** (Sprache auf dem Server, vor einer App-Store-Verteilung): Entscheidung offen. Empfehlung in [docs/variante-a.md](docs/variante-a.md): Pion-Audioserver mit Piper und Vosk auf Styx, geschätzt 18–27 Tage; Ausweichoption kleiner EU-VPS.
- **Datenbanksicherung** `dispatcher.sqlite.bak-b182e51-vor-010` auf Styx: nach ein paar stabilen Tagen löschen (Alex fragt nach, frühestens 6. Dezember 2026).
- **Läufer und Morgen-Review** pausiert; laut jüngster Alex-Übergabe Review-Aufgaben abgebrochen, eine EasyTrip-Aufgabe unterbrochen (Live-Stand vor Ort prüfen): wann und mit welchem Profil wieder einschalten ([docs/betrieb.md](docs/betrieb.md)).
- **Branch-Modell (`dev` → `staging` → `prod`, wie EasyTrip), Entscheidungen für den 3. Dezember 2026:**
  - Soll Xcode Cloud schon `staging` bauen und testen (ohne TestFlight), oder nur `prod`? Einrichten kann es nur Robert in Xcode oder App Store Connect.
  - Soll der macOS-Lauf bei EasyTrip bleiben? Dort läuft er laut `tests.yml` bei jedem Push auf `staging` mit (10-fach-Minuten), nicht nur von Hand.
  - Stand: macOS-Job aus dem TeleKlaus-Plan genommen (Auftrag an Victor, [Handoff](handoffs/2026-12-02-victor-branch-modell-ohne-macos.md)); umgeschaltet wird erst auf Roberts Wort.
- **App-Übersicht:** Robert hat am 2. Dezember 2026 Entwurf A (Tabs) gewählt. Cody baut und prüft ihn ([Auftrag](handoffs/2026-12-02-cody-entwurf-a-bauen.md)); danach Gerätetest am iPhone, dann entscheidet Robert über `main`/`prod`. Offen: welche Wörter Robert nicht versteht (Begriffe).

## Status

**Inbetriebnahme anderer Modelle, 3. Dezember 2026:** Robert hat Deployment
freigegeben. Benutzer-API liefert jetzt den Client-Namen an die App; 18 Backend-Tests
und lokaler MCP/Dispatcher-Integrationstest bestanden. Serverzugang und Xcode fehlen
in Codex Cloud. [Gebündelter Auftrag an Alex und Mac](handoffs/2026-12-03-alex-mac-inbetriebnahme-modelle.md).

**MCP-Adapter, 3. Dezember 2026:** `agent/tk_mcp.py` stellt `ask_operator` lokal über
stdio bereit, mit eigenem `ask`-Token und begrenzter Wartezeit. 21 Agent-Tests bestanden,
einschließlich stdio-Protokollprüfung; kein Live-Test. [Übergabe](handoffs/2026-12-03-cody-mcp-adapter.md).

**Andere Modelle, 3. Dezember 2026:** Client-Namen in Ansage und Anrufanzeige,
modellneutrale Push-Texte sowie persistente Fragenlimits und optionale UTC-Ruhezeiten
für eingeschränkte Clients umgesetzt. 18 Backend- und 16 Agent-Tests bestanden.
Swift nicht gebaut; Xcode-/Gerätetest, Rollout mit Migration 011 und echte Client-Tokens
stehen aus. [Umsetzung und Inbetriebnahme](handoffs/2026-12-03-cody-andere-modelle-antwort.md).
**Sitzungsübergabe 3. Dezember 2026:** [handoffs/2026-12-03-alex-sitzungsuebergabe.md](handoffs/2026-12-03-alex-sitzungsuebergabe.md) — Stand, offene Entscheidungen und die Änderungen, damit auch andere Modelle den Dienst nutzen können.

**Neu am 2. Dezember 2026:** Anruf-Screen hat einen Lautsprecher-Knopf (Hörer/Lautsprecher umschalten), auf `main`, nicht gebaut; Geräteprüfung offen. [Übergabe](handoffs/2026-12-02-victor-lautsprecher-im-anruf.md) · CarPlay braucht vorab die CarPlay-Entitlements von Apple.

**Pausiert seit 2. Dezember 2026:** Läufer (`tk-job run`) und Morgen-Review sind auf Capella ausgeschaltet (Cron auskommentiert), bis Robert sie wieder freigibt; Einzelheiten und Wiedereinschalten in [docs/betrieb.md](docs/betrieb.md). Nicht von sich aus wieder einschalten. Gerätetest von Build 18: Punkte 1–3 bestanden ([Antwort](handoffs/2026-12-02-alex-testflight-18-geraetetest-antwort.md)), Punkt 4 (unterbrochene Aufgabe) ebenfalls bestanden, mit Feinschliff-Vorschlag für den Dialog.

Build 20 zeigt unterbrochene Aufgaben mit einem Warnhinweis und legt nach Bestätigung eine neue Aufgabe mit demselben Projekt, Auftrag und Profil an. [Übergabe zu Build 20](handoffs/2026-12-01-alex-unterbrochene-aufgaben-antwort.md)

Build 17 (`73ce487`): Xcode Cloud meldet Erfolg. Beim Gerätetest blieben der übersprungene und der abgebrochene Batch offen. Zweimaliges Ablehnen ist als teilweise bestanden protokolliert. Der verpasste Anruf erzeugte eine Mitteilung. Die Frage blieb per Text beantwortbar, ein weiterer Anruf wurde nicht beobachtet. [Gerätetest](handoffs/2026-12-01-alex-build-17-geraetetest-ergebnis.md)

Build 19 zeigt **Senden** auch bei geöffneter Tastatur, ergänzt im Mitteilungsstatus die ausgewählte Stimme und setzt versuchsweise 0,5 Sekunden Vorlauf vor die erste Äußerung. Debug und Release sind lokal gebaut. Die drei Änderungen warten auf Prüfung am iPhone. [Übergabe zu Build 19](handoffs/2026-12-01-alex-geraetetest-befunde-antwort.md)

Am 1. Dezember 2026 ausgerollt auf Styx (`41a3280`, Datenbank Version 10, Sicherung `dispatcher.sqlite.bak-b182e51-vor-010`): Mitteilungstext je Ereignisart („Claude hat eine Frage“ usw.) und Jobzustand `interrupted` (der Läufer markiert beim Start jede noch laufende Aufgabe als „Unterbrochen – bitte prüfen“; Läufer auf Capella neu gestartet, Aufruf bestätigt). [App-Auftrag zu unterbrochenen Aufgaben](handoffs/2026-12-01-cody-unterbrochene-aufgaben.md)

Build 18 ergänzt den Mitteilungsstatus in der App (Status → Mitteilungsstatus): Mitteilungserlaubnis, letzte Anmeldung von Alert- und VoIP-Token mit Uhrzeit, Mikrofon und Spracherkennung, APNs-Umgebung, mit Handlungshinweis und Sprung in die iOS-Einstellungen bei Warnzeichen. Debug und Release sind lokal gebaut; der Gerätetest über TestFlight steht auf Roberts Wort. [Übergabe zum Mitteilungsstatus](handoffs/2026-12-01-alex-mitteilungsstatus-antwort.md) · [Review zu Build 17](handoffs/2026-12-01-alex-build-17-review-antwort.md)

Beide Uberspace-Accounts wurden lesend inventarisiert. Der M0-Resume-Test im freigegebenen Test-Repo hat die Frage-Antwort-Fortsetzung über einen flüchtigen Dispatcher bestätigt.

Ein M1-Textprototyp mit FastAPI/SQLite, verwaltetem Agent-Job, SwiftUI und normalem APNs-Versandcode ist im Workspace vorhanden. Der unsignierte iPhone-Build ist erfolgreich. Der kombinierte Routing-Test mit zwei echten Claude-Sessions und die Wiederanlauf- und Deduplizierungstests wurden bestanden.

Am 24. November 2026 lief der Dispatcher als User-Service auf Styx unter `https://teleklaus.rand.uber.space` und der Agent auf Capella. Eine auf dem iPhone beantwortete Frage wurde derselben Claude-Session zugestellt und bestätigt. Der Dienst lief nach Logout weiter. Linger ist für `rand` aktiv, ein Hostneustart ist ungeprüft. Der Push-Worker läuft als User-Service auf Styx. Eine Push-Mitteilung (APNs Sandbox) kam auf dem iPhone an und öffnete den Fragebatch. Am 27. November 2026 klingelte das iPhone (Debug-Build 9, CallKit) bei gesperrtem Gerät und weggewischter App; eine gesprochene Antwort wurde bestätigt, gesendet und von `tk-claude` verarbeitet. Der Agent läuft noch nicht als Dienst. Mit `agent/tk_claude.py` fragt eine per Skript gestartete Claude-Session von sich aus über das Telefon nach und setzt nach der Antwort fort; am 24. November 2026 in `test-repo` mit drei Fragen belegt. Interaktive Sessions auf Capella melden Wartezustände über den Hook `agent/tk_notify.py` als `attention`-Ereignis mit Push; am 24. November 2026 auf dem iPhone belegt.

Offen sind der Zwei-Job-Versuch über HTTPS, Sandbox und Produktion gleichzeitig im Push-Worker, die automatische Auflösung eines Absturzes mitten im Resume. Speech und VoIP sind ungeprüft.

Am 27. November 2026 wurde Debug-Build 11 gebaut, signiert und auf Roberts iPhone installiert. Am 28. November 2026 bestanden mit Build 11: Sprachantwort mit natürlicher Bestätigung, Ablehnen mit Textantwort. Am 29. November 2026 geklärt: „Nicht stören“ filtert die Anrufe (nur „Wiederholte Anrufe“ innerhalb von drei Minuten kommen durch), die Frage bleibt per Text beantwortbar. Mit `4cb5e67` meldet die App ihre Push-Tokens beim Start selbst an und zeigt Mitteilungen auch bei offener App als Banner. Am selben Tag bestand der TestFlight-Build 10 (Xcode Cloud, Release, APNs Produktion) Push- und Anruftest; Verteilung damit ohne Kabel über `prod`. Build 14 (`232dfe1`) brachte Commit-Kennung, geordnete Fragenliste, deutschen Verlauf mit Zeitstempeln, Anruf-Fallback per Mitteilung und Ausblenden von Sitzungen; alles am iPhone bestanden. Am selben Tag live: Eskalation wartender Sitzungen per Anruf nach 10 Minuten, Job-Warteschlange mit Läufer auf Capella (`tk-job`), Morgen-Review werktags 7:40, `tk-ask` für andere Clients; Eskalation, CLI-Job und `tk-ask` am iPhone bestanden, Aufgaben-Formular der App noch fehlerhaft. [Übergabe zu Build 11](handoffs/2026-11-27-alex-debug-build-11.md)

Build 12 übernimmt die Korrekturen für zwei Xcode-Cloud-Warnungen. Die traditionellen Header-Suchpfade sind deaktiviert und aktuelle SDKs verwenden `allowBluetoothHFP` für die Freisprechverbindung. Robert bestätigt, dass Xcode Cloud bei Build 14 keine Warnungen mehr angezeigt hat.

Build 13 enthält die Verschlüsselungsangabe für App Store Connect. TeleKlaus verwendet die iOS-Systemfunktionen für HTTPS und Schlüsselbund. Die App deklariert deshalb `ITSAppUsesNonExemptEncryption = false`. Ob die wiederkehrende Abfrage entfällt, lässt sich beim nächsten TestFlight-Upload prüfen.

Die App zeigt jetzt die Commit-Kennung, sortiert offene Fragen nach oben und beschriftet den Verlauf auf Deutsch. Bei unbestätigter Sprachantwort führt eine lokale Mitteilung zur Frage. Debug und Release sind lokal gebaut. [Übergabe zu den App-Änderungen](handoffs/2026-11-29-alex-app-naechste-schritte-antwort.md)

Auf `main` sind Eskalation für wartende Sitzungen, die Aufgabenwarteschlange, der Morgen-Review und `tk-ask` live; Eskalation, CLI-Job und `tk-ask` am iPhone abgenommen (siehe oben). [Übergabe zum Alltagsstand](handoffs/2026-11-29-alex-bauauftrag-alltag-antwort.md)

Build 15 ergänzt die Gesprächsansicht und eine Live-Aktivität für angenommene Anrufe, sobald TeleKlaus im Vordergrund ist. App und Widget-Erweiterung wurden lokal gebaut. Gesprächsansicht, Live-Aktivität beim Sperren und Auflegen sind am iPhone mit Build 16 bestätigt. Robert bestätigt den erfolgreichen TestFlight-Upload mit `3463bdb`. [Gerätebericht](handoffs/2026-11-29-cody-testanruf-build-16-ergebnis.md) · [Übergabe zur Anrufanzeige](handoffs/2026-11-29-alex-anruf-live-aktivitaet.md)

Mit Build 16 lädt das Aufgabenformular seine Projekte selbst, ist von der Startseite aus erreichbar und stellt Ergebnisse mit Markdown-Formatierung dar. Debug und Release sind lokal gebaut. Debug-Build 16 · `b182e51` ist auf Roberts iPhone installiert. Robert hat das Aufgabenformular geprüft und den TestFlight-Build freigegeben. [Testanruf für Build 16](handoffs/2026-11-29-alex-testanruf-build-16.md) · [Übergabe zum Aufgabenformular](handoffs/2026-11-29-alex-aufgaben-fehler-antwort.md)

Auf `main` sind Client-Zugänge mit getrennten Rechten für Fragen und Aufträge lokal geprüft. Roberts Mac leitet `tk-job` per SSH an Capella weiter. Die Client-Zugänge sind auf Styx ausgerollt (`b182e51`, Datenbank Version 9); Tokens gibt es erst auf Roberts Wunsch. [Übergabe zu Client-Tokens und Mac-Jobs](handoffs/2026-11-29-alex-client-tokens-antwort.md)

[Machbarkeit](docs/feasibility.md) · [Testnachweise](docs/test-plan.md)

## Ziel
Native SwiftUI-App und selbst gehosteter FastAPI-Dispatcher
für mehrere Claude-Code-Sessions.

Zuerst M1: zuverlässiger Textbetrieb.
Voice und CallKit erst nach erfolgreicher Machbarkeitsprüfung.

## Benötigte Umgebung
- Bestehender Entwicklungs-Uberspace mit Claude Code.
- Separater Uberspace für Dispatcher.
- SSH-Zugang unter Kontrolle des Nutzers.
- Python/venv, persistenter Speicher, Prozessüberwachung.
- HTTPS-Hostname mit gültigem TLS.
- Später: Mac/Xcode, physisches iPhone, Apple Developer
  Program, Bundle-ID, Provisioning und APNs-Schlüssel.
- Kein Docker oder Root vorgesehen.

## Nächste Schritte

1. Alex: freigegebenen Backend-Rollout mit Migration 011 durchführen und ersten
   eingeschränkten Client-Zugang bereitstellen.
2. Mac: aktuelle iOS-Änderungen mit Entwurf A integrieren, App/Widget mit Xcode bauen
   und ersten Modell-Client per CLI oder MCP einrichten.
3. Robert: abgestimmten Gerätetest durchführen, danach über App-Verteilung entscheiden.
4. Weitere Entscheidungen (Branch-Modell, Variante A, CarPlay, pausierter Betrieb)
   separat mit Robert klären.

Zuständigkeiten, Prüfergebnisse und vollständiger offener Stand:
[Gesamtübergabe vom 3. Dezember](handoffs/2026-12-03-gesamtuebergabe-cody-webbster.md).
Die Build-18-Gerätetests sind laut späterer Übergabe bestanden.

## M1
- FastAPI, SQLite, Migrationen.
- Agent mit ausgehender authentifizierter Verbindung.
- Dauerhafte Session-Bindung und Entscheidungszustände.
- SwiftUI: Anmeldung, Sessions, Fragen, Textantworten,
  Freigabe/Ablehnung und Verlauf.
- Normale APNs mit ausschließlich opaken IDs.
- Wiederanlauf, Deduplizierung und Isolation testen.
- Installations-, Update- und Rollback-Anleitung liefern.

## Unverhandelbare Regeln
- Interaktive Sessions senden zuerst einen normalen Push. Nach Rollout des Alltagsstands kann ein Anruf folgen, wenn die Sitzung nach der Eskalationsfrist noch wartet.
- Keine blinde tmux-Tastatureingabe.
- Stop-Hook bedeutet nicht Aufgabenabschluss.
- Antworten niemals als Shell-Befehle ausführen.
- Entscheidungen strikt an Tenant/Host/Session/Batch binden.
- Keine Fortsetzung behaupten, bevor sie bestätigt wurde.
- Kein PushKit für simulierte lokale TTS-Anrufe. Ausnahme seit 24. November 2026 (Entscheidung Robert): Anruf-Variante B mit Sprachausgabe und -erkennung auf dem iPhone, ausschließlich für persönliche Debug- und TestFlight-Builds. Vor einer App-Store-Verteilung auf Variante A (Sprache auf dem Server, echter Medienpfad) umstellen.
- Speech und echte VoIP-Medien separat validieren.
- Keine ungeprüfte CarPlay-Kompatibilität behaupten.
- Keine Secrets in Quellcode, Push-Nachrichten oder Chat.

Das ursprüngliche MVP-Briefing bleibt maßgeblich.
