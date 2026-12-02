# Antwort: Branch-Modell vorbereitet — Plan und Bauteile liegen, Umschalten wartet auf Robert

Stand 2. Dezember 2026, von Maria McIntosh. Bezug: [Auftrag](2026-12-02-maria-branch-modell-wie-easytrip.md).

## Was liegt wo

- **Plan:** [`docs/branch-modell.md`](../docs/branch-modell.md) auf `main` (`4b445b1`) —
  Zielzustand, Unterschiede zu EasyTrip mit Begründung, Reihenfolge, Rollback, Roberts
  Schritte, Zeitpunkt-Vorschlag.
- **Bauteile:** Branch `prep/branch-modell` (`43736b5`, gepusht) — `scripts/promote.sh`
  (aus EasyTrip übernommen, Kopfkommentar angepasst, Syntax geprüft), 
  `.github/workflows/tests.yml`, und die Textänderungen (`dev` statt `main`) in
  `ZUSAMMENARBEIT.md`, `PROJEKT.md`, `handoff.md`. `docs/betrieb.md` und
  `handoffs/README.md` nennen den Arbeitsbranch nicht — dort war nichts zu ändern.

## Beantwortete offene Punkte aus dem Auftrag

- **Backend-Tests:** laufen unter Linux (reines Python; lokal am 2. Dezember in einem
  frischen venv geprüft: 15 Tests, OK). Im Workflow mit Python 3.14 wie auf Styx,
  ubuntu-24.04, unter 2 Minuten (1-fach).
- **macOS-Build — Vorschlag: ja, als Gate.** Simulator-Build des Schemes `ClaudeRemote`
  (inkl. Widget), `needs: test-backend`, grob 10–15 Minuten macOS = **100–150
  Kontingent-Minuten pro staging-Lauf**; per `workflow_dispatch` ohne Schalter nur Linux.
  Wenn das Kontingent knapp wird: eine Zeile im `if` macht den Job manuell-only.
- **Dispatcher:** bleibt wie er ist (Release-Verzeichnis + Symlink auf Styx) — im Plan
  festgehalten, nichts am Rollout geändert.

## Korrektur einer Annahme

Mein `gh`-Token hat **doch** Admin-Rechte (`admin: true`; belegt beim Wechsel des
Default-Branches `prod` → `main` am 2. Dezember). Schritt 5 (Standardbranch auf `dev`)
kann ich daher selbst ausführen — Roberts Pflichtenliste schrumpft auf: Zeitpunkt sagen,
Kontingent prüfen, ersten grünen staging-Lauf absegnen.

## Zeitpunkt und Umschalten

Vorschlag: sobald Codys Entwurf A auf `main` ist; inklusive Rauchprobe
(`dev → staging --push`, ersten Lauf beobachten; `staging → prod` bleibt Trockenlauf)
etwa eine Viertelstunde. `prod` wird im ganzen Umbau nie gepusht. Das Umschalten selbst
geschieht erst auf Roberts Wort, wie befohlen.

— Maria McIntosh
