"""
Automated tests for Flask Web Routes, REST API, and Server-Side Validation.
Validates:
- GET /api/trains
- POST /api/trains (creation and validation)
- Duplicate train number rejection
- Invalid time rejection (arrival >= departure, bad formats)
- PUT /api/trains/<num>
- DELETE /api/trains/<num>
- GET /api/statistics
- GET /api/allocations
- GET /api/analysis
- POST /api/performance-test
- CSV and JSON exports
"""

import json
import pytest
from app import app, load_trains_from_disk, save_trains_to_disk, DEFAULT_DEMO_TRAINS


@pytest.fixture
def client():
    app.config['TESTING'] = True
    # Reset test data to demo trains
    save_trains_to_disk(list(DEFAULT_DEMO_TRAINS[:5]))
    with app.test_client() as client:
        yield client
    # Clean up
    save_trains_to_disk(DEFAULT_DEMO_TRAINS)


class TestWebPages:
    def test_pages_render_successfully(self, client):
        for route in ['/', '/trains', '/allocation', '/analysis', '/performance', '/reports']:
            res = client.get(route)
            assert res.status_code == 200


class TestTrainAPI:
    def test_get_trains(self, client):
        res = client.get('/api/trains')
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "trains" in data

    def test_add_valid_train(self, client):
        new_train = {
            "train_number": "99999",
            "train_name": "Special Antigravity Express",
            "arrival_time": "05:00",
            "departure_time": "05:45",
            "arrival_day": "Day 1",
            "departure_day": "Day 1"
        }
        res = client.post('/api/trains', json=new_train)
        assert res.status_code == 201
        data = res.get_json()
        assert data["success"] is True
        assert data["train"]["train_number"] == "99999"

    def test_reject_duplicate_train_number(self, client):
        duplicate_train = {
            "train_number": "12001",  # already exists in demo set
            "train_name": "Duplicate Express",
            "arrival_time": "06:00",
            "departure_time": "06:30"
        }
        res = client.post('/api/trains', json=duplicate_train)
        assert res.status_code == 400
        data = res.get_json()
        assert data["success"] is False
        assert "already exists" in data["error"]

    def test_reject_arrival_after_departure(self, client):
        invalid_time_train = {
            "train_number": "88888",
            "train_name": "Backwards Express",
            "arrival_time": "10:30",
            "departure_time": "09:30"  # earlier than arrival!
        }
        res = client.post('/api/trains', json=invalid_time_train)
        assert res.status_code == 400
        data = res.get_json()
        assert data["success"] is False
        assert "earlier than Departure time" in data["error"]

    def test_reject_invalid_time_format(self, client):
        bad_format_train = {
            "train_number": "77777",
            "train_name": "Bad Time Express",
            "arrival_time": "25:70",
            "departure_time": "26:80"
        }
        res = client.post('/api/trains', json=bad_format_train)
        assert res.status_code == 400
        data = res.get_json()
        assert data["success"] is False

    def test_update_train(self, client):
        update_payload = {
            "train_number": "12001",
            "train_name": "Shatabdi Express Super Deluxe",
            "arrival_time": "09:05",
            "departure_time": "09:35",
            "arrival_day": "Day 1",
            "departure_day": "Day 1"
        }
        res = client.put('/api/trains/12001', json=update_payload)
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert data["train"]["train_name"] == "Shatabdi Express Super Deluxe"

    def test_delete_train(self, client):
        res = client.delete('/api/trains/12001')
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True

        # Verify not found now
        res_del_again = client.delete('/api/trains/12001')
        assert res_del_again.status_code == 404


class TestAnalysisAndAllocationsAPI:
    def test_allocations_api(self, client):
        res = client.get('/api/allocations')
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "allocations" in data["data"]
        assert data["data"]["conflicts_detected"] is False

    def test_statistics_api(self, client):
        res = client.get('/api/statistics?time=09:15')
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "total_trains" in data
        assert "minimum_platforms_required" in data
        assert "platforms_currently_occupied" in data

    def test_analysis_api(self, client):
        res = client.get('/api/analysis')
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "worked_example" in data
        assert "theoretical_complexities" in data

    def test_performance_test_api(self, client):
        res = client.post('/api/performance-test', json={"sizes": [10, 50]})
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert len(data["data"]["results"]) == 2

    def test_exports_csv_and_json(self, client):
        res_csv = client.get('/api/export/csv')
        assert res_csv.status_code == 200
        assert "text/csv" in res_csv.content_type

        res_json = client.get('/api/export/json')
        assert res_json.status_code == 200
        assert "application/json" in res_json.content_type
