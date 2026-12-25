"""Lessons l1106 and l1107. Choose a scheduler for the workload."""
import asyncio
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import multiprocessing

from batch import DATA, summarize


def read_summary(file_name):
    return summarize(DATA / file_name)


def threaded(files):
    # File reads spend time waiting on I/O. map yields results in input order.
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(read_summary, files))


def compute_partition(start_stop):
    # Top-level functions and simple tuples are serializable for spawn workers.
    start, stop = start_stop
    return sum((index % 100) ** 2 for index in range(start, stop))


def processed(n, width=25_000):
    if n < 0 or width <= 0:
        raise ValueError("invalid partition bounds")
    bounds = [(i, min(n, i + width)) for i in range(0, n, width)]
    # Explicit spawn gives consistent import behavior on Windows and Linux.
    with ProcessPoolExecutor(max_workers=2,
                             mp_context=multiprocessing.get_context("spawn")) as pool:
        return sum(pool.map(compute_partition, bounds))


async def get_page(page, limit):
    # This delayed fixture models an asynchronous wait with no network activity.
    async with limit:
        await asyncio.sleep(0.01)
        return [2 * page, 2 * page + 1]


async def fetch_ids(count):
    limit = asyncio.Semaphore(2)
    pages = await asyncio.gather(*(get_page(i, limit) for i in range(count)))
    return [key for page in pages for key in page]


def main():
    reports = threaded(["january.csv", "february.csv"])
    print("threaded units", [report["units"] for report in reports])
    result = processed(100_003)
    if result != compute_partition((0, 100_003)):
        raise RuntimeError("partition gap or overlap")
    print("process total", result)
    print("async ids", asyncio.run(fetch_ids(3)))


# Spawn imports this module in a child. Avoid recursively spawning from imports.
if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
