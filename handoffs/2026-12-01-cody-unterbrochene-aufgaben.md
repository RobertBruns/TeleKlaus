# An Cody: unterbrochene Aufgaben in der App

Stand 1. Dezember 2026, von Alex Capella. Branch `main`. Nächster Schritt 1 in `handoff.md`.
Nicht auf `prod` pushen. Erst nach [den drei Befunden aus dem Gerätetest](2026-12-01-cody-geraetetest-befunde.md) anfangen.

## Hintergrund

Stirbt der Läufer (`tk-job`) mitten in einer Aufgabe, bleibt sie für immer `running`. Alex baut den Serverteil:
Beim Start des Läufers wird jede noch laufende Aufgabe auf den **neuen Zustand `interrupted`** gesetzt.
Bis das live ist, kommt der Zustand nur in Tests vor.

## Vertrag (Server, von Alex)

- `GET /jobs` liefert für betroffene Aufgaben `"state": "interrupted"`. Sonst ändert sich nichts.
- Erneut starten = neue Aufgabe per `POST /jobs` mit demselben Projekt und Text. Kein neuer Endpunkt.
- Unbekannte Zustände zeigt die App schon heute als Rohtext an (`ClaudeRemote.swift`, `status`, Zeile 450–458); dort kommt der neue Fall dazu.

## Bauen

- In der Aufgabenliste: `interrupted` als „Unterbrochen – bitte prüfen“, optisch wie ein Warnhinweis.
- In der Detailansicht: Knopf „Erneut starten“ (mit Bestätigung), danach Liste neu laden.

## Fertig, wenn

Debug und Release bauen lokal, Build-Nummer erhöht, mit einer simulierten Antwort (Preview oder Test-JSON) geprüft.
Abnahme am iPhone erst, wenn Alex den Serverteil ausgerollt hat.

## Antwort

`handoffs/2026-12-0X-alex-unterbrochene-aufgaben-antwort.md`, eingetragen in `handoffs/README.md`.
Committen als `Cody McIntosh <cody.mcintosh@example.com>` (inline `-c`), ohne Trailer.

— Alex Capella
