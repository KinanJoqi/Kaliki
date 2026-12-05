# Kaliki · Linux-Assistent

Kaliki beantwortet kurze Befehle im Terminal. Der Befehl `status` zeigt den freien Platz auf dem Dateisystem des Arbeitsverzeichnisses und den verfügbaren Arbeitsspeicher. Ein JSON-Modus liefert dieselben Messwerte in Bytes für eigene Skripte.

## Systemmonitor und Messarchiv

Kaliki kann eine Linux-Maschine live beobachten oder eine aufgezeichnete Messreihe untersuchen. CPU- und Netzwerkschnittstellenzähler liefern kurzfristige Raten. Das SQLite-Archiv zeichnet freien Speicherplatz und verfügbaren RAM über die Zeit auf. Die Auswertung trennt Erholung, fehlende Werte und Messlücken.

![Kaliki-Systembericht aus der Beispielmessreihe](docs/preview.png)

```bash
python3 -m monitor counters --interval 1
python3 -m monitor --db demo.sqlite --host laptop import examples/pressure.jsonl
python3 -m monitor --db demo.sqlite --host laptop report --format html > systembericht.html
```

| Arbeitsablauf | Einstieg |
| --- | --- |
| Gerätezustand als JSON erfassen | `python3 jarvis.py status --json` |
| Messungen importieren, zeitlich filtern und Engpassphasen untersuchen | [Messarchiv](docs/monitor.md) |
| CPU-Ticks und Bytezähler zwischen zwei Stichproben vergleichen | [Kurzzeitmessung](docs/zaehler.md) |

## Einstieg

Für die Terminalbefehle genügt Python 3.10+.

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
| `gui` | grafisches Fenster für Befehle und Gerätestatus öffnen |
| `exit` | interaktive Sitzung beenden |

## Grafisches Fenster auf dem Samsung oder einem anderen Android-Gerät

Das Fenster zeigt den Befehlsverlauf im Stil der früheren PC-Oberfläche. Tippe auf **Status**, **Datum** oder **System**. Eigene Befehle kannst du ins Eingabefeld schreiben und mit **Senden** abschicken. Die Spracheingabe gehört zur früheren PC-Version.

Wenn die Android-App **Termux:X11** bereits installiert ist, führe die folgenden Schritte in **Termux** aus. Siehst du noch `kaliki>`, gib zuerst `exit` ein, um zur Shell zurückzukehren.

```bash
pkg install x11-repo
pkg install python-tkinter termux-x11-nightly
```

Wechsle in deinen vorhandenen Kaliki-Projektordner und starte die aktuelle Version:

```bash
git pull --ff-only
python jarvis.py gui
```

Wechsle zur Android-App **Termux:X11**, um das Fenster zu sehen. Kaliki verwendet das gesetzte `DISPLAY`. Ohne diese Variable sucht es unter Termux nach einer Sitzung auf `:1` oder `:0` und startet bei Bedarf eine auf `:1`. Wenn deine Sitzung auf einem anderen Display läuft, gib es explizit an, zum Beispiel mit `DISPLAY=:2 python jarvis.py gui`. Ein Fenstermanager ist optional.

Nach dem Update kannst du das Fenster auch direkt mit `gui` bei `kaliki>` öffnen. Unter Linux mit grafischer Sitzung und installiertem Tk funktioniert `python3 jarvis.py gui` ebenfalls.

## In Skripten verwenden

```bash
python3 jarvis.py status --json
python3 jarvis.py date
python3 -m unittest discover -s tests
```

Das JSON-Schema in Version 1 liefert `recorded_at` in UTC, `system`, `architecture`, `disk` und `memory`. Unter Linux stammen die RAM-Werte aus `MemTotal` und `MemAvailable` in `/proc/meminfo`. Fehlen diese Angaben, enthält `memory` den Wert `null`. Der Speicherplatz bleibt auswertbar. Der Assistent verwendet eine feste Befehlstabelle.

## Ursprünglicher Sprachassistent

Der interaktive Python-Starter und der frühere Sprachassistent sind zwei Entwicklungsstände. Zur Version V.1.0.0 gibt es eine [Installationsanleitung](docs/legacy.md) und den [ursprünglichen Release](https://github.com/KinanJoqi/Kaliki/releases/tag/V.1.0.0).
