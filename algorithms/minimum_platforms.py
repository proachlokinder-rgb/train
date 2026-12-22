"""
=============================================================================
MODULE: minimum_platforms.py
DESIGN AND ANALYSIS OF ALGORITHMS (DAA) - GREEDY ALGORITHM
=============================================================================

Problem Description:
--------------------
Given the arrival and departure schedules of all trains that reach a railway station,
the objective is to find the minimum number of platforms required at the station
so that no train has to wait for a platform.

Algorithmic Paradigm: Greedy Approach
-------------------------------------
Instead of tracking which specific train uses which platform, we view the problem
as finding the peak number of overlapping intervals across the timeline.
By treating arrival and departure as discrete point events:
  - An Arrival event increases the demand for platforms by +1.
  - A Departure event releases an occupied platform (-1).

Sorting & Two-Pointer Approach:
-------------------------------
1. Extract arrival times and departure times of all trains.
2. Sort both arrays in ascending order:
     arrivals.sort()
     departures.sort()
3. Maintain two pointers:
     - `i` pointing to the current arrival
     - `j` pointing to the earliest departure
4. Compare arrivals[i] with departures[j]:
     - Timing convention rule:
       If a train departs at the exact time another train arrives (departures[j] <= arrivals[i]),
       the platform is released first. Thus departures take precedence over arrivals
       on equality:
         current_platforms -= 1
         j += 1
     - Otherwise, a new train has arrived before the earliest departure:
         current_platforms += 1
         max_platforms = max(max_platforms, current_platforms)
         i += 1
5. Repeat until all trains have arrived (i reaches n). Remaining departures only
   decrement the platform count, so they cannot increase max_platforms.

Complexity Analysis:
--------------------
- Time Complexity:
    Extracting arrays: O(n)
    Sorting arrival times: O(n log n)
    Sorting departure times: O(n log n)
    Two-pointer traversal: O(n)
    Total Time Complexity: O(n log n)

- Space Complexity:
    Arrivals array: O(n)
    Departures array: O(n)
    Total Auxiliary Space: O(n)
=============================================================================
"""

import time
from typing import List, Dict, Any, Tuple


def time_to_minutes(time_str: str) -> int:
    """
    Converts a 24-hour time string "HH:MM" into total minutes from 00:00.
    Example:
      "09:30" -> 9 * 60 + 30 = 570
      "00:05" -> 0 * 60 + 5  = 5
    """
    if not isinstance(time_str, str):
        raise ValueError(f"Invalid time format: expected string, got {type(time_str).__name__}")
    
    parts = time_str.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time format '{time_str}'. Expected 'HH:MM'.")
    
    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        raise ValueError(f"Invalid numeric values in time string '{time_str}'.")
    
    if not (0 <= hours <= 23):
        raise ValueError(f"Hours must be between 00 and 23. Got {hours:02d}.")
    if not (0 <= minutes <= 59):
        raise ValueError(f"Minutes must be between 00 and 59. Got {minutes:02d}.")
        
    return hours * 60 + minutes


def minutes_to_time(minutes: int) -> str:
    """
    Converts total minutes from 00:00 into a 24-hour formatted string "HH:MM".
    Example:
      570 -> "09:30"
      0   -> "00:00"
    """
    if not (0 <= minutes <= 1440):
        minutes = minutes % 1440
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def find_minimum_platforms(trains: List[Dict[str, Any]], record_steps: bool = False) -> Dict[str, Any]:
    """
    Computes the minimum number of platforms required using the Greedy Sorting algorithm.

    Parameters:
    -----------
    trains : List[Dict[str, Any]]
        List of train objects. Each must contain:
          - 'arrival_time': "HH:MM" or 'arrival_minutes': int
          - 'departure_time': "HH:MM" or 'departure_minutes': int
          - 'train_number': str or int (optional, for labeling)
          - 'train_name': str (optional, for labeling)
    record_steps : bool
        If True, returns a step-by-step trace of pointer movements and decisions.
        (Helpful for algorithm visualization and classroom explanations;
         disabled during high-volume benchmarks for performance).

    Returns:
    --------
    Dict[str, Any] containing:
      - 'min_platforms': int
      - 'max_simultaneous_occupancy': int
      - 'trains_processed': int
      - 'execution_time_seconds': float
      - 'execution_time_ms': float
      - 'step_log': List[Dict] (if record_steps=True)
      - 'events': List[Dict] (chronological events)
    """
    start_time = time.perf_counter()

    n = len(trains)

    # Base Case: No trains at station
    if n == 0:
        elapsed = time.perf_counter() - start_time
        return {
            "min_platforms": 0,
            "max_simultaneous_occupancy": 0,
            "trains_processed": 0,
            "execution_time_seconds": elapsed,
            "execution_time_ms": elapsed * 1000.0,
            "step_log": [],
            "events": []
        }

    # Step 1: Parse arrival and departure minutes
    parsed_arrivals = []
    parsed_departures = []

    for t in trains:
        arr_m = t.get("arrival_minutes")
        if arr_m is None:
            arr_m = time_to_minutes(t["arrival_time"])
        
        dep_m = t.get("departure_minutes")
        if dep_m is None:
            dep_m = time_to_minutes(t["departure_time"])
            
        parsed_arrivals.append(arr_m)
        parsed_departures.append(dep_m)

    # Step 2: Sort arrival and departure arrays independently
    # This takes O(n log n) time
    arrivals_sorted = sorted(parsed_arrivals)
    departures_sorted = sorted(parsed_departures)

    # Step 3: Two-pointer Greedy traversal
    i = 0  # Pointer for arrivals
    j = 0  # Pointer for departures
    current_platforms = 0
    max_platforms = 0

    step_log = []
    events = []

    # Continue until all trains have arrived
    while i < n and j < n:
        arr_time = arrivals_sorted[i]
        dep_time = departures_sorted[j]

        # Timing convention:
        # If departure <= arrival, platform is freed BEFORE the new arrival takes it.
        # This allows immediate reuse of the same platform on equal timestamps.
        if dep_time <= arr_time:
            current_platforms -= 1
            action = "DEPARTURE"
            decision_msg = (
                f"Train departs at {minutes_to_time(dep_time)}. "
                f"Platform released. Current occupancy: {current_platforms}"
            )
            events.append({
                "time_minutes": dep_time,
                "time_str": minutes_to_time(dep_time),
                "type": "departure",
                "platforms_occupied": current_platforms
            })
            if record_steps:
                step_log.append({
                    "step": len(step_log) + 1,
                    "action": action,
                    "event_time": minutes_to_time(dep_time),
                    "arrival_ptr_i": i,
                    "departure_ptr_j": j,
                    "current_platforms": current_platforms,
                    "max_platforms": max_platforms,
                    "description": decision_msg
                })
            j += 1
        else:
            # Train arrives before earliest departure
            current_platforms += 1
            if current_platforms > max_platforms:
                max_platforms = current_platforms
            action = "ARRIVAL"
            decision_msg = (
                f"Train arrives at {minutes_to_time(arr_time)}. "
                f"Platform occupied. Current occupancy: {current_platforms}. Max needed: {max_platforms}"
            )
            events.append({
                "time_minutes": arr_time,
                "time_str": minutes_to_time(arr_time),
                "type": "arrival",
                "platforms_occupied": current_platforms
            })
            if record_steps:
                step_log.append({
                    "step": len(step_log) + 1,
                    "action": action,
                    "event_time": minutes_to_time(arr_time),
                    "arrival_ptr_i": i,
                    "departure_ptr_j": j,
                    "current_platforms": current_platforms,
                    "max_platforms": max_platforms,
                    "description": decision_msg
                })
            i += 1

    # Any remaining departures will only decrement current_platforms.
    # Record them if recording steps.
    while j < n:
        dep_time = departures_sorted[j]
        current_platforms -= 1
        events.append({
            "time_minutes": dep_time,
            "time_str": minutes_to_time(dep_time),
            "type": "departure",
            "platforms_occupied": current_platforms
        })
        if record_steps:
            step_log.append({
                "step": len(step_log) + 1,
                "action": "DEPARTURE",
                "event_time": minutes_to_time(dep_time),
                "arrival_ptr_i": i,
                "departure_ptr_j": j,
                "current_platforms": current_platforms,
                "max_platforms": max_platforms,
                "description": f"Remaining train departs at {minutes_to_time(dep_time)}. Platform freed."
            })
        j += 1

    elapsed = time.perf_counter() - start_time

    return {
        "min_platforms": max_platforms,
        "max_simultaneous_occupancy": max_platforms,
        "trains_processed": n,
        "execution_time_seconds": elapsed,
        "execution_time_ms": elapsed * 1000.0,
        "step_log": step_log,
        "events": events
    }
