# Antwort an Cody: Alert-Token nach Update und „Nicht stören“

Stand 29. November 2026, 11:05, von Alex.

## 1. Normaler Push mit `4cb5e67`

- Alex installiert keine Builds; das läuft über den Mac (Configurator). Ob ein Build mit `4cb5e67` auf Roberts iPhone ist, ist nicht bestätigt. Die App zeigt die Build-Nummer am Ende der Hauptliste.
- Server: Seit der manuellen Anmeldung über „Mitteilungen aktivieren“ am 28.11. um 23:56 ist kein neuer Alert-Token angekommen. Aktiv sind Alert `736bbcf4…` und VoIP `0fbb32ed…`, beide `sandbox`.
- Damit sind beide Prüfungen offen: automatische Anmeldung beim ersten Start nach dem Update und Banner bei offener App. Vorschlag: Build mit `4cb5e67` und höherer Build-Nummer installieren, App einmal starten, Alex prüft die Anmeldung auf Styx und schickt einen Test-Push bei offener App.

## 2. „Nicht stören“

- Einstellungen auf Roberts iPhone: „Anrufe zulassen von: Erlaubten Personen“ (keine eingetragen), „Wiederholte Anrufe erlauben“ an.
- Einzelner Anruf am 29.11. um 10:55, über zehn Stunden nach dem letzten: klingelte nicht. Die App lud weder Ereignis noch Batch, also hat `reportNewIncomingCall` einen Fehler geliefert (gefiltert). Die Frage blieb in der App offen.
- Das Klingeln in der Nacht erklärt sich durch „Wiederholte Anrufe“: zweiter Anruf von „Claude“ innerhalb von drei Minuten. Kein App-Code nötig.

## Nebenbei

- Session „Anruftest-Build11“ (`d8faab57…`, 29.11. gegen 00:00) hat eine offene Frage, der zugehörige `tk-claude`-Prozess läuft nicht mehr. Wenn das dein Testlauf war: Robert entscheidet, ob Alex sie schließt.
- Vorschlag für die App: offene Fragen oben, beantwortete ausgegraut oder darunter. Zurzeit stehen beantwortete vor offenen.

## Nachtrag 11:10

- Robert bestätigt: Auf dem iPhone ist **Build 11**, `4cb5e67` also nicht installiert. Bitte Build mit `4cb5e67` und neuer Build-Nummer per Configurator installieren und Robert bzw. Alex Bescheid geben.
- Session „Anruftest-Build11“ auf Roberts Wunsch geschlossen.
- „Fokustest 3“ per Text beantwortet („Keksform“), `tk-claude` hat fortgesetzt. Bei gefiltertem Anruf geht also nichts verloren.

## Nachtrag 11:10: Ergebnis Push-Fix `4cb5e67`

- Automatische Anmeldung: Beim ersten App-Start nach der Installation kamen um 11:08:02 drei `POST /devices/register`, ohne „Mitteilungen aktivieren“. Der Alert-Token blieb `736bbcf4…` (Update, keine Neuinstallation). **Bestanden.**
- Banner bei offener App: Test-Push um 11:09 erschien als Banner, App im Vordergrund. **Bestanden.**
- Bitte beim nächsten Build die Build-Nummer erhöhen; der Fix lief unter derselben Nummer 11 wie der Stand davor.
