# Befund: Anruf trotz „Nicht stören“

Stand 29. November 2026, von Alex. Für Robert, Connor und Cody.

## Beobachtung

- Debug-Build 11, „Nicht stören“ aktiv, iPhone gesperrt. Zwei `tk-claude`-Fragen um 00:04 und 00:06, beide von „Claude“. Robert: Es klingelte trotz „Nicht stören“. Ob schon der erste Anruf klingelte, ist offen.
- Beide Läufe sind beendet und ihre Sessions geschlossen (keine Antwort gegeben).

## Recherche

- Laut Apple respektiert CallKit „Nicht stören“ von sich aus ([Apple Developer Forums](https://developer.apple.com/forums/thread/119060), [PushKit-Doku](https://developer.apple.com/documentation/pushkit/responding-to-voip-notifications-from-pushkit)). Wie „Erlaubte Personen“ für VoIP-Anrufe gelten, ist nicht dokumentiert.
- Naheliegende Erklärung: „Wiederholte Anrufe“ (Standard an) lässt einen zweiten Anruf desselben Anrufers innerhalb von 3 Minuten durch. Unbestätigt.
- Fokus-Status per `INFocusStatus` braucht Nutzerfreigabe, `isFocused` gilt aus Sicht der eigenen App (in „Erlaubte Apps“ immer `false`) und sagt nicht verlässlich voraus, ob etwas durchkommt ([INFocusStatus](https://developer.apple.com/documentation/intents/infocusstatus), [Communication Notifications und Fokus](https://developer.apple.com/documentation/usernotifications/handling-communication-notifications-and-focus-status-updates), [Forum](https://developer.apple.com/forums/thread/856012)). Ein VoIP-Push muss weiterhin immer als Anruf gemeldet werden; seit iOS 26 beendet das System Apps, die das nicht tun ([Forum](https://developer.apple.com/forums/thread/817976)).

## Nächster Test (mit Robert)

1. Einstellungen → Fokus → Nicht stören → Personen: notieren, was bei „Anrufe erlauben von“ und „Wiederholte Anrufe“ steht.
2. „Nicht stören“ an, mindestens 4 Minuten keinen TeleKlaus-Anruf, dann genau ein Anruf.
3. Bleibt es still: Verhalten wie gewünscht, Ursache waren wiederholte Anrufe. Klingelt es: App-Lösung nötig (Fokus-Status an den Server melden, Server schickt dann normalen Push statt VoIP). Vorher Aufwand und Zuverlässigkeit mit Robert abwägen.
