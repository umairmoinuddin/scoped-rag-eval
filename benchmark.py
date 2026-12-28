"""Alternate uncached and revision-keyed ranking on identical fixture questions."""

from ranking import rank, index
from retrieval import read
from time import perf_counter_ns
import json
import math


def compare():
    rows = read("knowledge")
    times = {"indexed": [], "uncached": []}
    index.cache_clear()
    for i, case in enumerate(read("cases") * 64):
        results = []
        for mode in list(times) if i % 2 else list(reversed(times)):
            start = perf_counter_ns()
            results.append(rank(rows, *case[:3], cached=mode == "indexed"))
            times[mode].append((perf_counter_ns() - start) / 1000)
        if results[0] != results[1]:
            raise ValueError("Cache changed ranking")
    return {
        mode: {
            f"p{p}_us": sorted(t)[math.ceil(len(t) * p / 100) - 1] for p in (50, 95, 99)
        }
        for mode, t in times.items()
    }


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
