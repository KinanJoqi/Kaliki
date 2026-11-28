# Kaliki — Linux Assistant

A customizable helper for Kali Linux and other Linux distributions.

## Status
The [original V.1.0.0 release](https://github.com/KinanJoqi/Kaliki/releases/tag/V.1.0.0) remains available. The source-based CLI below is a new, lightweight starter implementation, not a reconstruction of the original voice assistant.

## Quick start
Requires Python 3.10+.

```bash
git clone https://github.com/KinanJoqi/Kaliki.git
cd Kaliki
python3 jarvis.py
python3 -m unittest discover -s tests
```

Type help, date, system or exit. Commands are explicitly registered in the source; arbitrary shell commands are not executed.

## Roadmap
- [x] Lightweight CLI starter
- [ ] Recover and review original release source
- [ ] Optional voice input with explicit confirmation for sensitive actions
- [ ] Package and publish a tested release

See [original release instructions](docs/legacy.md).
