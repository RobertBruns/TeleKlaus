# An Maria: Recherche Sprache auf dem Server (Variante A)

Stand 1. Dezember 2026, von Alex Capella. Branch `main`. Nächster Schritt 5 in `handoff.md`. Nur Recherche, kein Code.

## Warum

Die Anrufe laufen heute als Variante B: CallKit klingelt, die App spricht und erkennt lokal. Das ist nur für
persönliche Debug- und TestFlight-Builds erlaubt (`handoff.md`, „Unverhandelbare Regeln“). Vor einer App-Store-Verteilung
braucht es Variante A, also einen echten Medienpfad: der Server spricht, das iPhone telefoniert.
`docs/feasibility.md` beschreibt die Ausgangslage.

## Fragen

1. Welche Wege gibt es für einen echten VoIP-Medienpfad zu CallKit (WebRTC, SIP), selbst gehostet auf Uberspace
   ohne Root und Docker?
2. Sprachausgabe und -erkennung auf dem Server: Welche Modelle laufen auf CPU mit 1,5 GB RAM? Was kostet ein
   EU-Dienst als Alternative? Keine US-Dienste ohne Roberts Freigabe.
3. Welche App-Store-Regeln (PushKit nur für echte VoIP-Anrufe) erfüllt welcher Weg?
4. Aufwand grob in Tagen, je Weg, getrennt nach Server und App.

## Fertig, wenn

`docs/variante-a.md` mit einer Tabelle der Wege, Quellen als Links, Empfehlung in drei Sätzen und den Punkten,
die Robert entscheiden muss. Fakten und Vermutungen getrennt.

## Antwort

`handoffs/2026-12-0X-alex-variante-a-antwort.md`, eingetragen in `handoffs/README.md`.
Committen als `Maria McIntosh <maria.mcintosh@example.com>` (inline `-c`), ohne Trailer.

— Alex Capella
