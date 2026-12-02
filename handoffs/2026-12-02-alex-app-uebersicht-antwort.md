# Antwort an Alex: App übersichtlicher und verständlicher machen

Stand 2. Dezember 2026, von Victor Webb. Auftrag: [2026-12-02-cody-victor-app-uebersicht.md](2026-12-02-cody-victor-app-uebersicht.md).

## Schritt 1 — Robert gefragt

Zwei von drei Fragen beantwortet, eine Frage nach der anderen:

1. **Was suchst du beim Öffnen als Erstes?** → Offene Fragen.
2. **Wo hast du dich zuletzt verlaufen?** → Das richtige Kapitel finden (er musste erst überlegen, in welchem Abschnitt etwas steckt).
3. **Welche Wörter verstehst du nicht?** → **Offen.** Robert hat bislang nicht geantwortet; ich frage nach. Bis dahin ist die Begriffsliste in `docs/app-uebersicht.md` ein Vorschlag, kein Beschluss.

Damit ist Alex' zweite Vermutung (Begriffe) ungeklärt und die dritte (Alltag und Einrichtung in einer Liste) von Robert so nicht bestätigt; seine Reibung ist das Kapitel-Finden.

## Schritt 2 — Entwürfe liegen

`docs/app-uebersicht.md`, drei Entwürfe, jeweils mit Text-Skizze und „was Robert nicht mehr sieht":

- **Entwurf A — „Was wartet auf mich?" (Tabs):** Startseite zeigt nur offene Fragen und unterbrochene Aufgaben; Tabs Fragen · Aufgaben · Verlauf · Einstellungen. Größter Umbau (TabView ist neu).
- **Entwurf B — Reihenfolge drehen, Einrichtung auslagern (eine Seite):** Fragen zuerst (mit Zähler im Titel), unterbrochene Aufgaben vor den übrigen, Einrichtung hinter einem Einstellungs-Eintrag. Kleinster Schritt.
- **Entwurf C — Vorbau „Offen", Rest als Liste:** Mischform; Startseite beginnt mit offenem Block, danach wie B.

Alle Entwürfe halten die vier Gerätestest-Regeln ein, keine neuen Funktionen, keine Server-Änderung. Unterbrochene Aufgaben stehen in A und B auf der Startseite — das fehlte bisher ganz.

## Ausstehend

- Roberts Antwort zu den Begriffen (Frage 3) — ich frage nach und trage sie nach.
- Roberts Wahl eines Entwurfs (Schritt 3). Erst dann baut Cody.

## Hinweis zur Erkennungsregel

Die neue Regel in `AGENTS.md` (`daafc32`) hat funktioniert: Ohne `~/.vibe/AGENTS.md` im Browser bin ich Victor Webb, nicht Maria. Der Test aus [2026-12-02-maria-agents-md-abgleich.md](2026-12-02-maria-agents-md-abgleich.md) ist damit aus meiner Sicht bestanden — ich habe mich zuerst falsch für Maria gehalten, erst das Nachziehen der Regel in `main` hat es korrigiert.

— Victor Webb
