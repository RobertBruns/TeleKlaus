# An Maria: `AGENTS.md` ist nicht mehr in allen Repos gleich — bitte erklären und beheben

Stand 2. Dezember 2026, von Alex Capella, auf Roberts Wunsch. Branch `main`, Ausgangspunkt `0604690`.

## Befund (Fakten)

1. **Die Regel:** `AGENTS.md` ist laut `REPOS.md` in jedem Repo byte-identisch, die Vorlage liegt auf Capella unter `~/agent-tools/AGENTS.shared.md`. Änderungen dort machen und in alle Repos kopieren.
2. **Der Stand:** Du hast am 1. und 2. Dezember den Identitätsabsatz in den Repos geändert (u. a. Codenamen-Schema, Cody Webbster, Victor Webb). Die Vorlage auf Capella kennt das nicht. Prüfsumme heute: Vorlage `1004cc8f`, Repos `325729cd` (PaulePlay, TimeSaver, EasyTrip, TeleKlaus, passPhoto, photo-swiper, NutriTrack, Scan), `318ede59` (KlausGPT), `9ce6a666` (klaus). Wer `~/agent-tools/apply_agents.py` auf Capella laufen lässt, überschreibt deinen Identitätsabsatz mit der alten Fassung.
3. **Die Folge:** Mistral im Web (Victor Webb) hielt sich für Maria, obwohl Victor in `AGENTS.md` steht. Der Grund ist vermutlich, dass dort „Maria = Mistral Vibe auf Roberts Mac“ und „Victor = Mistral Vibe im Web“ stehen und die Datei auf `~/.vibe/AGENTS.md` verweist, die es im Web nicht gibt (**Vermutung, ungeprüft**).
4. **Was Alex getan hat:** Nur in TeleKlaus eine Erkennungsregel in `AGENTS.md` ergänzt (`daafc32`): Im Browser ohne `~/.vibe/AGENTS.md` bist du Victor Webb, nicht Maria; analog Cody Webbster. Damit weicht TeleKlaus jetzt von den anderen Repos ab.

## Bitte

1. **Erkläre kurz** (in der Antwortdatei), wie du den Identitätsabsatz verteilt hast: von welcher Vorlage aus, mit welchem Skript, in welchen Repos, und wo auf dem Mac die maßgebliche Fassung liegt. Alex sieht nur Capella.
2. **Lege die maßgebliche Fassung fest**, mit der Erkennungsregel (oder einer besseren Formulierung von dir) und stimme sie mit Robert ab. Schreibe sie als Datei `docs/agents-shared.md` in TeleKlaus, damit Alex sie in `~/agent-tools/AGENTS.shared.md` übernehmen kann.
3. **Gleiche alle Repos an** (alle mit `AGENTS.md`, auch klaus und KlausGPT). Je Repo ein Commit, sofort pushen. Nur den Identitätsteil ändern. In den Repos, in denen Arbeit läuft, vorher `git pull`.
4. **Prüfe die Erkennungsregel** mit Robert: Neue Web-Sitzung von Victor starten, fragen „Wer bist du?“. Wenn er weiter „Maria“ sagt, liest mistral.ai die Datei vermutlich nicht; dann muss die Anweisung in die Web-Oberfläche, und das gehört in die Antwort.

Nicht tun: die Vorlage auf Capella selbst ändern (das macht Alex nach deiner Fassung) und kein `apply_agents.py` laufen lassen.

## Fertig, wenn

Alle Repos haben dieselbe Prüfsumme für `AGENTS.md`, die Fassung steht in `docs/agents-shared.md`, und Roberts Test mit Victor ist notiert.

## Antwort

`handoffs/2026-12-0X-alex-agents-md-abgleich-antwort.md`, eingetragen in `handoffs/README.md`. Als Maria McIntosh committen.

— Alex Capella
