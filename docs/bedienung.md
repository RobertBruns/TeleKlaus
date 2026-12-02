# TeleKlaus im Alltag

## Wann ruft TeleKlaus an?

- Braucht eine selbstständig laufende Aufgabe eine Entscheidung, schickt TeleKlaus eine Mitteilung und versucht, dich anzurufen.
- Wartet Claude in einer Sitzung, an der du gerade arbeitest, kommt zuerst nur eine Mitteilung. Nach zehn Minuten kann ein Anruf folgen. Wenn die Sitzung inzwischen weiterarbeitet, entfällt der Anruf.
- Meldet eine Aufgabe ein Ergebnis oder einen Fehler, kommt eine Mitteilung.

TeleKlaus hat vier Tabs: **Fragen · Aufgaben · Verlauf · Einstellungen**. Der Tab **Fragen** beginnt oben mit **Wartet auf dich**: dort stehen offene Fragen und unterbrochene Aufgaben, sonst die Zeile „Alles erledigt.“ Der Fragen-Tab zeigt ein Zähler-Symbol, solange eine Frage offen ist.

## Eine Aufgabe abgeben

Öffne in TeleKlaus **Aufgaben → Neue Aufgabe** (Plus-Knopf oben rechts), wähle ein Projekt und beschreibe, was passieren soll. Beispiel: „Schau dir die letzten Änderungen an und sag mir, ob ein Test fehlt.“ Aktiviere **Nur lesen**, wenn Claude das Projekt nur ansehen soll.

Unter **Aufgaben** siehst du den Stand und das Ergebnis. Tippe auf eine Aufgabe für den ganzen Auftragstext. Solange dort **Wartet** steht, kannst du sie abbrechen. Eine Aufgabe, die auf deine Antwort wartet, hält auch die nächste Aufgabe auf.

Bei **Unterbrochen – bitte prüfen** schau zuerst nach, ob die Aufgabe schon Änderungen vorgenommen hat. Über **Erneut starten** und die anschließende Bestätigung legst du eine neue Aufgabe mit demselben Projekt und Auftrag an.

Auf dem Mac oder in einer Claude-Sitzung auf Capella kannst du eine Aufgabe auch mit `tk-job` einreihen:

```sh
tk-job new TeleKlaus "Schau nach, ob die letzten Änderungen einen Test brauchen." --profil lesen
```

Auf dem Mac leitet `tk-job` den Auftrag per SSH weiter. `tk-job list` zeigt die letzten Aufgaben. Aufträge aus der App, vom Mac und aus Claude-Sitzungen laufen immer auf Capellas Kopie des Projekts.

## Antworten

Den Namen für die Begrüßung kannst du unter **Einstellungen → Sprachanrufe** ändern; Standard ist „Robert“. Nimm den Anruf an und sprich deine Antwort. TeleKlaus liest sie zurück. Sag „Ja“ oder „Ja, genau“, wenn sie stimmt. Bleibt die Bestätigung aus, kannst du die Frage über die Mitteilung öffnen und als Text beantworten. Mit „Wiederhol bitte“ oder „Noch mal“ lässt du die aktuelle Frage erneut vorlesen, auch während der Bestätigung. „Überspringen“ oder „Weiß ich nicht“ geht zur nächsten Frage. Sobald eine Frage übersprungen wird, bleibt der gesamte Fragenblock offen: Auch bereits bestätigte Antworten werden nicht gesendet. Beantworte den Block anschließend in der App unter **Fragen**.

Wenn du einen Anruf ablehnst, bleibt die Frage in der App offen. Bei **Nicht stören** kann das iPhone einen Anruf stummschalten. Ist **Wiederholte Anrufe erlauben** aktiv, kann ein zweiter Anruf kurz danach trotzdem klingeln.

Im Fragebatch steht **Senden** auch bei geöffneter Tastatur oben in der Leiste. Beim Wischen im Formular lässt sich die Tastatur schließen.

## Mitteilungsstatus

Unter **Einstellungen → Mitteilungsstatus** zeigt TeleKlaus auf einen Blick, ob Fragen und Anrufe dieses iPhone erreichen: ob Mitteilungen erlaubt sind, wann sich das iPhone zuletzt beim Dispatcher angemeldet hat (normaler Push), wann das VoIP-Token für Anrufe angemeldet wurde, ob Mikrofon und Spracherkennung erlaubt sind und ob der Build die Sandbox (Entwicklung) oder Produktion nutzt. Bei einem Warndreieck steht darunter in einem Satz, was zu tun ist. Fehlt eine Berechtigung, öffnet ein Knopf die iOS-Einstellungen für TeleKlaus.

Bei aktivierten persönlichen Sprachfunktionen zeigt **Stimme** den Namen und die Qualität der von TeleKlaus ausgewählten deutschen Systemstimme. Zusätzliche Stimmen lassen sich in den iOS-Einstellungen unter **Bedienungshilfen → Gesprochene Inhalte → Stimmen → Deutsch** laden.

## Morgen-Review

Nach der Einrichtung prüft TeleKlaus werktags ab 7:40 Uhr Änderungen der letzten 24 Stunden in bis zu fünf Projekten. Claude meldet gefundene Probleme und fragt, welche du beheben lassen willst. Ohne Befund meldet Claude die Aufgabe als fertig.

## Andere Assistenten

Andere Helfer und Skripte können dir mit `tk-ask` eine Frage stellen, etwa `tk-ask "Welchen Entwurf soll ich nehmen?"`. [Anleitung für andere Clients](clients.md)

## Wenn nichts klingelt

1. Öffne **Fragen** in TeleKlaus und prüfe, ob eine Frage offen ist. Du kannst dort sofort per Text antworten.
2. Öffne **Einstellungen → Mitteilungsstatus** und folge den Hinweisen hinter den Warndreiecken.
3. Prüfe in den iPhone-Einstellungen, ob ein Fokus aktiv ist, der TeleKlaus stummschaltet.
4. Prüfe in TeleKlaus, ob **Sprachanrufe aktivieren** eingerichtet wurde. Falls nur der normale Push fehlt, öffne TeleKlaus einmal und prüfe die Verbindung.
