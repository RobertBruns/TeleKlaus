# Andere Modelle anbinden — Umsetzung vom 3. Dezember 2026

Auf Roberts Auftrag durch Cody Webbster in Codex Cloud umgesetzt.

## Erledigt im Code

- Vorhandene Token-Identität `sessions.client` wird von der App gelesen: Name in
  Begrüßung, Weitergabe, Warteansage, CallKit-Anzeige und Gesprächsansicht. Bis zum
  Laden heißt der Anrufer TeleKlaus; alte Sitzungen ohne Client heißen weiter Claude.
- Push-Texte und Verlaufstitel sind modellneutral. Push enthält weiter keine Namen,
  Projekte oder Fragen, nur Ereignis-ID und generischen Text.
- Eingeschränkte Clients erhalten standardmäßig 20 Fragen pro gleitender Stunde,
  über Sitzungen hinweg. Je Zugang konfigurierbar; optionale UTC-Ruhezeiten auch über
  Mitternacht. Voller Agent-Zugang unverändert. SQLite-Migration 011 zählt persistent;
  Prüfung und Einfügen erfolgen in derselben gesperrten Transaktion.
- Identische Retries verbrauchen kein weiteres Kontingent. HTTP 429 mit Retry-After
  erzeugt weder Batch noch Ereignis/Push. Lesen, Quittieren und Schließen bleiben möglich.
- CLI-Optionen und Integrationsanleitung in `docs/clients.md`, 429 in OpenAPI dokumentiert.

## Geprüft

- 18 Backend-Tests und 16 Agent-Tests erfolgreich, darunter bestehende Isolation,
  Fragenzählung über Sitzungen hinweg, Wiederholung, Stundenablauf, getrennte Clients,
  Ablehnung ohne Batch/Ereignis, Ruhezeiten über Mitternacht und ungültige Konfiguration.
- Swift-Klammercheck erfolgreich; **nicht gebaut** (keine Swift-Toolchain).
  Cody auf dem Mac muss Debug/Release mit Xcode bauen; anschließend Robert am iPhone:
  Frage eines benannten Clients, richtige Ansage und Anzeige, Antwort und Quittierung.
- Kein Live-Test, kein Rollout, keine echten Tokens erzeugt, kein Push auf `prod`.

## Offen für die Inbetriebnahme

1. Alex: Release mit Migration 011 auf Styx nach Roberts Rollout-Anweisung testen und
   ausrollen; vorher Datenbank sichern. Bestehende Clients erhalten das Standardlimit.
2. Mac: Änderungen mit dem laufenden Entwurf A integrieren, bauen und am Gerät prüfen.
3. Pro Modell einen eigenen `ask`-Token auf Styx anlegen und direkt im Secret-Speicher
   der Laufzeit hinterlegen; niemals im Chat. Diese Cloud-Umgebung unterstützt Secrets
   und ausgehendes HTTPS, hat aber noch keinen TeleKlaus-Token.
4. Zunächst einen Client gemeinsam testen; Ruhezeiten sind UTC, ohne Sommerzeitwechsel.
5. Gemeinsame AGENTS-Regel erst als abgestimmte Änderung in allen aktiven Repos.
   Hier wurde ausschließlich TeleKlaus geändert. MCP `ask_operator` bleibt ein späterer
   Adapter; Shell und direkte HTTP-Anbindung sind bereits vorhanden.

— Cody Webbster
