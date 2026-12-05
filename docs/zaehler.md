# Kurzzeitmessung mit Linux-Zählern

```bash
python3 -m monitor counters --interval 1
```

Der Befehl nimmt zwei lokale Stichproben mit einer monotonen Uhr. Aus `/proc/stat` stammen CPU-Zeiten, aus `/proc/net/dev` kumulierte Byte- und Fehlerzähler je Schnittstelle. Es werden keine Pakete mitgeschnitten. Auch Loopback-Schnittstellen können auftauchen.

Die CPU-Auslastung wird über die Differenz der Gesamtticks berechnet. Leerlauf und I/O-Wartezeit werden als nicht beschäftigt gewertet. Gastzeiten sind in den Benutzerzeiten enthalten und werden nicht erneut addiert. Null Gesamtdifferenz ergibt `no-ticks`. Fällt ein Zähler zurück, meldet die Auswertung `reset`. Bei Netzwerkgeräten unterscheidet der Bericht hinzugekommene und verschwundene Geräte. Liegt einer der beiden Messwerte nicht vor, bleibt die betroffene Metrik unbekannt.

Die CPU-Prozentzahl bezieht sich auf alle in der lokalen Sicht enthaltenen Kerne. Die Einheit für Raten ist Byte pro Sekunde. Nach außen übertragene Nutzdaten lassen sich daraus nicht ableiten.
