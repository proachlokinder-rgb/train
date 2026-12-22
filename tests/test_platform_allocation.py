"""
Automated unit tests for the Heap-based Platform Allocation algorithm.
Validates conflict-free scheduling, smallest platform number reuse,
consistency with the Minimum Platforms algorithm, and conflict detection.
"""

import pytest
from algorithms.platform_allocation import allocate_platforms, verify_no_platform_conflicts
from algorithms.minimum_platforms import find_minimum_platforms


class TestPlatformAllocationAlgorithm:
    def test_empty_allocation(self):
        """Empty input yields 0 platforms and empty allocation list."""
        res = allocate_platforms([])
        assert res["total_platforms_used"] == 0
        assert res["allocations"] == []
        assert res["conflicts_detected"] is False

    def test_single_train_allocation(self):
        """Single train gets Platform 1."""
        trains = [
            {"train_number": "12001", "train_name": "Shatabdi", "arrival_time": "09:00", "departure_time": "09:30"}
        ]
        res = allocate_platforms(trains)
        assert res["total_platforms_used"] == 1
        assert len(res["allocations"]) == 1
        assert res["allocations"][0]["allocated_platform"] == 1
        assert res["conflicts_detected"] is False

    def test_non_overlapping_trains_reuse_platform(self):
        """Non-overlapping trains must all reuse Platform 1."""
        trains = [
            {"train_number": "T1", "train_name": "Morning 1", "arrival_time": "08:00", "departure_time": "08:30"},
            {"train_number": "T2", "train_name": "Morning 2", "arrival_time": "08:45", "departure_time": "09:15"},
            {"train_number": "T3", "train_name": "Morning 3", "arrival_time": "09:30", "departure_time": "10:00"}
        ]
        res = allocate_platforms(trains)
        assert res["total_platforms_used"] == 1
        for alloc in res["allocations"]:
            assert alloc["allocated_platform"] == 1
        assert res["conflicts_detected"] is False

    def test_overlapping_trains_receive_distinct_platforms(self):
        """Overlapping trains must receive distinct platform numbers without collision."""
        trains = [
            {"train_number": "T1", "train_name": "Train 1", "arrival_time": "09:00", "departure_time": "10:00"},
            {"train_number": "T2", "train_name": "Train 2", "arrival_time": "09:15", "departure_time": "09:45"},
            {"train_number": "T3", "train_name": "Train 3", "arrival_time": "09:30", "departure_time": "10:30"}
        ]
        res = allocate_platforms(trains)
        assert res["total_platforms_used"] == 3
        assigned_platforms = [a["allocated_platform"] for a in res["allocations"]]
        assert set(assigned_platforms) == {1, 2, 3}
        assert res["conflicts_detected"] is False

    def test_worked_example_platform_reuse(self):
        """
        In the worked example:
        Train A (09:00 - 09:30) takes Platform 1.
        Train B (09:10 - 09:40) takes Platform 2.
        Train C (09:20 - 09:50) takes Platform 3.
        Train D (09:30 - 10:00) arrives at 09:30.
        Train A departs at 09:30, releasing Platform 1.
        Train D greedily grabs the freed Platform 1!
        Total platforms used: 3.
        """
        trains = [
            {"train_number": "A", "train_name": "Train A", "arrival_time": "09:00", "departure_time": "09:30"},
            {"train_number": "B", "train_name": "Train B", "arrival_time": "09:10", "departure_time": "09:40"},
            {"train_number": "C", "train_name": "Train C", "arrival_time": "09:20", "departure_time": "09:50"},
            {"train_number": "D", "train_name": "Train D", "arrival_time": "09:30", "departure_time": "10:00"}
        ]
        res = allocate_platforms(trains)
        assert res["total_platforms_used"] == 3
        assert res["conflicts_detected"] is False

        alloc_map = {a["train_number"]: a["allocated_platform"] for a in res["allocations"]}
        assert alloc_map["A"] == 1
        assert alloc_map["B"] == 2
        assert alloc_map["C"] == 3
        assert alloc_map["D"] == 1  # Reuses Platform 1!

    def test_algorithm_consistency(self):
        """
        Verify that the cardinality from find_minimum_platforms
        matches the total_platforms_used from allocate_platforms on identical data.
        """
        trains = [
            {"train_number": "101", "train_name": "T1", "arrival_time": "06:00", "departure_time": "07:30"},
            {"train_number": "102", "train_name": "T2", "arrival_time": "06:15", "departure_time": "06:45"},
            {"train_number": "103", "train_name": "T3", "arrival_time": "06:30", "departure_time": "07:00"},
            {"train_number": "104", "train_name": "T4", "arrival_time": "06:45", "departure_time": "08:00"},
            {"train_number": "105", "train_name": "T5", "arrival_time": "07:15", "departure_time": "08:30"},
            {"train_number": "106", "train_name": "T6", "arrival_time": "08:15", "departure_time": "09:00"}
        ]
        min_res = find_minimum_platforms(trains)
        alloc_res = allocate_platforms(trains)

        assert alloc_res["total_platforms_used"] == min_res["min_platforms"]
        assert alloc_res["conflicts_detected"] is False

    def test_conflict_verifier_detects_collision(self):
        """Test the conflict detection validator when a collision is injected intentionally."""
        # Simulated buggy schedule where two overlapping trains are placed on Platform 1
        buggy_schedule = {
            1: [
                {"train_number": "T1", "train_name": "T1", "arrival_time": "09:00", "departure_time": "10:00", "arrival_minutes": 540, "departure_minutes": 600},
                {"train_number": "T2", "train_name": "T2", "arrival_time": "09:30", "departure_time": "10:30", "arrival_minutes": 570, "departure_minutes": 630}
            ]
        }
        has_conflict, details = verify_no_platform_conflicts(buggy_schedule)
        assert has_conflict is True
        assert len(details) > 0
