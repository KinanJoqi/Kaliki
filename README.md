# Kaliki · Linux-Assistent

Kaliki beantwortet kurze Befehle im Terminal. Der Befehl `status` zeigt den freien Platz auf dem Dateisystem des Arbeitsverzeichnisses und den verfügbaren Arbeitsspeicher. Ein JSON-Modus liefert dieselben Messwerte in Bytes für eigene Skripte.

## Einstieg

Python 3.10+ genügt.

```bash
git clone https://github.com/KinanJoqi/Kaliki.git
cd Kaliki
python3 jarvis.py
```

| Befehl | Ergebnis |
| --- | --- |
| `help` | verfügbare Befehle |
| `date` | lokale Uhrzeit mit Zeitzone |
| `system` | Plattform und Kernel |
| `status` | Architektur, Speicherplatz und RAM |
| `exit` | interaktive Sitzung beenden |

## In Skripten verwenden

```bash
python3 jarvis.py status --json
python3 jarvis.py date
python3 -m unittest discover -s tests
```

Das JSON-Schema in Version 1 liefert `recorded_at` in UTC, `system`, `architecture`, `disk` und `memory`. Unter Linux stammen die RAM-Werte aus `MemTotal` und `MemAvailable` in `/proc/meminfo`. Fehlen diese Angaben, enthält `memory` den Wert `null`. Der Speicherplatz bleibt auswertbar. Der Assistent verwendet eine feste Befehlstabelle.

## Ursprünglicher Sprachassistent

Der interaktive Python-Starter und der frühere Sprachassistent sind zwei Entwicklungsstände. Zur Version V.1.0.0 gibt es eine [Installationsanleitung](docs/legacy.md) und den [ursprünglichen Release](https://github.com/KinanJoqi/Kaliki/releases/tag/V.1.0.0).
