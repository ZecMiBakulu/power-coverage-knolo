"""Exact-arithmetic reference implementation of a deliberately conservative synthetic policy."""
import csv, json, re, sys
from fractions import Fraction
from pathlib import Path

UNITS = {"W": 1, "kW": 1000, "mW": Fraction(1,1000)}
def power_w(value, unit):
    if unit not in UNITS or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", value):
        raise ValueError("invalid decimal value or power unit")
    return Fraction(value) * UNITS[unit]

def estimate(rows, max_gap_s):
    if type(max_gap_s) is not int or max_gap_s <= 0:
        raise ValueError("max_gap_s must be a positive integer")
    readings = []
    for row in rows:
        t = row["elapsed_s"]
        if not re.fullmatch(r"[0-9]+", t):
            raise ValueError("elapsed_s must be an unsigned integer")
        t = int(t)
        if readings and t <= readings[-1][0]:
            raise ValueError("duplicate or unordered timestamp")
        readings.append((t, power_w(row["power"], row["unit"])))
    span = readings[-1][0] - readings[0][0] if readings else 0
    seconds, imp, exp, gaps = 0, Fraction(0), Fraction(0), []
    for (a, watts), (b, _) in zip(readings, readings[1:]):
        dt = b-a
        if dt > max_gap_s:
            gaps.append({"start_s": a, "end_s": b, "duration_s":dt})
            continue
        seconds += dt
        if watts > 0:
            imp += watts*dt/3600
        else:
            exp -= watts*dt/3600
    def exact(x):
        return str(x)
    return {
        "assumption": "forward-held samples, positive import, negative export; no endpoint extrapolation",
        "max_gap_s": max_gap_s, "span_s":span, "covered_s":seconds,
        "uncovered_s":span-seconds, "coverage_fraction": exact(Fraction(seconds, span)) if span else None,
        "import_Wh":exact(imp), "export_Wh":exact(exp),
        "net_Wh":exact(imp-exp), "throughput_Wh":exact(imp+exp),
        "full_window_net_Wh":exact(imp-exp) if span and seconds == span else None,
        "excluded_intervals":gaps,
        "status":"NO_INTERVAL" if not span else "PARTIAL" if gaps else "COMPLETE_MODEL_ESTIMATE"
    }

def main():
    if len(sys.argv)!=3:
        raise SystemExit("usage: python energy.py file.csv max_gap_s")
    with Path(sys.argv[1]).open(newline="", encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames != ["elapsed_s","power","unit"]:
            raise ValueError("expected elapsed_s,power,unit")
        rows=list(reader)
        if any(set(row)!={"elapsed_s","power","unit"} or None in row.values() for row in rows):
            raise ValueError("invalid CSV row width")
    print(json.dumps(estimate(rows,int(sys.argv[2])),indent=2))
if __name__=="__main__":
    main()
