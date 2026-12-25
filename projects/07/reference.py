"""Two bounded-memory implementations with the same reporting contract."""
import argparse
from collections import Counter
from itertools import islice
from time import perf_counter
import tracemalloc
from support import INPUT, OUTPUT, ROOT, read_rows, write_rows


def chunks(stream, size):
    iterator = iter(stream)
    while batch := list(islice(iterator, size)):
        yield batch


def aggregate(rows):
    counts, totals = Counter(), Counter()
    for r in rows:
        region = r["region"]
        counts[region] += 1
        totals[region] += int(r["units"])
    return counts, totals


def chunked(rows, size):
    counts, totals = Counter(), Counter()
    for batch in chunks(rows, size):
        local_counts, local_totals = aggregate(batch)
        counts.update(local_counts)
        totals.update(local_totals)
    return counts, totals


def profile(method, source, size):
    tracemalloc.start()
    start = perf_counter()
    try:
        rows = read_rows("usage.csv", source)
        result = aggregate(rows) if method == "stream" else chunked(rows, size)
        _, peak = tracemalloc.get_traced_memory()
        print(f"{method}: {perf_counter()-start:.3f}s, Python peak {peak/1024:.1f} KiB")
        return result
    finally:
        tracemalloc.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stress", action="store_true")
    parser.add_argument("--chunk", type=int, default=1000)
    opts = parser.parse_args()
    if opts.chunk <= 0:
        parser.error("Chunk size must be positive")
    source = ROOT / "stress" if opts.stress else INPUT
    first = profile("stream", source, opts.chunk)
    second = profile("chunked", source, opts.chunk)
    if first != second:
        raise RuntimeError("Implementations disagree")
    counts, totals = first
    summary = ([r, counts[r], totals[r]] for r in sorted(counts))
    write_rows("usage_totals.csv", ["region", "events", "units"], summary,
               source if opts.stress else OUTPUT)


if __name__ == "__main__":
    main()
