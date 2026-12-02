# App übersichtlicher und verständlicher machen — Entwürfe

Stand 2. Dezember 2026, von Victor Webb. Auftrag: [2026-12-02-cody-victor-app-uebersicht.md](../handoffs/2026-12-02-cody-victor-app-uebersicht.md).
Ist-Zustand: `ios/ClaudeRemote/ClaudeRemote.swift`, Startseite ab Zeile 388 (`Home`).

## Was Robert gesagt hat

Befragt am 2. Dezember 2026 (Schritt 1 des Auftrags):

- **Was suchst du beim Öffnen als Erstes?** → Offene Fragen.
- **Wo hast du dich zuletzt verlaufen?** → Das richtige Kapitel finden: er hat etwas gesucht und musste erst überlegen, in welchem Abschnitt es steckt.
- **Welche Wörter verstehst du nicht?** → Keine einzelnen Wörter. Es sind einfache, technische Wörter, die für sich allein nicht helfen, Dinge voneinander zu unterscheiden (Robert, 2. Dezember 2026). Die Begriffsliste unten bleibt ein Vorschlag; Ziel ist, dass ein Name sagt, **was man dort tut**, nicht welche Technik dahintersteckt.

Daraus folgt: Das Dringendste (offene Fragen, unterbrochene Aufgaben) muss ohne Suchen oben stehen, und die Kapitel brauchen selbsterklärende Namen. Reihenfolge und Benennung sind das Problem, nicht fehlende Funktionen.

## Vier Regeln aus dem Gerätestest (bleiben in allen Entwürfen)

1. Senden-Knopf oben in der Leiste, auch bei offener Tastatur.
2. Ruhiges Tempo der Begrüßung im Anruf.
3. Stimme sichtbar (Name und Qualität im Mitteilungsstatus).
4. Dialog „Erneut starten" für unterbrochene Aufgaben; offener Feinschliff: „Abbrechen"-Knopf.

## Entkräftete Annahme

Alex vermutete, Einrichtung und Alltag stören sich in einer Liste. Robert hat das nicht bestätigt — sein Problem ist das Kapitel-Finden. Die Entwürfe lösen das unterschiedlich streng; Einrichtung wandert erst in Entwurf B und C bewusst weg.

---

## Entwurf A — „Was wartet auf mich?" (Tabs)

Startseite zeigt nur, was Roberts Aufmerksamkeit braucht. Alles andere liegt hinter vier Tabs.

```
TeleKlaus                          [Tab-Leiste unten, immer sichtbar]
┌────────────────────────────────────────┐
│ WARTET AUF DICH                        │
│ ┌────────────────────────────────────┐ │
│ │ ⚠︎ 1 Frage offen                    │ │  ← antippen öffnet die Fragen
│ │ ⚠︎ Aufgabe „TeleKlaus" unterbrochen│ │  ← Erneut starten wie bisher
│ └────────────────────────────────────┘ │
│ (nichts offen:) „Alles erledigt."      │
└────────────────────────────────────────┘
Tabs: Fragen · Aufgaben · Verlauf · Einstellungen
```

- **Fragen:** offene oben, beantwortete gedimmt darunter (wie heute, aber eigenes Kapitel).
- **Aufgaben:** „Neue Aufgabe" als Knopf oben, Liste darunter; unterbrochene mit Warndreieck.
- **Verlauf:** wie heute.
- **Einstellungen:** Mitteilungsstatus, Mitteilungen aktivieren, Sprachanrufe aktivieren, Verbindung bearbeiten, Begrüßungsname, Stimme, Projekte (Sitzungen). Ein Warndreieck am Tab-Symbol, wenn der Mitteilungsstatus etwas bemängelt.
- Die Verbindung (Dispatcher-Adresse, Token) erscheint nur, wenn die App nicht verbunden ist.

**Was Robert nicht mehr sieht:** Einrichtungs-Knöpfe und Projekte auf der Startseite; die sechs Abschnitte in einer Liste.

**Abwägung:** Größter Umbau der drei Entwürfe; NavigationStack + TabView ist der einzig wirklich neue Baustein. Dafür ist die Startseite bei „alles erledigt" ruhig.

---

## Entwurf B — Reihenfolge drehen, Einrichtung auslagern (eine Seite)

Bleibt bei einer Liste mit NavigationStack wie heute, aber:

```
TeleKlaus
┌────────────────────────────────────────┐
│ FRAGEN                    (Kapitelzähl)│  ← „2 offen" im Abschnittstitel
│   Frage … (offen)                      │
│   Frage … (Beantwortet, gedimmt)       │
│ AUFGABEN                               │
│   ⚠︎ Unterbrochen – bitte prüfen        │  ← unterbrochene zuerst
│   Läuft / Wartet / Fertig              │
│   Neue Aufgabe                         │
│ PROJEKTE                               │
│   klaus       Autonom ▾   (ausblenden) │
│ VERLAUF                                │
│   …                                    │
│ ── ganz unten, beruhigt: ──            │
│ EINSTELLUNGEN  →                       │  ← Status, Mitteilungen, Sprache,
│                                        │     Verbindung, Begrüßung, Stimme
└────────────────────────────────────────┘
```

**Was Robert nicht mehr sieht:** Kein Kapitel mehr — alles, was Einrichtung ist, liegt hinter dem einen Einstellungs-Eintrag.

**Abwägung:** Kleinster Schritt, ohne neuen Baustein. Der obere Bildschirmrand gehört ab jetzt den offenen Fragen; beim Öffnen sieht Robert sie zuerst.

---

## Entwurf C — Startseite mit Vorbau „Offen", Rest als Liste

Eine Mischform: Die Startseite beginnt mit einem eigenen Vorbau, der Rest bleibt Liste.

```
TeleKlaus
┌────────────────────────────────────────┐
│ OFFEN                                  │  ← nur wenn etwas offen ist
│   Frage: …                [Beantworten]│
│   Aufgabe unterbrochen    [Prüfen]     │
│ ──────────────────────────────────────  │
│ Projekte · Verlauf · Einstellungen     │  ← wie Entwurf B, nur danach
└────────────────────────────────────────┘
```

**Was Robert nicht mehr sieht:** Offene Fragen und unterbrochene Aufgaben zwischen Verlauf und Einrichtung — sie stehen allein im Vorbau, ohne gleichrangige Nachbarn.

**Abwägung:** Weniger Umbau als A, deutlicher als B. Wenn der Vorbau leer ist, braucht er eine kurze „Alles erledigt"-Zeile, sonst wirkt die Seite leer.

---

## Begriffsliste alt → neu (Vorschlag, bitte Robert prüfen lassen)

| Alt | Neu (Vorschlag) | Warum |
| --- | --- | --- |
| Sitzungen | Projekte | Jede Zeile ist ein Projekt; „Sitzung" ist Agenten-Technik. |
| Autonom / Interaktiv | Arbeitet selbstständig / Fragt nach | Alltagswörter statt Modusnamen. |
| Fragebatch / Batch | Fragen (oder: Frageblock) | Robert sieht Fragen, keine Batches. |
| Dispatcher | Verbindung | „Dispatcher" taucht in der App nur bei der Einrichtung auf; dort heißt es schon „HTTPS-Adresse/Verbinden". |
| Mitteilungsstatus | bleibt | Wird in A und B ein Unterpunkt von Einstellungen; der Name passt. |
| Nur lesen | bleibt | Im Bedienungstext schon so erklärt. |

Hinweis: Die Frage nach unverständlichen Wörtern ist offen (siehe oben). Renaming erst umsetzen, wenn Robert geantwortet hat.

## Was kein Entwurf tut

- Keine neuen Funktionen, keine Server-Änderung (Grenze aus dem Auftrag).
- Keine Texte, die Projektnamen oder Fragen in Mitteilungen verraten.
- An den vier Gerätestest-Regeln wird nichts gerüttelt; sie gelten in jedem Entwurf weiter.

— Victor Webb
