"""Offline reference detector for timestamped ankle coordinates (pixels)."""
from dataclasses import dataclass
import argparse
import csv
import math


@dataclass(frozen=True)
class Sample:
    t: float
    x: float
    y: float
    confidence: float = 1.0


@dataclass(frozen=True)
class Event:
    t: float
    speed_px_s: float


def detect(samples, *, high=1000.0, low=400.0, min_confidence=0.5, max_gap=0.2):
    """Emit one event for each excursion above high, rearming below low.

    Reject low-confidence observations and reset velocity across tracking
    gaps. Timestamps must be strictly increasing, including rejected samples.
    Event timing is the endpoint of the interval that crossed the threshold.
    """
    if (not all(math.isfinite(v) for v in (high, low, min_confidence, max_gap))
            or not 0 <= low < high or not 0 <= min_confidence <= 1
            or max_gap <= 0):
        raise ValueError("Invalid detector configuration")
    events = []
    prev = None
    last_t = None
    armed = True
    for sample in samples:
        if (not all(math.isfinite(v) for v in
                    (sample.t, sample.x, sample.y, sample.confidence))
                or not 0 <= sample.confidence <= 1
                or (last_t is not None and sample.t <= last_t)):
            raise ValueError("Samples must be finite and timestamps strictly increasing")
        last_t = sample.t
        if sample.confidence < min_confidence:
            prev = None
            armed = True
            continue
        if prev is not None and sample.t - prev.t <= max_gap:
            speed = math.hypot(sample.x - prev.x, sample.y - prev.y) / (sample.t - prev.t)
            if armed and speed >= high:
                events.append(Event(sample.t, speed))
                armed = False
            elif speed <= low:
                armed = True
        else:
            armed = True
        prev = sample
    return events


def synthetic_samples():
    """Two known fast excursions separated by slow motion."""
    positions = [0, 5, 65, 125, 130, 135, 195, 200]
    return [Sample(i / 20, x, 0) for i, x in enumerate(positions)]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [Sample(float(row["t"]), float(row["x"]), float(row["y"]),
                       float(row.get("confidence") or 1.0)) for row in csv.DictReader(f)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", help="CSV with t (seconds), x, y (pixels), optional confidence")
    parser.add_argument("--high", type=float, default=1000)
    parser.add_argument("--low", type=float, default=400)
    args = parser.parse_args()
    data = read_csv(args.csv) if args.csv else synthetic_samples()
    events = detect(data, high=args.high, low=args.low)
    print("t_seconds,speed_px_s")
    for event in events:
        print(f"{event.t:.6f},{event.speed_px_s:.3f}")


if __name__ == "__main__":
    main()
