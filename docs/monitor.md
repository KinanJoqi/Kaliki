# Messarchiv und Engpassanalyse

`jarvis.py status --json` und der Befehl `monitor record` verwenden dieselbe Erfassung. Das Archiv schreibt pro Gerät und Zeitpunkt genau einen Datensatz. Ein Gerät ist ein frei gewähltes Label. Zeitangaben werden vor dem Vergleich auf UTC und sechs Nachkommastellen vereinheitlicht. Ein zweiter identischer Import wird gezählt, ein widersprüchlicher Datensatz rollt den gesamten Import zurück.

```bash
python3 -m monitor --db demo.sqlite --host laptop import examples/pressure.jsonl
python3 -m monitor --db demo.sqlite --host laptop export --since 2026-03-01T10:00:00Z --until 2026-03-01T10:10:00Z
python3 -m monitor --db demo.sqlite --host laptop report --format html > systembericht.html
python3 -m monitor --db live.sqlite --host mein-linux record
```

Der Zeitfilter schließt den Beginn ein und das Ende aus. RAM ohne Messwert bleibt als unbekannt erhalten. Das Verhältnis von frei zu gesamt bildet die Grundlage der Plattenanalyse. Reservierte Blöcke können dazu führen, dass freier und belegter Platz zusammen kleiner als die Kapazität sind.

## Beispielinterpretation

Die Beispielserie enthält einen langsamen Rückgang des freien Speichers, eine Erholung und eine lange Unterbrechung. Bei höchstens 15 Prozent beginnt eine Phase. Erst ab 22 Prozent endet sie als erholt. Dazwischen bleibt ihr Zustand stabil. Ein fehlender RAM-Wert beendet nur die RAM-Phase. Eine Zeitlücke von mehr als 900 Sekunden trennt bei beiden Ressourcen die Beobachtungen. Ein offenes Ende wird im Bericht ausdrücklich als solches markiert.

Eine Phase enthält die erste und letzte tatsächlich beobachtete belastete Messung. Die Gründe `recovered`, `missing`, `time-gap` und `end-of-series` erhalten die unterschiedlichen Beweisgrenzen. Zwei Stichproben belegen keine durchgehende Belastung zwischen ihnen.
