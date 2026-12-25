"""Lesson l1104. Compare memory and runtime for equivalent transformations."""
import argparse
import cProfile
import pstats
import timeit
import tracemalloc


def generated(n):
    for index in range(n):
        yield str(index % 100)


def retained(n):
    values = [int(text) for text in generated(n)]
    return sum(values)


def streaming(n):
    return sum(int(text) for text in generated(n))


def expected(n):
    # One complete 0..99 cycle sums to 4950. The tail starts again at zero.
    loops, tail = divmod(n, 100)
    return loops * 4950 + tail * (tail - 1) // 2


def measure(transform, n):
    # Timing and allocation tracing are separate to limit measurement overhead.
    samples = timeit.repeat(lambda: transform(n), repeat=3, number=1)
    tracemalloc.start()
    try:
        result = transform(n)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    if result != expected(n):
        raise ValueError("sum failed independent arithmetic check")
    print(f"{transform.__name__} sum={result} best_s={min(samples):.6f} peak_bytes={peak}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=100_000)
    args = parser.parse_args()
    if not 0 <= args.rows <= 5_000_000:
        parser.error("choose 0 to 5000000 rows")
    for transform in (retained, streaming):
        measure(transform, args.rows)
    profile = cProfile.Profile()
    profile.runcall(streaming, args.rows)
    pstats.Stats(profile).strip_dirs().sort_stats("cumulative").print_stats(8)


if __name__ == "__main__":
    main()
