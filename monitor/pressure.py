"""Describe observed pressure episodes using separate entry and recovery thresholds."""
from datetime import datetime


def readings(snapshot):
    disk, memory = snapshot["disk"], snapshot["memory"]
    return {"disk": 100 * disk["free_bytes"] / disk["total_bytes"],
            "memory": None if memory is None else 100 * memory["available_bytes"] / memory["total_bytes"]}


class Series:
    def __init__(self, enter, recover):
        self.enter, self.recover = enter, recover
        self.current = None
        self.episodes = []
        self.samples = 0
        self.minimum = self.maximum = None
        self.missing = 0

    def close(self, reason):
        if self.current is not None:
            self.episodes.append({**self.current, "ended_by": reason})
            self.current = None

    def observe(self, at, value):
        if value is None:
            self.missing += 1
            self.close("missing")
            return
        self.samples += 1
        self.minimum = value if self.minimum is None else min(self.minimum, value)
        self.maximum = value if self.maximum is None else max(self.maximum, value)
        if value >= self.recover:
            self.close("recovered")
        elif self.current is None and value <= self.enter:
            self.current = {"first": at, "last": at, "minimum_pct": round(value, 3), "samples": 1}
        elif self.current is not None:
            self.current["last"] = at
            self.current["minimum_pct"] = min(self.current["minimum_pct"], round(value, 3))
            self.current["samples"] += 1

    def result(self):
        episodes = list(self.episodes)
        if self.current is not None:
            episodes.append({**self.current, "ended_by": "end-of-series"})
        return {"available_samples": self.samples, "missing_samples": self.missing,
                "minimum_pct": self.minimum, "maximum_pct": self.maximum, "episodes": episodes}


def analyze(records, enter=15, recover=22, max_gap=900):
    if not 0 <= enter < recover <= 100 or max_gap <= 0:
        raise ValueError("need 0 <= enter < recover <= 100 and positive max-gap")
    series = {key: Series(enter, recover) for key in ("disk", "memory")}
    previous = None
    samples = gaps = 0
    for snapshot in records:
        at = snapshot["recorded_at"]
        stamp = datetime.fromisoformat(at)
        if previous is not None:
            interval = (stamp - previous).total_seconds()
            if interval <= 0:
                raise ValueError("samples must increase strictly in time")
            if interval > max_gap:
                gaps += 1
                for item in series.values():
                    item.close("time-gap")
        for key, value in readings(snapshot).items():
            series[key].observe(at, value)
        previous = stamp
        samples += 1
    return {"samples": samples, "gaps": gaps, "units": "percent available",
            "thresholds": {"enter": enter, "recover": recover, "max_gap_seconds": max_gap},
            "metrics": {key: item.result() for key, item in series.items()}}
