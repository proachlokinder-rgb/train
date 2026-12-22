"""
Automated unit tests for the Greedy Minimum Platforms algorithm.
Tests empty lists, single trains, non-overlapping schedules,
overlapping schedules, equal arrival/departure turnaround, and error handling.
"""

import pytest
from algorithms.minimum_platforms import (
    find_minimum_platforms,
    time_to_minutes,
    minutes_to_time
)


class TestTimeConversions:
    def test_valid_conversions(self):
        assert time_to_minutes("00:00") == 0
        assert time_to_minutes("09:30") == 570
        assert time_to_minutes("12:00") == 720
        assert time_to_minutes("23:59") == 1439
        assert minutes_to_time(570) == "09:30"
        assert minutes_to_time(0) == "00:00"

    def test_invalid_formats(self):
        with pytest.raises(ValueError):
            time_to_minutes("25:00")
        with pytest.raises(ValueError):
            time_to_minutes("12:65")
        with pytest.raises(ValueError):
            time_to_minutes("invalid")
        with pytest.raises(ValueError):
            time_to_minutes("9:30:00")


class TestMinimumPlatformsAlgorithm:
    def test_empty_train_list(self):
        """Empty schedule requires 0 platforms."""
        result = find_minimum_platforms([])
        assert result["min_platforms"] == 0
        assert result["trains_processed"] == 0
        assert result["max_simultaneous_occupancy"] == 0

    def test_single_train(self):
        """A single train requires exactly 1 platform."""
        trains = [
            {"train_number": "101", "train_name": "Test Express", "arrival_time": "09:00", "departure_time": "09:30"}
        ]
        result = find_minimum_platforms(trains)
        assert result["min_platforms"] == 1
        assert result["trains_processed"] == 1

    def test_non_overlapping_trains(self):
        """Consecutive trains with no time overlap require only 1 platform."""
        trains = [
            {"train_number": "101", "train_name": "Train A", "arrival_time": "09:00", "departure_time": "09:30"},
            {"train_number": "102", "train_name": "Train B", "arrival_time": "10:00", "departure_time": "10:30"},
            {"train_number": "103", "train_name": "Train C", "arrival_time": "11:00", "departure_time": "11:30"}
        ]
        result = find_minimum_platforms(trains)
        assert result["min_platforms"] == 1
        assert result["trains_processed"] == 3

    def test_multiple_overlapping_trains(self):
        """Three mutually overlapping trains require 3 platforms."""
        trains = [
            {"train_number": "101", "train_name": "Train A", "arrival_time": "09:00", "departure_time": "10:00"},
            {"train_number": "102", "train_name": "Train B", "arrival_time": "09:15", "departure_time": "09:45"},
            {"train_number": "103", "train_name": "Train C", "arrival_time": "09:30", "departure_time": "10:30"}
        ]
        result = find_minimum_platforms(trains)
        assert result["min_platforms"] == 3

    def test_equal_arrival_and_departure_times(self):
        """
        Crucial requirement: When train A departs at the exact time train B arrives,
        the platform is released first and reused, requiring only 1 platform.
        """
        trains = [
            {"train_number": "101", "train_name": "Train A", "arrival_time": "09:00", "departure_time": "09:30"},
            {"train_number": "102", "train_name": "Train B", "arrival_time": "09:30", "departure_time": "10:00"}
        ]
        result = find_minimum_platforms(trains)
        assert result["min_platforms"] == 1

    def test_worked_example_from_daa_syllabus(self):
        """
        Worked example:
        Train A: 09:00 - 09:30
        Train B: 09:10 - 09:40
        Train C: 09:20 - 09:50
        Train D: 09:30 - 10:00
        At 09:30, Train A departs just as Train D arrives.
        Platforms needed: 3.
        """
        trains = [
            {"train_number": "A", "train_name": "Train A", "arrival_time": "09:00", "departure_time": "09:30"},
            {"train_number": "B", "train_name": "Train B", "arrival_time": "09:10", "departure_time": "09:40"},
            {"train_number": "C", "train_name": "Train C", "arrival_time": "09:20", "departure_time": "09:50"},
            {"train_number": "D", "train_name": "Train D", "arrival_time": "09:30", "departure_time": "10:00"}
        ]
        result = find_minimum_platforms(trains, record_steps=True)
        assert result["min_platforms"] == 3
        assert len(result["step_log"]) > 0
