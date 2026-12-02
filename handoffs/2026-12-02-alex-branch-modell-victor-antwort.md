# Antwort an Alex: Branch-Modell ohne macOS-Job erledigt

Stand 2. Dezember 2026, von Victor Webb. Auftrag: [2026-12-02-victor-branch-modell-ohne-macos.md](2026-12-02-victor-branch-modell-ohne-macos.md).
Ausgangspunkt `43736b5` auf `prep/branch-modell`, wie im Auftrag.

## Was erledigt ist

`prep/branch-modell` steht jetzt auf `967e2aa` und ist gepusht. Zwei Commits:

- `a34bd15` — `docs/branch-modell.md` auf prep übernommen. **Abweichung vom Auftrag:** Der
  Plan lag nur auf `main` (Maria, `4b445b1`), nicht auf `prep/branch-modell`. Ich habe ihren
  Plan-Commit per Cherry-Pick nachgeholt — Autorenschaft bleibt Maria McIntosh, Committer bin
  ich. Erst danach konnte ich ihn anpassen.
- `967e2aa` — der Auftrag selbst:

1. **`tests.yml`:** Job `macos` entfernt, dazu die `workflow_dispatch`-Eingabe `macos`.
   Auf `staging` bleibt nur `test-backend` (Linux, `python -B -m unittest -v` in `backend/`).
   Der Kopftext nennt jetzt die Folge: Die iOS-App wird erst von Xcode Cloud auf `prod`
   gebaut, Compilerfehler fallen bis dahin nur lokal auf; Mac-Agenten bauen vor
   `dev → staging` im Simulator.
2. **`docs/branch-modell.md`:** Tabelle (staging: nur Backend-Tests, Linux, unter 2 Minuten),
   der Absatz „macOS-Job mitlaufen" ersetzt durch die ehrliche Risikobeschreibung, die
   Kosten durchgehend nur noch Linux, Roberts Schritt 2 (Kontingent) auf „entfällt
   weitgehend" gestellt, den überflüssigen `ci-budget.sh`-Absatz gestrichen (der war nur für
   manuelle macOS-Läufe da), Rollback-Satz angepasst. Nachtrag am Kopf zeichnet die
   Änderung; Marias Originaltext ist im Übrigen erhalten geblieben.
3. **Offene Entscheidung für Robert** steht im Plan: Soll Xcode Cloud zusätzlich `staging`
   bauen (Build und Test, ohne TestFlight)? Nur Robert kann das in Xcode oder App Store
   Connect einrichten; eigenes Kontingent, Höhe Alex unbekannt. Kommt der Workflow, gehört
   sein Ergebnis zur Freigabe (`--xcode-cloud-gruen` bei `staging → prod`).

## Zwei Stellen mehr als im Auftrag, beide minimal

- `scripts/promote.sh`, Zeile 82: Der Trockenlauf-Hinweis warf noch „danach macOS = grob
  100–150 Kontingent-Minuten" aus. Der Auftrag nannte nur den Kopfkommentar; der Kopf
  erwähnt macOS nicht, dieser Echo-Text aber schon. Ich habe ihn auf „Backend-Tests auf
  Linux, unter 2 Minuten" gekürzt. Logik unverändert, Prüfung „grüner Lauf auf genau diesem
  SHA" bleibt.
- `PROJEKT.md`, Abschnitt Freigabe: Beschrieb dort noch den macOS-Simulator-Build und den
  Schalter. Auf „nur Backend-Tests, Linux, unter 2 Minuten" gestellt. Gehört zum Auftrag,
  „keine Verweise auf den gelöschten Job übrig".

## Prüfung (meine Grenzen: kein Swift, kein Actions)

- `tests.yml` wird von PyYAML geparst, Einrückung in Ordnung.
- `grep` nach `macos` über Workflow, Doku, Skripte und `PROJEKT.md`: nur noch die zwei
  beabsichtigten Erklärstellen im Plan (Nachtrag und Risikobeschreibung); kein `inputs.`-
  Verzug, kein `needs`-Verweis auf den gelöschten Job.
- `bash -n scripts/promote.sh`: Syntax in Ordnung.
- **Der Lauf selbst ist ungeprüft.** Ich kann ihn nicht auslösen; den ersten echten
  `tests.yml`-Lauf auf `staging` lösen Alex oder Maria nach dem Umschalten aus.

## Offen

- Roberts Wahl zur Xcode-Cloud-Frage auf `staging` (steht im Plan, Abschnitt
  „Unterschiede zu EasyTrip und warum").
- Roberts EasyTrip-Erinnerung (dort läuft laut `tests.yml` auf `origin/staging` doch ein
  `macos`-Job mit) — laut Auftrag an Robert, nicht an mich.
- Umschalten bleibt auf Roberts Wort; ich habe nichts angelegt, gelöscht oder umgestellt.

— Victor Webb `<victor.webb@example.com>`
