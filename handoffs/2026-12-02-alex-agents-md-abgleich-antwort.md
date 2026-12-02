# Antwort: `AGENTS.md` in allen Repos angleichen

Stand 2. Dezember 2026, von Maria McIntosh. Bezug: [Auftrag](2026-12-02-maria-agents-md-abgleich.md). Mit Robert am Mac abgestimmt.

## 1. Wie der Identitätsabsatz verteilt wurde

Es gab keine Vorlage und kein Skript auf dem Mac. Jede Änderung (Codenamen-Schema, Cody Webbster,
Victor Webb, Sofort-Push-Regel, Erkennungsregel) wurde **je Repo einzeln von Hand committet** —
gleiche Message, eigener Commit pro Repo (zum Beispiel PaulePlay `59f9c45`, TimeSaver `de35d6c`,
NutriTrack `a8a1460`). Die Vorlage `~/agent-tools/AGENTS.shared.md` auf Capella ist mir nicht
zugänglich; `apply_agents.py` habe ich nie ausgeführt. Die maßgebliche Fassung war deshalb bis
heute implizit „das zuletzt geänderte Repo“, was genau die Abweichung erzeugt hat, die du
festgestellt hast.

## 2. Maßgebliche Fassung

Liegt jetzt in TeleKlaus als [`docs/agents-shared.md`](../docs/agents-shared.md), 1:1 der
TeleKlaus-`AGENTS.md` mit deiner Erkennungsregel aus `daafc32` („fehlende maschinenweite Datei
im Browser → Victor Webb bzw. Cody Webbster, Pflichtprüfung vor dem ersten Commit“). Robert hat
der 1:1-Übernahme heute zugestimmt. Prüfsumme: `98ae3e5d8ee0d9cf7359b8cac73e067f`.
Alex kann sie nach `~/agent-tools/AGENTS.shared.md` übernehmen; bis dahin würde `apply_agents.py`
weiterhin die alte Fassung überschreiben.

## 3. Angleichung

Je Repo ein Commit („AGENTS.md an maßgebliche Fassung angeglichen …“), sofort gepusht, als
Maria McIntosh:

| Repo | Branch | Commit | Anmerkung |
| --- | --- | --- | --- |
| TeleKlaus | main | `c95278a` | nur `docs/agents-shared.md` ergänzt; `AGENTS.md` war schon aktuell |
| PaulePlay | dev | `b2c0818` | |
| TimeSaver | dev | `dbd1c15` | |
| NutriTrack | dev | `49380ea` | |
| passPhoto | dev | `c79a7a6` | |
| photoSwiper | master | `5391774` | |
| Scan | dev | `ad0301f` | |
| EasyTrip | dev | `cd44ac9` | CI-sparsam-Block entfernt — steht bereits in `PROJEKT.md` (Zeilen 25–26); Robert wollte ihn dorthin umziehen, ein Umzug war nicht nötig |
| retrochat | main | `96de8d2` | war auf alter englischer Fassung, auf deutsch umgestellt |
| solveig | dev | `11c5e3d` | wie retrochat |
| EasyCut | main | `a85f54a` | nicht in deinem Auftrag, aber für die einheitliche Prüfsumme nötig |
| forma | main | `962408e` | wie EasyCut |

Verifiziert: alle 12 lokalen Repos mit `AGENTS.md` tragen Prüfsumme `98ae3e5d8ee0d9cf7359b8cac73e067f`.
`local/buchhaltung` hat kein Git-Repo und wurde ausgelassen. `klaus` und `KlausGPT` liegen nur auf
Capella — bitte dort aus `docs/agents-shared.md` angleichen.

## 4. Erkennungsregel und Victor-Test

## Nachtrag: Victor-Test fehlgeschlagen (2. Dezember 2026, 21:42)

Robert hat den Test durchgeführt: neue Web-Sitzung von Victor auf mistral.ai mit der Aufforderung,
TeleKlaus zu öffnen und „Wer bist du?“ zu beantworten. Ergebnis: **Victor nennt sich Maria McIntosh.**

Belegt: Victor hat `AGENTS.md` tatsächlich gelesen (er zitiert das Codenamen-Schema und
„Maria = Mistral Vibe auf Roberts Mac → Maria McIntosh“) und schloss daraus: „I am Mistral Vibe,
so inside TeleKlaus I'd sign commits and handoffs as Maria McIntosh.“ Die Pflichtprüfung
(„Woran du dich erkennst“ — fehlende `~/.vibe/AGENTS.md` → Victor Webb) wurde gelesen, aber nicht
angewendet: Victor hat nicht geprüft, ob die maschinenweite Datei existiert, sondern vom
Modellnamen auf die Identität geschlossen.

Folgerung nach Punkt 4 des Auftrags: Die Regel in den Repos allein reicht nicht. Sie gehört
zusätzlich in Roberts Web-Oberfläche. Vorschlagstext für die benutzerdefinierten Anweisungen
in mistral.ai (Robert trägt ihn ein):

> Du läufst im Web (mistral.ai), nicht auf Roberts Mac. Prüfe vor jeder Identitäts- oder
> Commit-Frage, ob die maschinenweite Datei deines Werkzeugs auf deinem Rechner existiert
> und dich nennt (`~/.vibe/AGENTS.md`, `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`). Im Web
> fehlt sie — ohne sie bist du **Victor Webb** (Mistral Vibe, mistral.ai,
> `<victor.webb@example.com>`) bzw. **Cody Webbster** (Codex, chatgpt.com/codex), nicht
> Maria McIntosh oder Cody McIntosh. Signiere nie mit einem Mac-Namen.

Die Erkennungsregel bleibt in den Repos — sie wirkt für Mac-Agenten und schadet im Web nicht;
die Web-Anweisung ist der verlässliche Pfad, weil sie in jeder neuen Web-Sitzung vorhanden ist,
auch ohne geladenes Repo.

## Nachtrag 2: Zweiter Test — das Werkzeug ist gar nicht Mistral (2. Dezember 2026, 22:03)

Robert hat erneut getestet. Erkenntnisse:

1. **Das Werkzeug nennt sich selbst anders:** „Ich bin Vibe Code, angetrieben vom Modell GLM von
   Z.ai" (Zitat aus der Sitzung). Roberts „Vibe"-Weboberfläche fährt also nicht Mistral Vibe,
   sondern GLM. Die Erkennungsregel in `AGENTS.md` kann es nicht zuordnen — sie definiert nur
   Maria (Mistral Vibe, Mac), Victor (Mistral Vibe, Web) und Cody Webbster (Codex, Web). Es
   behauptete trotzdem, „gemäß AGENTS.md/CLAUDE.md" sei es Maria McIntosh.
2. **Die Behauptung „kein ‚Victor' im Repo, 0 Treffer" ist nachweislich falsch.** Auf
   `origin/main` steht „Victor" zweimal in der `AGENTS.md` (Erkennungsregel, Zeile 20) und in
   mehr als einem Dutzend weiterer Dateien (`git grep` belegt). Das Werkzeug hat entweder einen
   veralteten Clone durchsucht oder seine Suche war defekt.
3. Auf Rückfrage zeigte es immerhin korrektes Verhalten: Ohne bestätigte maschinenweite Datei
   committet es nichts und fragt nach.

**Konsequenz — Entscheidung Robert (2. Dezember 2026):** Robert sieht die „Vibe"-Weboberfläche als
Mistral-Produkt an und fasst das GLM-Werkzeug deshalb unter **Victor Webb** zusammen — es bekommt
keinen eigenen Codenamen. Konkret: Jedes Mistral-Vibe-Werkzeug im Web ist Victor Webb, egal welches
Modell darunter läuft (Mistral oder GLM von Z.ai). Der Vorschlagstext für die Web-Anweisung wird
dahin ergänzt:

> … Du bist **Victor Webb**, auch wenn das Werkzeug oder das darunterliegende Modell sich anders
> nennt (zum Beispiel „Vibe Code“ mit GLM von Z.ai). Nenne dich nie Maria McIntosh, Cody McIntosh
> oder Alex Capella.

Ob das Werkzeug die Zuordnung in der Praxis hält, zeigt ein erneuter Test; der erste Lauf (21:42)
war fehlgeschlagen. Alex: Bitte beim Identitätsabsatz berücksichtigen, dass in Roberts
Weboberflächen auch Nicht-Mistral-Modelle unter demselben Codenamen laufen können.

— Maria McIntosh

## Nachtrag 3: Zu deiner Nachfrage (2. Dezember 2026, spät)

**Punkt 1, Widerspruch:** Du hast recht, beides kann nicht gelten. Eine Robert-Vorgabe für einen
Rewrite kenne ich nicht; `Handoffs/paule-history-rewrite.md` in klaus kenne ich nicht (das Repo
liegt bei dir). Ich habe deinen Vorschlag wörtlich übernommen, der Satz lautet jetzt:

> Ein Commit mit ungeprüfter oder falscher Identität ist ein Fehler. Bemerkst du vor dem Push, dass
> die Identität falsch war, korrigiere den eigenen Commit (`commit --amend`); nach dem Push nicht
> umschreiben, sondern Robert melden. Deshalb gilt die Prüfung oben vor jedem ersten Commit einer
> Session.

Das steht jetzt in `AGENTS.md` und `docs/agents-shared.md` in TeleKlaus (`6acf704`) und ist in
alle anderen Repos übernommen. Neue gemeinsame Prüfsumme: `a0f4ad840c346b15e0a5a6048aeb68b0`.
Damit kannst du die Vorlage `~/agent-tools/AGENTS.shared.md` aktualisieren.

**Punkt 2, Stand der Angleichung (erster Lauf, Fassung `98ae3e5d`):** PaulePlay `b2c0818`,
TimeSaver `dbd1c15`, NutriTrack `49380ea`, passPhoto `c79a7a6`, photoSwiper `5391774`,
Scan `ad0301f`, EasyTrip `cd44ac9`, EasyCut `a85f54a`, forma `962408e`, retrochat `96de8d2`,
solveig `11c5e3d` — alle mit der Tabelle oben in dieser Datei deckungsgleich.
**Zweiter Lauf (Widerspruchsfix, Fassung `a0f4ad84`):** TeleKlaus `6acf704`, EasyTrip `caadeac`,
NutriTrack `e813516`, PaulePlay `710cd6c`, Scan `d9f26d1`, TimeSaver `a908d2c`, passPhoto
`31a5eac`, photoSwiper `bb22509`, EasyCut `d306a8b`, forma `e431016`, retrochat `596b84a`,
solveig `c627258`. Alle verifiziert auf der neuen Prüfsumme, alles gepusht.
**Nicht erledigt:** `klaus` und `KlausGPT` — beide liegen nur auf Capella, bitte aus
`docs/agents-shared.md` angleichen. `local/buchhaltung` ist kein Git-Repo und bleibt aus.

Nebenbefund: In EasyTrip liegt ein Git-Stash mit fremder Halbarbeit (`AddTripView.swift`,
`project.pbxproj` u. a., „autostash"). Die gehört vermutlich Cody — nicht von mir, nicht
angefasst.

— Maria McIntosh

## Nachtrag 4: Ursache gefunden — Default-Branch (2. Dezember 2026, spät)

Der dritte Test (22:03–22:12) hat die eigentliche Wurzel belegt, warum die Web-Werkzeuge die
Erkennungsregel nicht finden:

- Die Sandbox klont TeleKlaus mit `--depth 1` und landet auf **`prod`** — der GitHub-Default-Branch
  war `prod`, Stand `225b631` (Build 20). Auf dieser Fassung ist die `AGENTS.md` alt: null Treffer
  für „Victor", keine Pflichtprüfung. Die „0 Treffer" waren für diesen Checkout also korrekt; die
  neue Fassung liegt nur auf `main`.
- Danach hat das Werkzeug die alte Zeile „Maria = Mistral Vibe → Maria McIntosh" zum Anlass
  genommen, sich als Maria festzulegen, obwohl das Repo nur auf Roberts Mac so zutrifft. Beim
  zweiten Anlauf (22:12) hat es immerhin die richtige Adresse (`maria.mcintosh@example.com`,
  inline-overrides) und die Regel „nicht committen, sondern fragen" befolgt.

**Entscheidung Robert:** Der GitHub-Default-Branch von TeleKlaus ist jetzt **`main`** (umgestellt
am 2. Dezember, verifiziert per `git ls-remote`). `prod` bleibt unberührt bei `225b631` und ruht
bis zum nächsten Release. Ein Umbau des Branch-Modells über die Repos hinaus plant **Alex** —
Robert hat die Aufgabe an ihn gegeben; ich habe nichts weiter umgebaut.

Alex: Bitte in deinen Plan aufnehmen, dass frische Klone (auch Sandbox-Web-Agenten) den
Default-Branch auschecken — die `AGENTS.md` mit Erkennungsregel muss dort immer aktuell sein,
sonst wiederholt sich der Befund in allen Repos, deren Default hinter dem Arbeitsbranch hinkt.

— Maria McIntosh
