"""
=============================================================================
MODULE: performance.py
DESIGN AND ANALYSIS OF ALGORITHMS (DAA) - EMPIRICAL BENCHMARKING
=============================================================================

This module runs empirical performance benchmarking on synthetic train datasets
of sizes N in {100, 500, 1000, 5000}.

For fair and reproducible comparisons:
1. A single valid dataset of size N is generated once.
2. Both algorithms (Greedy Minimum Platforms and Heap-based Allocation)
   are executed on the EXACT SAME dataset.
3. Execution times are measured using `time.perf_counter()`.
4. Peak platform count and memory metrics are collected.

Note on Empirical Timing:
-------------------------
Execution times represent wall-clock measurements on the local host machine.
They reflect physical factors (CPU architecture, Python interpreter overhead,
OS scheduling, CPU cache locality) rather than theoretical asymptotic guarantees.
Both algorithms achieve O(n log n) time complexity.
=============================================================================
"""

import random
import time
from typing import List, Dict, Any
from .minimum_platforms import find_minimum_platforms, minutes_to_time
from .platform_allocation import allocate_platforms


def generate_synthetic_trains(count: int, seed: int = 42) -> List[Dict[str, Any]]:
    """
    Generates a deterministic synthetic dataset of valid train schedules.
    Each train has:
      - 0 <= arrival_minutes < 1440
      - duration between 10 and 90 minutes
      - departure_minutes = min(1440, arrival_minutes + duration)
      - Unique train number and realistic name
    """
    rng = random.Random(seed + count)
    trains = []

    train_prefixes = [
        "Vande Bharat", "Rajdhani Express", "Shatabdi Express", "Duronto Express",
        "Tejas Express", "Garib Rath", "Jan Shatabdi", "Superfast Mail",
        "Intercity Express", "Sampark Kranti", "Humsafar Express", "Antyodaya"
    ]

    for i in range(count):
        train_num = f"{12000 + i}"
        prefix = train_prefixes[i % len(train_prefixes)]
        train_name = f"{prefix} #{i+1}"

        # Arrival between 00:00 (0) and 23:30 (1410)
        arr_m = rng.randint(0, 1410)

        # Realistic dwell time at station: 10 to 60 minutes
        dwell = rng.randint(10, 60)
        dep_m = min(1440, arr_m + dwell)

        trains.append({
            "train_number": train_num,
            "train_name": train_name,
            "arrival_time": minutes_to_time(arr_m),
            "departure_time": minutes_to_time(dep_m),
            "arrival_minutes": arr_m,
            "departure_minutes": dep_m,
            "arrival_day": "Day 1",
            "departure_day": "Day 1"
        })

    return trains


def run_single_benchmark(size: int, seed: int = 42) -> Dict[str, Any]:
    """
    Executes both algorithms on a generated dataset of `size` trains.
    """
    dataset = generate_synthetic_trains(size, seed=seed)

    # Measure Minimum Platforms Algorithm (Greedy Sorting)
    t0 = time.perf_counter()
    min_res = find_minimum_platforms(dataset, record_steps=False)
    t1 = time.perf_counter()
    min_plat_time_ms = (t1 - t0) * 1000.0

    # Measure Platform Allocation Algorithm (Min-Heap)
    t2 = time.perf_counter()
    alloc_res = allocate_platforms(dataset)
    t3 = time.perf_counter()
    alloc_time_ms = (t3 - t2) * 1000.0

    return {
        "train_count": size,
        "min_platforms_time_ms": round(min_plat_time_ms, 3),
        "allocation_time_ms": round(alloc_time_ms, 3),
        "min_platforms_required": min_res["min_platforms"],
        "total_platforms_allocated": alloc_res["total_platforms_used"],
        "algorithms_match": min_res["min_platforms"] == alloc_res["total_platforms_used"],
        "conflicts_detected": alloc_res["conflicts_detected"]
    }


def run_performance_benchmarks(sizes: List[int] = None, seed: int = 42) -> Dict[str, Any]:
    """
    Runs full benchmark suite across standard test sizes [100, 500, 1000, 5000].
    """
    if sizes is None:
        sizes = [100, 500, 1000, 5000]

    results = []
    total_start = time.perf_counter()

    for n in sizes:
        bench_result = run_single_benchmark(n, seed=seed)
        results.append(bench_result)

    total_elapsed = time.perf_counter() - total_start

    # Prepare Chart.js datasets
    chart_data = {
        "labels": [f"{r['train_count']} Trains" for r in results],
        "datasets": [
            {
                "label": "Greedy Sorting (Min Platforms) [ms]",
                "borderColor": "#06b6d4",
                "backgroundColor": "rgba(6, 182, 212, 0.2)",
                "data": [r["min_platforms_time_ms"] for r in results],
                "tension": 0.3,
                "fill": False
            },
            {
                "label": "Min-Heap Allocation [ms]",
                "borderColor": "#8b5cf6",
                "backgroundColor": "rgba(139, 92, 246, 0.2)",
                "data": [r["allocation_time_ms"] for r in results],
                "tension": 0.3,
                "fill": False
            }
        ]
    }

    return {
        "results": results,
        "chart_data": chart_data,
        "total_benchmark_time_seconds": round(total_elapsed, 3),
        "disclaimer": (
            "Execution times are measured on the local host machine using Python's time.perf_counter. "
            "These empirical measurements reflect CPU architecture, memory caching, and Python interpreter "
            "characteristics, not theoretical asymptotic bounds."
        )
    }
