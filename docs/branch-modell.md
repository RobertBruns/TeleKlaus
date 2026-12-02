# Branch-Modell: TeleKlaus auf drei Branches umstellen (wie EasyTrip)

Stand 2. Dezember 2026, von Maria McIntosh. Auftrag: [Alex' Übergabe](../handoffs/2026-12-02-maria-branch-modell-wie-easytrip.md).
Analyse-Vorlage: EasyTrip, `handoffs/2026-12-02-maria-branch-modell-staging.md` (liegt im EasyTrip-Repo).
**Noch nichts umgeschaltet.** Die fertigen Bauteile liegen auf `prep/branch-modell` (`43736b5`).

**Nachtrag 2. Dezember 2026, Victor Webb:** Roberts Entscheidung — kein macOS-Job in
Actions („zu teuer", 100–150 Kontingent-Minuten pro Lauf). `staging` läuft nur noch mit
den Backend-Tests auf Linux; die iOS-Prüfung übernimmt Xcode Cloud. Workflow und Texte
sind entsprechend angepasst.

## Zielzustand

| Branch | Rolle | CI |
| --- | --- | --- |
| `dev` | Arbeiten, Standardbranch, alle Agenten und Robert | keiner |
| `staging` | Freigabe-Gate: Push startet `tests.yml` | Backend-Tests (Linux, 1-fach, unter 2 Minuten); die iOS-App baut erst Xcode Cloud auf `prod` |
| `prod` | Release; Xcode Cloud archiviert und lädt nach TestFlight | unverändert |

Beförderung nur per `scripts/promote.sh` (Fast-Forward, Standard Trockenlauf,
`staging → prod` nur bei grünem Lauf auf genau diesem SHA). Der Dispatcher auf
Styx bleibt wie er ist: Release-Verzeichnis und Symlink, nie Branch-Push.

## Unterschiede zu EasyTrip und warum

- **Kein bestehendes CI.** EasyTrip hatte `tests.yml`/`testflight.yml` schon; hier wird
  `.github/workflows/tests.yml` neu angelegt. Es läuft die Backend-Suite
  (`python -B -m unittest` in `backend/`, Abhängigkeiten nur fastapi/uvicorn/httpx/PyJWT —
  reines Python, Linux-tauglich, mit Python 3.14 wie auf Styx). Lokal am 2. Dezember geprüft:
  15 Tests, OK, Laufzeit unter einer Sekunde; der Job bleibt unter ~2 Minuten (1-fach).
- **iOS-Prüfung ohne macOS-Job — das Risiko ist ehrlich zu benennen.** Die App wird erst
  von **Xcode Cloud auf `prod`** gebaut; Compilerfehler fallen damit erst beim Release auf.
  Das ist der Preis dafür, dass ein staging-Lauf nur Linux-Minuten kostet (unter 2 Minuten).
  Mac-Agenten bauen deshalb lokal (`xcodebuild`, Simulator) vor `dev -> staging`, so wie im
  EasyTrip-`PROJEKT.md` für Mac-Modelle beschrieben.
- **Offene Entscheidung für Robert:** Soll es zusätzlich einen **Xcode-Cloud-Workflow auf
  `staging`** geben (Build und Test, ohne TestFlight)? Er würde Compilerfehler vor dem
  Release fangen. Das kann nur Robert in Xcode oder App Store Connect einrichten; Agenten
  können es nicht. Xcode Cloud hat ein eigenes Kontingent, unabhängig von GitHub Actions;
  die Höhe weiß Alex nicht. Kommt der Workflow, gehört sein Ergebnis wie in EasyTrip zur
  Freigabe (`--xcode-cloud-gruen` bei `staging -> prod`).
- **Kein Xcode-Cloud-Check im promote-Skript nötig?** Doch, unverändert: `staging → prod`
  prüft den grünen tests.yml-Lauf auf dem SHA; kann das Skript Check-Runs nicht lesen
  (403), verlangt es `--xcode-cloud-gruen` wie in EasyTrip.
- **Mehrere Agenten arbeiten auf `dev`** (Alex, Cody, Maria, Victor). Die Sofort-Push-Regel
  gilt für `dev`; `staging` und `prod` werden nur per `promote.sh` bewegt, nie direkt gepusht.

## Reihenfolge beim Umschalten (auf Roberts Wort)

1. Vorbereitung ist fertig: `prep/branch-modell` liegt auf origin (`43736b5`).
2. Ruhiges Fenster sicherstellen: Codys Entwurf A (`victor/app-uebersicht-a`, Basis `main`)
   ist gemerged oder Cody pusht kurz vorher. Branches, die auf altem `main` basieren, mergen
   sauber in `dev` — es geht nichts verloren, wenn trotzdem jemand dazwischen pusht.
3. `prep/branch-modell` nach `main` mergen (nur Doku, Skript und Workflow — kein Verhalten
   ändert sich dadurch, `tests.yml` reagiert nur auf `staging`).
4. `dev` aus `main` anlegen und pushen; `staging` aus `dev` anlegen und pushen.
5. Standardbranch auf `dev` stellen. **Korrektur zu Alex' Annahme:** Mein `gh`-Token hat
   Admin-Rechte (`admin: true`, belegt beim Wechsel `prod`→`main` am 2. Dezember) — ich kann
   das selbst, Robert muss nicht tätig werden.
6. Rauchprobe: `scripts/promote.sh dev staging` (Trockenlauf), dann `dev → staging` mit
   `--push` und den ersten `tests.yml`-Lauf beobachten. `staging → prod` bleibt
   Trockenlauf, bis der erste echte Release-Anlass kommt.
7. `main` erst löschen, wenn Robert und Alex den Stand bestätigt haben (Alex auf Capella,
   wo die Repo-Kopie liegt). Lokale Klone behalten `main` als tote Referenz — harmlos.

## Rollback

Jeder Schritt ist einzeln rückgängig zu machen, solange `prod` nicht bewegt wurde:

- Standardbranch zurück auf `main`, dann `dev` und `staging` auf GitHub löschen.
- Texte der Doku sind im selben Commit auf `prep/branch-modell` — ein Revert des Merges
  aus Schritt 3 stellt die alte Sprache wieder her.
- `prod` wurde im ganzen Umbau nie gepusht (Fast-Forward-only, Trockenlauf-Standard);
  Xcode Cloud sieht bis zum ersten Release-Anlass keine Änderung.

Schiefgehen kann danach nur noch das, was auch vorher ging: ein rot gewordener
staging-Lauf blockiert die Freigabe und kostet nur Linux-Minuten (unter 2 Minuten).

## Roberts Schritte

1. **Zeitpunkt sagen** (Vorschlag unten). Alles andere kann ich selbst.
2. **Kontingent prüfen** (GitHub → Settings → Billing → Actions): entfällt weitgehend —
   nach dem Umbau kostet ein staging-Lauf nur Linux-Minuten (unter 2 Minuten); das
   kontoweite Limit (EasyTrip und TeleKlaus teilen es) muss kaum noch beachtet werden.
3. Beim ersten echten Release über das neue Modell: grünen staging-Lauf absegnen.

## Zeitpunkt — Vorschlag

Sobald Codys Entwurf A auf `main` ist (heute Abend oder morgen früh). Das Umschalten
dauert inklusive Rauchprobe etwa eine Viertelstunde; danach committen alle auf `dev`.
Falls Entwurf A länger dauert: auch früher möglich, seine Branch-Basis bleibt kompatibel —
dann jedoch Cody vorher Bescheid geben, damit er gegen `dev` rebased statt zu wundern.

— Maria McIntosh
