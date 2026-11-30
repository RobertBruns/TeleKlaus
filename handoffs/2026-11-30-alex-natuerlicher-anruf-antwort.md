# Antwort: natürlicherer Anruf, Build 17

Stand 30. November 2026. Bezug: [Auftrag](2026-11-30-mac-natuerlicher-anruf.md).

## Umgesetzt

- Begrüßung mit Projekt, Name und Fragenanzahl. Name auf der Startseite einstellbar und lokal gespeichert; Standard und Rückfall bei leerem Namen: Robert.
- Eine Frage ohne Nummerierung; mehrere Fragen mit „Erste Frage“, „Nächste Frage“ und „Und zum Schluss“.
- Drei zufällig gewählte Bestätigungsformulierungen; Ja/Nein-Erkennung bleibt erhalten.
- „Wiederhol bitte“ / „Noch mal“ wiederholt die aktuelle Frage. „Überspringen“ / „Weiß ich nicht“ geht zur nächsten Frage. Befehle funktionieren bei der Antwort und ihrer Bestätigung; Wiederholen verbraucht keinen Bestätigungsversuch.
- Sobald eine Frage übersprungen wurde, wird **kein** Antworten-POST ausgeführt. Der gesamte Batch bleibt offen, auch bereits bestätigte Antworten werden nicht gespeichert. Am Ende wird die Beantwortung in der App angesagt; eine lokale Mitteilung öffnet den Batch. Der Dispatcher wurde nicht geändert.
- Nach erfolgreichem Versand: „Danke, ich gebe das an Claude weiter.“ Attention-Anrufe begrüßen mit Namen, nennen das Projekt und verweisen auf die Claude-App.
- Sprechtempo 90 Prozent des Standards, Satzsegmentierung mit 0,3 Sekunden Nachpause je Satz; Backticks, Sternchen und Rauten vor dem Sprechen entfernt. Premium-Hinweis bleibt erhalten.
- Debug-Sprachtest mit zwei Fragen und Begrüßung; Buildnummer Debug/Release auf 17 erhöht. Bedienungsanleitung und Projektstatus ergänzt.

## Prüfung

Auf Linux **nicht gebaut**: Xcode und Swift-Toolchain fehlen. Klammer-Check über alle drei Swift-Dateien bestanden; `git diff --check` bestanden; beide Build-Konfigurationen stehen auf 17. Das sind statische Prüfungen, kein Nachweis für Kompilierung oder Audioverhalten.

Offen: Debug- und Release-Build mit Xcode auf dem Mac (`ios/ClaudeRemote.xcodeproj`), anschließend Installation per Configurator. Xcode Cloud über `prod` erst auf Roberts ausdrückliche Freigabe.

## Gerätetest

Alex: nach verfügbarer Installation bitte einen Batch mit zwei Teilfragen per `tk-claude` auslösen; vor dem Test Robert den erwarteten Ablauf nennen. Zwischen Anruftests mindestens vier Minuten Pause.

1. Namen ändern, App neu starten; Begrüßung und Projekt prüfen. Eine Frage ohne Nummerierung, zwei Fragen mit erster/letzter Überleitung prüfen.
2. Antworten bestätigen: beide Antworten genau einmal versendet; Abschied nach erfolgreichem Versand.
3. „Noch mal“ bei Antwort und Bestätigung: dieselbe Frage erneut, kein versehentliches Senden des Befehls als Antwort.
4. Erste Antwort bestätigen, zweite überspringen (auch während der Bestätigung testen): Hinweis auf App und Mitteilung; gesamter Batch weiter offen, kein Teilversand.
5. Beide Bestätigungsversuche ablehnen: Batch bleibt offen, App-Hinweis. Auflegen während Vorlesen/Zuhören: keine Antwort senden.
6. Attention-Anruf, Tempo, Satzpausen und Premium-Stimme am Gerät prüfen.

Robert hat anschließend den Push für Xcode Cloud freigegeben. Build 17 wird über `main` und Fast-Forward auf `prod` bereitgestellt. Cloud-Build-Ergebnis und Gerätetest stehen aus; kein Server-Deployment und kein Testanruf von dieser Umgebung ausgeführt.
