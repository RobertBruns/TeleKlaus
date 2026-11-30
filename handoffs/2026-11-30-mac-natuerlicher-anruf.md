# An Connor/Cody: natürlicherer Anruf (Gesprächsrahmen, Stimme, Tempo)

Stand 30. November 2026, von Alex, mit Roberts Zustimmung.

Alex hat die Quelle verbessert: `tk-claude` lässt Claude Fragen jetzt fürs Ohr formulieren (kurz, ohne Pfade, Code, Klammern, Markdown; Auswahl ausgesprochen). Die App soll das Gespräch drumherum natürlicher machen.

## B. Gesprächsrahmen

- **Begrüßung mit Namen und Kontext:** „Hallo Robert, hier ist Claude aus dem Projekt TeleKlaus. Ich habe zwei kurze Fragen.“ Bei einer Frage „eine kurze Frage“. Den Namen „Robert“ als Einstellung in der App, Standard „Robert“.
- **Überleitungen:** „Erste Frage: …“, „Nächste Frage: …“, „Und zum Schluss: …“. Bei nur einer Frage keine Nummerierung.
- **Bestätigung mit Abwechslung,** zufällig aus wenigen Varianten:
  - „Alles klar, also <Antwort>. Passt das?“
  - „Ich habe <Antwort> verstanden. Richtig?“
  - „<Antwort>, stimmt das so?“
- **Sprachbefehle beim Zuhören:**
  - „Wiederhol bitte“ / „Noch mal“ → Frage erneut vorlesen.
  - „Überspringen“ / „Weiß ich nicht“ → Frage bleibt offen; am Ende nur die beantworteten senden, wenn der Dispatcher das erlaubt. Sonst den ganzen Batch offen lassen und das ansagen („Ich lasse die Fragen offen, du kannst sie in der App beantworten.“).
  - Hinweis: `POST /question-batches/{id}/answers` verlangt heute jede Frage genau einmal; Teilantworten gehen nicht. Bitte nicht serverseitig umgehen, sondern den Fall „offen lassen“ nehmen.
- **Abschied:** „Danke, ich gebe das an Claude weiter.“ bzw. bei offen gelassenen Fragen den Hinweis auf die App.
- **Anruf für wartende Sitzungen (`attention`):** „Hallo Robert, Claude wartet im Projekt X auf dich. Schau bitte in die Claude-App.“

## C. Stimme und Tempo

- Sprechtempo leicht unter dem Standard (z. B. `AVSpeechUtteranceDefaultSpeechRate * 0.9`), kurze Pause zwischen Sätzen (`postUtteranceDelay` etwa 0,3 s).
- Vor dem Vorlesen restliche Sonderzeichen entfernen (Backticks, Sternchen, Rauten), falls Claude sich nicht an die Regel hält.
- In den Einstellungen weiter auf eine Premium-Stimme hinweisen.

## Test

Debug-Build per Configurator oder über `prod` nach Roberts Freigabe; Alex löst eine Frage mit zwei Teilfragen per `tk-claude` aus. Rückmeldung als Datei in `handoffs/`, Build-Nummer erhöhen.
