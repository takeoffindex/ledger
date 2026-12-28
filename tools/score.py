#!/usr/bin/env python3
"""Print the Brier score of settled forecasts from forecasts.jsonl and resolutions.jsonl."""
import json


def read(path):
    try:
        return [json.loads(l) for l in open(path) if l.strip()]
    except FileNotFoundError:
        return []


def main():
    forecasts = {o["id"]: o for o in read("forecasts.jsonl") if o["type"] == "forecast"}
    resolutions = {}
    for o in read("resolutions.jsonl"):
        if o["type"] == "resolution":
            resolutions[o["id"]] = o
    settled = [(forecasts[i]["probability"], r["outcome"]) for i, r in resolutions.items() if i in forecasts]
    print("forecasts: %d, settled: %d" % (len(forecasts), len(settled)))
    if settled:
        brier = sum((p - o) ** 2 for p, o in settled) / len(settled)
        print("Brier: %.4f (baseline of always 0.50: 0.2500)" % brier)


if __name__ == "__main__":
    main()
