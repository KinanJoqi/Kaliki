"""Read local metrics using Python and optional Linux procfs files."""
import platform
import shutil
from datetime import datetime, timezone
from pathlib import Path


def memory_info(proc):
    try:
        values = {}
        for line in (proc / "meminfo").read_text().splitlines():
            key, _, raw = line.partition(":")
            if key in {"MemTotal", "MemAvailable"}:
                number, unit = raw.split()
                if unit != "kB":
                    return None
                values[key] = int(number) * 1024
        total, available = values["MemTotal"], values["MemAvailable"]
        if not 0 <= available <= total or total == 0:
            return None
        return {"total_bytes": total, "available_bytes": available}
    except (OSError, KeyError, ValueError):
        return None


def snapshot(proc=Path("/proc"), disk=Path(".")):
    usage = shutil.disk_usage(disk)
    return {
        "schema": 1,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "system": platform.system(),
        "architecture": platform.machine(),
        "disk": {"total_bytes": usage.total, "used_bytes": usage.used, "free_bytes": usage.free},
        "memory": memory_info(proc),
    }


def render(report):
    gib = 1024 ** 3
    disk = report["disk"]
    lines = [f'{report["system"]} ({report["architecture"]})',
             f'Disk free: {disk["free_bytes"] / gib:.2f} / {disk["total_bytes"] / gib:.2f} GiB']
    mem = report["memory"]
    lines.append(f'Memory available: {mem["available_bytes"] / gib:.2f} / {mem["total_bytes"] / gib:.2f} GiB'
                 if mem else "Memory available: unavailable")
    return "\n".join(lines)
