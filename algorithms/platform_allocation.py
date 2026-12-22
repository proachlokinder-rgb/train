"""
=============================================================================
MODULE: platform_allocation.py
DESIGN AND ANALYSIS OF ALGORITHMS (DAA) - HEAP-BASED PLATFORM ALLOCATION
=============================================================================

Problem Description:
--------------------
While the Minimum Platforms algorithm calculates the *cardinality* (minimum number)
of required platforms, the Railway Station Master must assign a *concrete platform number*
(Platform 1, Platform 2, Platform 3, ...) to each arriving train without causing any
operational conflicts.

Algorithmic Approach: Greedy Interval Coloring with Min-Heap
-----------------------------------------------------------
To minimize the maximum platform number used and achieve the optimal result:
1. Sort all trains by:
     (arrival_minutes, departure_minutes, train_number)
   Sorting ensures deterministic, chronological processing.

2. Data Structures:
     a) `occupied_heap`: A Min-Heap storing currently docked trains ordered by
        their departure time:
          (departure_minutes, platform_number, train_identifier)
        The root of this heap `occupied_heap[0]` always holds the train that will
        vacate its platform earliest.

     b) `free_platforms`: A Min-Heap storing platform numbers (e.g. [1, 2, 3])
        that have been vacated by departing trains and are ready for immediate reuse.
        Using a min-heap guarantees that we ALWAYS greedily assign the smallest
        available platform number.

     c) `next_new_platform`: A counter initialized to 1. If no previously used
        platform is free, a new platform (`next_new_platform`) is commissioned.

3. Process Train `T` with Arrival Time `arr` and Departure Time `dep`:
     Step 3.1: Release Platforms:
       While `occupied_heap` is not empty and `earliest_departure <= arr`:
         Pop (dep, platform_num, ...) from `occupied_heap`
         Push `platform_num` into `free_platforms` min-heap.
       (Note: If departure == arrival, the platform is freed before assignment,
        adhering to the station's instant-reuse convention).

     Step 3.2: Assign Platform:
       If `free_platforms` is not empty:
         platform_num = heappop(free_platforms)  # Greedily reuse smallest number
       Else:
         platform_num = next_new_platform
         next_new_platform += 1

     Step 3.3: Mark Occupied:
       heappush(occupied_heap, (dep, platform_num, train_identifier))
       Assign `platform_num` to train `T`.

Conflict-Free Guarantee:
------------------------
A platform is only placed into `free_platforms` when `departure_time <= arrival_time`.
Therefore, two trains whose intervals overlap in time CAN NEVER share the same platform number.

Complexity Analysis:
--------------------
- Time Complexity:
    Sorting trains: O(n log n)
    For each of the n trains:
      heappop / heappush on occupied_heap: O(log n)
      heappop / heappush on free_platforms: O(log n)
    Total Time Complexity: O(n log n)

- Space Complexity:
    occupied_heap: O(n)
    free_platforms: O(n)
    allocations output: O(n)
    Total Space Complexity: O(n)
=============================================================================
"""

import heapq
import time
from typing import List, Dict, Any, Tuple
from .minimum_platforms import time_to_minutes, minutes_to_time


def allocate_platforms(trains: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Assigns conflict-free platform numbers (1, 2, 3...) to each train.

    Parameters:
    -----------
    trains : List[Dict[str, Any]]
        List of train records containing:
          - 'train_number': str or int
          - 'train_name': str
          - 'arrival_time': "HH:MM"
          - 'departure_time': "HH:MM"
          - 'arrival_day': str (optional, default 'Day 1')
          - 'departure_day': str (optional, default 'Day 1')

    Returns:
    --------
    Dict[str, Any] containing:
      - 'allocations': List of assigned train records sorted by arrival
      - 'total_platforms_used': int (highest platform number assigned)
      - 'platform_schedules': Dict[int, List[Dict]] (trains per platform)
      - 'conflicts_detected': bool (always False when correct)
      - 'execution_time_seconds': float
      - 'execution_time_ms': float
      - 'total_trains': int
    """
    start_time = time.perf_counter()

    if not trains:
        elapsed = time.perf_counter() - start_time
        return {
            "allocations": [],
            "total_platforms_used": 0,
            "platform_schedules": {},
            "conflicts_detected": False,
            "execution_time_seconds": elapsed,
            "execution_time_ms": elapsed * 1000.0,
            "total_trains": 0
        }

    # Step 1: Pre-process trains and convert times to minutes
    processed_trains = []
    for idx, t in enumerate(trains):
        arr_m = t.get("arrival_minutes")
        if arr_m is None:
            arr_m = time_to_minutes(t["arrival_time"])
        
        dep_m = t.get("departure_minutes")
        if dep_m is None:
            dep_m = time_to_minutes(t["departure_time"])

        train_copy = dict(t)
        train_copy["arrival_minutes"] = arr_m
        train_copy["departure_minutes"] = dep_m
        train_copy["arrival_time"] = t.get("arrival_time") or minutes_to_time(arr_m)
        train_copy["departure_time"] = t.get("departure_time") or minutes_to_time(dep_m)
        train_copy["train_number"] = str(t.get("train_number", f"T{idx+1}"))
        train_copy["train_name"] = str(t.get("train_name", "Express"))
        train_copy["arrival_day"] = str(t.get("arrival_day", "Day 1"))
        train_copy["departure_day"] = str(t.get("departure_day", "Day 1"))
        processed_trains.append(train_copy)

    # Step 2: Deterministic sorting: by arrival_minutes, then departure_minutes, then train_number
    processed_trains.sort(key=lambda item: (item["arrival_minutes"], item["departure_minutes"], item["train_number"]))

    # Step 3: Min-heap data structures
    # occupied_heap elements: (departure_minutes, platform_number, train_number)
    occupied_heap: List[Tuple[int, int, str]] = []

    # free_platforms elements: integers [1, 2, 3...]
    free_platforms: List[int] = []

    next_new_platform = 1
    allocations = []
    platform_schedules: Dict[int, List[Dict[str, Any]]] = {}

    for train in processed_trains:
        arr = train["arrival_minutes"]
        dep = train["departure_minutes"]

        # Step 3.1: Release platforms where departure <= current arrival
        # Departing train vacates platform just in time for arriving train
        while occupied_heap and occupied_heap[0][0] <= arr:
            vacated_dep, vacated_plat, _ = heapq.heappop(occupied_heap)
            heapq.heappush(free_platforms, vacated_plat)

        # Step 3.2: Assign platform number greedily
        if free_platforms:
            # Greedily reuse the smallest free platform number
            assigned_platform = heapq.heappop(free_platforms)
        else:
            # Commission a new platform
            assigned_platform = next_new_platform
            next_new_platform += 1

        # Step 3.3: Push to occupied heap
        heapq.heappush(occupied_heap, (dep, assigned_platform, train["train_number"]))

        # Build allocation record
        record = {
            "train_number": train["train_number"],
            "train_name": train["train_name"],
            "arrival_time": train["arrival_time"],
            "departure_time": train["departure_time"],
            "arrival_minutes": arr,
            "departure_minutes": dep,
            "arrival_day": train["arrival_day"],
            "departure_day": train["departure_day"],
            "duration_minutes": dep - arr,
            "allocated_platform": assigned_platform,
            "allocation_status": "Allocated"
        }
        allocations.append(record)

        if assigned_platform not in platform_schedules:
            platform_schedules[assigned_platform] = []
        platform_schedules[assigned_platform].append(record)

    total_platforms_used = next_new_platform - 1

    # Step 4: Verify no overlapping conflicts exist on any assigned platform
    conflicts_detected, conflict_details = verify_no_platform_conflicts(platform_schedules)

    elapsed = time.perf_counter() - start_time

    return {
        "allocations": allocations,
        "total_platforms_used": total_platforms_used,
        "platform_schedules": platform_schedules,
        "conflicts_detected": conflicts_detected,
        "conflict_details": conflict_details,
        "execution_time_seconds": elapsed,
        "execution_time_ms": elapsed * 1000.0,
        "total_trains": len(allocations)
    }


def verify_no_platform_conflicts(platform_schedules: Dict[int, List[Dict[str, Any]]]) -> Tuple[bool, List[str]]:
    """
    Exhaustively verifies that no two trains assigned to the same platform
    have overlapping occupancy intervals.

    Returns:
    --------
    (has_conflicts: bool, conflict_details: List[str])
    """
    conflicts = []

    for platform_num, trains_on_platform in platform_schedules.items():
        # Sort by arrival time on this platform
        sorted_on_plat = sorted(trains_on_platform, key=lambda t: t["arrival_minutes"])

        for i in range(len(sorted_on_plat) - 1):
            t1 = sorted_on_plat[i]
            t2 = sorted_on_plat[i + 1]

            # Overlap condition:
            # If t1 departs AFTER t2 arrives, there is an illegal collision!
            # If t1 departs AT t2 arrival (t1['departure_minutes'] <= t2['arrival_minutes']),
            # it is valid under station turnaround conventions.
            if t1["departure_minutes"] > t2["arrival_minutes"]:
                conflicts.append(
                    f"Platform {platform_num} Collision: Train {t1['train_number']} ({t1['train_name']}) "
                    f"departs at {t1['departure_time']} but Train {t2['train_number']} ({t2['train_name']}) "
                    f"arrives earlier at {t2['arrival_time']}!"
                )

    return (len(conflicts) > 0, conflicts)
