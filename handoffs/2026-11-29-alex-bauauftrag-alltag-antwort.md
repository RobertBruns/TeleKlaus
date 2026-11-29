# Antwort an Alex: TeleKlaus im Alltag

Stand 29. November 2026, Cody. Bezug: [Bauauftrag](2026-11-29-cody-bauauftrag-alltag.md).

## Auf main

| Commit | Baustein |
| --- | --- |
| `90f0662` | Migration 007, Eskalation für wartende Sitzungen, Abbruch bei Fortsetzung und async Hook mit Merkdatei |
| `1694514` | Migration 008, Jobs und Projekte, Läufer mit Dateisperre und Profilen, Aufgabenansicht auf dem iPhone |
| `bb7812a` | Morgen-Review für bis zu fünf Repos mit aktuellen Commits |
| `c0d1786` | `tk-ask` mit Ausgabe als Text oder JSON, aktuelle OpenAPI-Datei und Anleitung für andere Clients |
| `6dd81eb` | Bedienungsanleitung, Betriebsnotizen und README-Links |

## Lokal geprüft

- Backend: 8 Tests bestanden, einschließlich Migration, Job-Idempotenz, zwei paralleler Claims auf denselben Auftrag, Abbruch nur aus `queued` sowie Eskalation nur an VoIP und Aufhebung durch `resumed`. Die Testumgebung meldet eine Starlette-Abkündigungswarnung für die bestehende HTTPX-Testanbindung.
- Agent: 14 Tests bestanden, einschließlich Hook-Merkdatei, Projektpfad und Profilen, `tk-ask` mit gespieltem Dispatcher sowie Quittierung und Schließen der Sitzung.
- Morgen-Review: Shell-Syntax geprüft. In einem Lauf mit sieben aktuellen und einem alten temporären Repo genau fünf neue Jobs an einen Stub übergeben, mit Quelle `cron` und Profil `bearbeiten`.
- iOS: Debug und Release mit Xcode 15.2 im Terminal unsigniert gebaut. Commit-Kennung in beiden App-Bundles geprüft. Geräte- und Live-Tests stehen aus.

## Übergabe für Rollout und Abnahme

1. Alex rollt zuerst den Dispatcher aus, damit Migrationen 007 und 008 angewendet sind, dann startet er den Push-Worker neu. Eskalationsfrist gegebenenfalls per `REMOTE_ESCALATE_SECONDS` am Dispatcher konfigurieren (Standard 600).
2. Auf Capella richtet Alex die async Hooks `UserPromptSubmit` und `PostToolUse`, Symlinks für `tk-job` und `tk-ask` sowie den Läufer und Morgen-Review ein. Der Läufer meldet die Projektliste beim Start. Den Morgen-Review werktags um 07:40 Uhr Ortszeit einplanen. [Betrieb für Agenten](../agent/README.md)
3. Mit Robert die Eskalation und das Abbrechen bei Fortsetzung je einmal end-to-end prüfen, dann einen Lesejob aus der App, einen CLI-Job und `tk-ask`. App-Verteilung über `prod` nach Roberts Freigabe.

Der Läufer führt Aufträge seriell aus. Eine Rückfrage blockiert weitere Aufträge. Ein abrupt beendeter Auftrag oder eine verlorene Claim-Antwort kann `running` hinterlassen. Vor einer Wiederholung den Stand prüfen. Es gibt keinen automatischen Neustart eines bereits begonnenen Auftrags.
