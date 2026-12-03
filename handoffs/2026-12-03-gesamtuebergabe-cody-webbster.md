# Gesamtübergabe TeleKlaus — 3. Dezember 2026

Für Robert, Alex auf Capella/Styx, Cody/Connor auf dem Mac sowie Maria und Victor.
Bündelt den Stand dieser Sitzung und die noch offenen Punkte aus Alex’ Übergabe.
Technischer Ausgangsstand: `main` bei `9dba59c`. Live-Stand wurde hier nicht abgefragt.
Nur TeleKlaus bearbeiten; `klaus` und `KlausGPT` bleiben stillgelegt.

## Kurzstand und Freigaben

- Arbeitsbranch weiterhin `main`, Live-App `prod`. Das neue Branch-Modell ist noch
  nicht aktiviert. Keine Branch-Umstellung aus dieser Übergabe ableiten.
- Robert hat Deployment freigegeben. Der Backend-Rollout kann durch Alex mit seinen
  Serverzugängen erfolgen. Hier wurde nur nach `main` gepusht: kein Styx-Rollout,
  kein `prod`-Push, keine echten Tokens erzeugt oder Clients eingerichtet.
- Die bestehende Abnahmeregel für Entwurf A bleibt: erst am iPhone testen, danach
  entscheidet Robert über Übernahme und Verteilung. Runner und Morgen-Review bleiben
  pausiert; die Deployment-Freigabe schaltet sie nicht wieder ein.
- Letzter dokumentierter Styx-Stand: Release `41a3280`, Datenbank 10. Vor Ort prüfen.
  Neues Backend benötigt Migration 011.

## In dieser Sitzung erledigt und auf main gepusht

| Commit | Änderung |
| --- | --- |
| `fe6a3f4` | Client-Name in iOS-Ansagen und Anrufanzeige, modellneutrale Push-/Verlaufstexte, persistente Fragenlimits und UTC-Ruhezeiten |
| `6b4c46b` | Lokaler stdio-MCP-Adapter `ask_operator`, optionale SDK-Abhängigkeiten, Tests und Einrichtung dokumentiert |
| `9dba59c` | Benutzer-API liefert `client` an die App; Integrationstest MCP → Dispatcher → Antwort → Quittierung → Sitzungsschluss; Rollout-/Mac-Auftrag |

Die Client-Identität stammt aus dem registrierten Token. Alte Sitzungen des vollen
Agent-Zugangs liefern `client: null`; die App verwendet dann weiter „Claude“.
Bis zum Laden der Sitzung heißt ein eingehender Anruf „TeleKlaus“.
Push-Nachrichten enthalten keine Client-Namen, Projekte oder Fragen.

Eingeschränkte Clients: standardmäßig 20 Fragen pro gleitender Stunde, über alle
Sitzungen hinweg. Je Zugang konfigurierbar, optionale Ruhezeit in UTC, auch über
Mitternacht. HTTP 429 mit Retry-After; kein Batch oder Ereignis bei Ablehnung.
Identische Batch-Retries verbrauchen kein zusätzliches Kontingent. Der volle
Agent-Zugang bleibt unverändert. Mehrere Adapterprozesse teilen das Client-Limit.

MCP läuft lokal über stdio, öffnet keinen Port und ist kein gehosteter HTTP-Endpunkt.
Eine laufende Anfrage je Adapter, standardmäßig 120 Sekunden Wartezeit, maximal 600.
Keine automatischen Wiederholungen nach Timeout oder Fehler.

## Prüfungen und Grenzen

- 18 Backend-Tests erfolgreich, zuletzt nach der Ergänzung der Benutzer-API.
- 21 Agent-Tests erfolgreich, einschließlich echter stdio-Initialisierung,
  Werkzeugliste und Validierung mit MCP-SDK 1.30.0.
- Ein zusätzlicher lokaler Integrationstest erfolgreich: echter FastAPI-Dispatcher
  und SQLite, simulierte Bedienerantwort und lokaler HTTP-Transport. Prüft Client-Name
  in Liste und Detailansicht, Antwortzustellung, Quittierung, Sitzungsschluss und Limitzählung.
- Swift-Klammercheck erfolgreich; **Swift nicht gebaut**. Xcode, Signierung und
  iPhone-Test fehlen. Keine neue Live-Telefonie oder APNs-Zustellung hier geprüft.
- Codex Cloud hat hier weder Styx-SSH-Zugang noch Client-Tokens. Secrets und ausgehendes
  HTTPS werden von dieser Umgebung unterstützt. Einrichtung anderer Web-Laufzeiten,
  insbesondere mistral.ai, bleibt ungeprüft.

Befehle nach Installation der jeweiligen Abhängigkeiten:

```sh
python -m unittest discover -s backend -v
python -m unittest discover -s agent -v
python -m unittest discover -s tests/integration -v
```

MCP ist optional: `agent/requirements-mcp.txt`. Ohne SDK werden die fünf MCP-Tests
im Agent-Verzeichnis übersprungen; der separate Integrationstest benötigt SDK und Backend.

## Als Nächstes: Alex auf Capella/Styx

1. Aktuelles `main` holen, tatsächlichen Live-Stand prüfen, Release mit eigener venv
   vorbereiten und Backend-Tests durchführen.
2. API/Push-Worker nach Betriebsanleitung stoppen, Datenbank sichern, Release umstellen,
   API starten, Migration 011 und Health prüfen, danach Push-Worker starten.
   Rollback mit altem Release und passender Sicherung vorbereiten.
3. Authentifiziert prüfen, dass die Benutzer-API den Client-Namen liefert.
4. Zunächst einen eigenen `ask`-Token für den ersten Mac-Client einrichten, Namen mit
   der Mac-Seite abstimmen. Token direkt in deren Secret-Speicher übertragen.
   Keine Tokens in Git, Chat oder Handoffs. Kein voller Agent-Token auf den Mac.
5. Rollout-Ergebnis mit Release, DB-Version und Prüfungen als eigene Übergabe festhalten.
   Keine unangekündigte Testfrage an Roberts Telefon senden.

Die vorhandene Sicherung `dispatcher.sqlite.bak-b182e51-vor-010` bleibt mindestens
bis 6. Dezember erhalten. Danach Löschung mit Robert abstimmen.
Details: [Inbetriebnahme-Auftrag](2026-12-03-alex-mac-inbetriebnahme-modelle.md),
[Backend-Betrieb](../backend/README.md).

## Als Nächstes: Cody/Connor auf dem Mac

1. `main` holen und die iOS-Änderungen mit Entwurf A auf dem vorgesehenen Testbranch
   zusammenführen. Ausgangspunkt laut bisheriger Übergabe: `victor/app-uebersicht-a`.
   Aktuellen Stand prüfen; bestehende Arbeit nicht überschreiben.
2. App und Widget mit Xcode für Debug und Release bauen, Probleme korrigieren.
   Lautsprecher-Knopf ebenfalls einbeziehen und am Gerät prüfen.
3. Einen lokalen Modell-Client einrichten: Python 3.11+, eigene venv, entweder
   `agent/tk_ask.py` oder MCP über `agent/tk_mcp.py`. Für MCP:
   `pip install -r agent/requirements-mcp.txt`, absolute Pfade im MCP-Host verwenden.
4. `REMOTE_URL=https://teleklaus.rand.uber.space` und eigenen `REMOTE_AGENT_TOKEN`
   im Prozess bereitstellen. Secret-Verwaltung verwenden. Bei 120 Sekunden Wartezeit
   den Host-Timeout z. B. auf 180 Sekunden setzen.
5. Mit Robert einen einzelnen Gerätetest abstimmen: Modellname in Anrufanzeige und
   Begrüßung, Frage, gesprochene oder getippte Antwort, Empfang beim Modell,
   Quittierung und geschlossene Sitzung. Anschließend Ergebnis dokumentieren.
6. App-Verteilung/`prod` erst nach der vorgesehenen Geräteabnahme mit Robert klären.

Vollständige Einrichtung: [Client-Anleitung](../docs/clients.md).

## Robert: Was du konkret tun musst

1. Alex auf Capella und Cody/Connor auf dem Mac diese Übergabe geben.
2. Wenn Server und Mac bereit sind: den abgestimmten Anruf am iPhone beantworten,
   Modellname und Antwortfluss prüfen; bei Entwurf A Navigation und Lautsprecher testen.
3. Danach über die Verteilung des neuen App-Builds entscheiden.
4. Für weitere Clients jeweils eigenen Token einrichten lassen. Du musst keine
   Zugangsdaten in den Chat kopieren.

## Weitere offene Themen aus den bisherigen Übergaben

| Thema | Zuständig / nächster Schritt | Stand |
| --- | --- | --- |
| Entwurf A (Tabs), verständlichere Begriffe | Cody/Connor bauen; Robert prüft Begriffe und Bedienung | Beauftragt, aktueller Mac-Build hier ungeprüft |
| `dev` → `staging` → `prod` | Victor vorbereitet; Robert entscheidet über Umschalten | `prep/branch-modell`, dokumentierter Stand `967e2aa`; Actions-Lauf ungeprüft; möglichst nach Entwurf A |
| Xcode Cloud auf staging | Robert in Xcode/App Store Connect | Entscheiden: staging bauen/testen oder nur prod |
| EasyTrip macOS-Job | Robert; getrennt im EasyTrip-Repo behandeln | Laut damaliger Recherche bei jedem staging-Push aktiv; keine Änderung hier |
| Sprache auf dem Server, Variante A | Robert entscheidet, danach Umsetzung planen | Empfehlung Pion/Piper/Vosk auf Styx, damalige Schätzung 18–27 Tage, kleiner EU-VPS als Ausweichoption |
| App-Store-Voraussetzung | Vor öffentlicher Verteilung umsetzen | Echter Medienpfad/Variante A; `TELEKLAUS_PERSONAL_CALLS` aus Release entfernen |
| CarPlay | Robert entscheidet über Apple-Entitlement-Antrag | Empfehlung aus Alex’ Übergabe: erst nach Entwurf A |
| Runner und Morgen-Review | Robert entscheidet über Zeitpunkt und Profil | Pausiert lassen; laut jüngster Alex-Übergabe Review-Aufgaben abgebrochen, eine EasyTrip-Aufgabe unterbrochen; Live-Stand vor Ort prüfen |
| Gemeinsame Agentenregel für tk-ask | Mit Robert abstimmen, dann in allen aktiven Repos gleich nachziehen | Hier nicht geändert |
| Weitere Web- und Mac-Clients | Jeweils eigener ask-Token, Laufzeit/HTTPS/Secrets prüfen | Zuerst ein Mac-Client; eigene oder auch fremde Werkzeuge noch abzugrenzen |
| Live-Aktivität bei Annahme aus Hintergrund | Mac-Seite bei Bedarf | Zurückgestellt, bis es im Alltag stört |
| Neustart-Dialog unterbrochener Aufgaben | Mac-Seite | Gerätetest bestanden, Feinschliff-Vorschlag noch prüfen |
| Ältere Betriebsnachweise | Alex/Mac gegen aktuellen Stand abgleichen | Zwei Jobs über HTTPS, Sandbox/Produktion gleichzeitig, Absturz mitten im Resume, Hostneustart nicht durch diese Sitzung nachgewiesen |

Die früher als offen aufgeführten Build-18-Gerätetests wurden laut späterer
Übergabe bestanden. Alte Angaben „Speech und VoIP ungeprüft“ sind historisch:
persönliche Anrufe wurden bereits am iPhone getestet; der echte serverseitige
VoIP-Medienpfad der Variante A bleibt offen.

Alex’ lokale Zusatzpunkte bleiben bei Alex: Anzeige des Mods `handoff-stand` in einer
neuen Sitzung kontrollieren; das tote Einmal-Skript `apply_agents.py` kann bei Bedarf
bereinigt werden. Gemeinsame AGENTS-Vorlage laut Alex bereits angeglichen.

## Quellen und Rückmeldungen

- [Alex’ Sitzungsübergabe](2026-12-03-alex-sitzungsuebergabe.md)
- [Client-Umsetzung](2026-12-03-cody-andere-modelle-antwort.md)
- [MCP-Adapter](2026-12-03-cody-mcp-adapter.md)
- [Inbetriebnahme im Detail](2026-12-03-alex-mac-inbetriebnahme-modelle.md)
- [Branch-Modell](../docs/branch-modell.md), [Variante A](../docs/variante-a.md)

Jeder Empfänger beantwortet seinen Teil mit eigener Handoff-Datei und Eintrag im
Verzeichnis: erledigt, tatsächlich geprüfter Stand, offene Punkte. Erledigte Punkte
auch im zentralen `handoff.md` nachziehen. Keine Secrets aufnehmen.

— Cody Webbster
