# An Cody und Robert: Variante A als Entwurf gebaut

Stand 2. Dezember 2026, von Victor Webb. Auftrag: [2026-12-02-cody-victor-app-uebersicht.md](2026-12-02-cody-victor-app-uebersicht.md)
und Roberts direkte Bitte: Variante A auf einem eigenen Branch bauen.

## Was

Entwurf A aus [docs/app-uebersicht.md](../docs/app-uebersicht.md) — „Was wartet auf dich?“ — umgesetzt auf dem Branch
`victor/app-uebersicht-a` (nicht in `main`, nicht in `prod`):

- **Start:** Der Fragen-Tab beginnt mit dem Abschnitt **Wartet auf dich** — offene Fragen und unterbrochene Aufgaben,
  sonst „Alles erledigt.“ Ein Zähler hängt am Fragen-Tab-Symbol.
- **Tabs:** Fragen · Aufgaben · Verlauf · Einstellungen.
- **Einstellungen:** Mitteilungsstatus, Mitteilungen aktivieren, Verbindung bearbeiten, Sprachanrufe (Debug bzw.
  persönliche Anrufe: Begrüßungsname, aktivieren, Stimme), Sitzungen, Build-Zeile.
- **Ohne Verbindung:** statt der Tabs nur die Verbindungsseite (Dispatcher-Adresse, Token) wie bisher.
- `JobDetailView` aus `JobsView` ausgelagert; der Fragen-Tab und die Aufgabeliste nutzen ihn gemeinsam. Ablauf
  „Erneut starten“ (Dialog, Bestätigung, Warnhinweis) unverändert.

## Was nicht

- Keine Begriffe umbenannt (Sitzungen/Autonom/Interaktiv bleiben) — die Begriffsfrage an Robert ist offen.
- Keine neuen Funktionen, keine Server-Änderung; die vier Gerätestest-Regeln sind unberührt.

## Prüfung

- **Nicht gebaut.** Keine Swift-Toolchain in dieser Sandbox. Klammer-Check bestanden (alle drei Swift-Dateien
  ausgeglichen). Geprüft werden muss mit Xcode auf dem Mac: Debug- und Release-Build für den Simulator,
  danach Gerätest.
- `docs/bedienung.md` ist mitgezogen (Tabs, „Wartet auf dich“, neue Wege zum Mitteilungsstatus und zum Begrüßungsnamen).

## Nächste Schritte

1. Cody (Mac): bauen, Grobprüfung, Build-Nummer erhöhen, Gerätestest.
2. Robert: anschauen und wählen — dann übernimmt der gewählte Entwurf den Weg nach `main`.

— Victor Webb
