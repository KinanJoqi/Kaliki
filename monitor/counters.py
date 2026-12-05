"""Read aggregate CPU and network-interface counters from local procfs text."""
import time
from pathlib import Path


def natural(raw):
    value = int(raw)
    if value < 0:
        raise ValueError("counter cannot be negative")
    return value


def cpu_times(text):
    for line in text.splitlines():
        fields = line.split()
        if fields[:1] == ["cpu"]:
            if len(fields) < 5:
                raise ValueError("aggregate CPU row is truncated")
            # guest and guest_nice are already contained in user and nice.
            values = [natural(v) for v in fields[1:9]]
            idle = values[3] + (values[4] if len(values) > 4 else 0)
            return {"total": sum(values), "idle": idle, "ticks": values}
    raise ValueError("aggregate CPU row missing")


def interfaces(text):
    devices = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        name, raw = line.rsplit(":", 1)
        fields = raw.split()
        if len(fields) != 16 or not name.strip():
            raise ValueError("invalid interface counter row")
        name = name.strip()
        if name in devices:
            raise ValueError(f"duplicate interface {name}")
        values = list(map(natural, fields))
        devices[name] = {"rx_bytes": values[0], "tx_bytes": values[8],
                         "rx_errors": values[2], "tx_errors": values[10]}
    return devices


def collect(proc=Path("/proc")):
    def optional(path, parser):
        try:
            return parser(path.read_text(encoding="ascii"))
        except (FileNotFoundError, PermissionError):
            return None
    return {"monotonic_ns": time.monotonic_ns(),
            "cpu": optional(proc / "stat", cpu_times),
            "interfaces": optional(proc / "net/dev", interfaces)}


def interval(before, after):
    elapsed_ns = after["monotonic_ns"] - before["monotonic_ns"]
    if elapsed_ns <= 0:
        raise ValueError("measurement interval must increase")
    seconds = elapsed_ns / 1e9
    first, second = before["cpu"], after["cpu"]
    cpu = {"status": "unavailable", "busy_pct": None}
    if first is not None and second is not None:
        ticks = second["total"] - first["total"]
        idle = second["idle"] - first["idle"]
        if (len(first["ticks"]) != len(second["ticks"])
                or any(z < a for a, z in zip(first["ticks"], second["ticks"])) or not 0 <= idle <= ticks):
            cpu["status"] = "reset"
        elif not ticks:
            cpu["status"] = "no-ticks"
        else:
            cpu = {"status": "ok", "busy_pct": round(100 * (ticks - idle) / ticks, 3)}
    a, b = before["interfaces"], after["interfaces"]
    rows = []
    if a is not None and b is not None:
        for name in sorted(a.keys() | b.keys()):
            if name not in a:
                rows.append(dict(name=name, status="appeared"))
            elif name not in b:
                rows.append(dict(name=name, status="disappeared"))
            else:
                changes = {k: b[name][k] - v for k, v in a[name].items()}
                if min(changes.values()) < 0:
                    rows.append(dict(name=name, status="reset"))
                else:
                    rows.append(dict(name=name, status="ok", rx_bytes_per_s=changes["rx_bytes"] / seconds,
                                     tx_bytes_per_s=changes["tx_bytes"] / seconds,
                                     rx_errors=changes["rx_errors"], tx_errors=changes["tx_errors"]))
    return {"elapsed_seconds": seconds, "cpu": cpu, "network_available": a is not None and b is not None,
            "interfaces": rows}
