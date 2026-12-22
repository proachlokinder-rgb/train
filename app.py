"""
=============================================================================
RAILWAY PLATFORM ALLOCATION SYSTEM USING GREEDY ALGORITHM
FLASK BACKEND & REST API SERVER
=============================================================================
Design and Analysis of Algorithms (DAA) - B.Tech CSE 5th Semester Project
=============================================================================
"""

import os
import json
import csv
import io
import datetime
from flask import Flask, render_template, request, jsonify, Response, send_file
from algorithms.minimum_platforms import (
    find_minimum_platforms,
    time_to_minutes,
    minutes_to_time
)
from algorithms.platform_allocation import (
    allocate_platforms,
    verify_no_platform_conflicts
)
from algorithms.performance import (
    run_performance_benchmarks,
    generate_synthetic_trains
)

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
TRAINS_FILE = os.path.join(DATA_DIR, 'trains.json')

# Standard demo dataset for reset
DEFAULT_DEMO_TRAINS = [
    {"train_number": "12001", "train_name": "Shatabdi Express", "arrival_time": "09:00", "departure_time": "09:30", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12002", "train_name": "Rajdhani Express", "arrival_time": "09:10", "departure_time": "09:40", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12003", "train_name": "Vande Bharat", "arrival_time": "09:20", "departure_time": "09:50", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12004", "train_name": "Duronto Express", "arrival_time": "09:30", "departure_time": "10:00", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12005", "train_name": "Tejas Express", "arrival_time": "10:15", "departure_time": "10:45", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12006", "train_name": "Garib Rath Express", "arrival_time": "11:00", "departure_time": "11:40", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12007", "train_name": "Gatimaan Express", "arrival_time": "11:20", "departure_time": "12:00", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12008", "train_name": "Sampark Kranti", "arrival_time": "13:00", "departure_time": "13:50", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12009", "train_name": "Humsafar Express", "arrival_time": "13:30", "departure_time": "14:15", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12010", "train_name": "Mahamana Express", "arrival_time": "15:00", "departure_time": "15:45", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12011", "train_name": "Jan Shatabdi Express", "arrival_time": "16:30", "departure_time": "17:15", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12012", "train_name": "Superfast Mail", "arrival_time": "17:00", "departure_time": "17:45", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12013", "train_name": "Kashi Vishwanath Express", "arrival_time": "18:00", "departure_time": "18:40", "arrival_day": "Day 1", "departure_day": "Day 1"},
    {"train_number": "12014", "train_name": "Vande Bharat Night", "arrival_time": "20:00", "departure_time": "20:45", "arrival_day": "Day 1", "departure_day": "Day 1"}
]


# =============================================================================
# HELPER FUNCTIONS: FILE PERSISTENCE & VALIDATION
# =============================================================================

def load_trains_from_disk():
    """Reads train records from JSON file."""
    if not os.path.exists(TRAINS_FILE):
        save_trains_to_disk(DEFAULT_DEMO_TRAINS)
        return DEFAULT_DEMO_TRAINS
    try:
        with open(TRAINS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {TRAINS_FILE}: {e}")
        return []


def save_trains_to_disk(trains):
    """Writes train records to JSON file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(TRAINS_FILE, 'w', encoding='utf-8') as f:
        json.dump(trains, f, indent=2)


def validate_train_payload(payload, is_update=False, existing_train_number=None):
    """
    Strict server-side validation for train records.
    Validation rules:
    - Train number must be non-empty and unique.
    - Train name must be non-empty string.
    - Arrival & Departure times must be valid HH:MM (24-hour format).
    - Arrival time must be earlier than departure time.
    """
    errors = []

    # Train Number
    train_number = str(payload.get('train_number', '')).strip()
    if not train_number:
        errors.append("Train Number is required.")
    
    # Train Name
    train_name = str(payload.get('train_name', '')).strip()
    if not train_name:
        errors.append("Train Name is required.")

    # Time validations
    arr_time = str(payload.get('arrival_time', '')).strip()
    dep_time = str(payload.get('departure_time', '')).strip()

    arr_m = None
    dep_m = None

    if not arr_time:
        errors.append("Arrival Time is required.")
    else:
        try:
            arr_m = time_to_minutes(arr_time)
        except ValueError as ve:
            errors.append(f"Invalid Arrival Time: {str(ve)}")

    if not dep_time:
        errors.append("Departure Time is required.")
    else:
        try:
            dep_m = time_to_minutes(dep_time)
        except ValueError as ve:
            errors.append(f"Invalid Departure Time: {str(ve)}")

    if arr_m is not None and dep_m is not None:
        if arr_m >= dep_m:
            errors.append(
                f"Arrival time ({arr_time}) must be earlier than Departure time ({dep_time}) for same-day operations."
            )

    # Check uniqueness of train number
    if train_number:
        all_trains = load_trains_from_disk()
        for t in all_trains:
            t_num = str(t.get('train_number', '')).strip()
            if is_update and existing_train_number is not None:
                if t_num == train_number and t_num != str(existing_train_number).strip():
                    errors.append(f"Train number '{train_number}' already exists in the system.")
                    break
            else:
                if t_num == train_number:
                    errors.append(f"Train number '{train_number}' already exists in the system.")
                    break

    sanitized = {
        "train_number": train_number,
        "train_name": train_name,
        "arrival_time": arr_time,
        "departure_time": dep_time,
        "arrival_day": str(payload.get('arrival_day', 'Day 1')).strip() or 'Day 1',
        "departure_day": str(payload.get('departure_day', 'Day 1')).strip() or 'Day 1'
    }

    return (len(errors) == 0, errors, sanitized)


# =============================================================================
# WEB PAGE ROUTES
# =============================================================================

@app.route('/')
def route_dashboard():
    """Main Dashboard with live stats and quick overview."""
    return render_template('index.html', active_page='dashboard')


@app.route('/trains')
def route_trains():
    """Train Schedule Management (CRUD)."""
    return render_template('trains.html', active_page='trains')


@app.route('/allocation')
def route_allocation():
    """Platform Allocation Timetable & Visual Gantt Chart."""
    return render_template('allocation.html', active_page='allocation')


@app.route('/analysis')
def route_analysis():
    """DAA Algorithm Theoretical Analysis and Worked Example."""
    return render_template('analysis.html', active_page='analysis')


@app.route('/performance')
def route_performance():
    """Empirical Benchmarking and Chart.js Performance Graphs."""
    return render_template('performance.html', active_page='performance')


@app.route('/reports')
def route_reports():
    """Printable Operations Report and CSV Export."""
    return render_template('reports.html', active_page='reports')


# =============================================================================
# REST API ENDPOINTS
# =============================================================================

@app.route('/api/trains', methods=['GET'])
def api_get_trains():
    """
    Retrieves all trains with optional search query, platform filter, and sorting.
    Query params:
      - search: string
      - sort_by: 'arrival' | 'departure' | 'number' | 'name'
      - order: 'asc' | 'desc'
      - platform: int
    """
    trains = load_trains_from_disk()

    # Search filter
    search_query = request.args.get('search', '').strip().lower()
    if search_query:
        trains = [
            t for t in trains
            if search_query in str(t.get('train_number', '')).lower() or
               search_query in str(t.get('train_name', '')).lower()
        ]

    # Calculate allocations if platform filter is requested
    platform_filter = request.args.get('platform', '').strip()
    if platform_filter:
        try:
            target_plat = int(platform_filter)
            alloc_res = allocate_platforms(trains)
            alloc_map = {a['train_number']: a['allocated_platform'] for a in alloc_res['allocations']}
            trains = [t for t in trains if alloc_map.get(str(t['train_number'])) == target_plat]
        except ValueError:
            pass

    # Sorting
    sort_by = request.args.get('sort_by', 'arrival').lower()
    order = request.args.get('order', 'asc').lower()
    reverse = (order == 'desc')

    def get_sort_key(item):
        if sort_by == 'departure':
            return time_to_minutes(item['departure_time'])
        elif sort_by == 'number':
            try:
                return (0, int(item['train_number']))
            except ValueError:
                return (1, str(item['train_number']))
        elif sort_by == 'name':
            return str(item['train_name']).lower()
        else:  # default 'arrival'
            return time_to_minutes(item['arrival_time'])

    trains.sort(key=get_sort_key, reverse=reverse)

    return jsonify({
        "success": True,
        "count": len(trains),
        "trains": trains
    })


@app.route('/api/trains', methods=['POST'])
def api_add_train():
    """Adds a new train to the schedule."""
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"success": False, "error": "Invalid JSON body provided."}), 400

    is_valid, errors, sanitized = validate_train_payload(payload, is_update=False)
    if not is_valid:
        return jsonify({"success": False, "errors": errors, "error": "; ".join(errors)}), 400

    trains = load_trains_from_disk()
    trains.append(sanitized)
    save_trains_to_disk(trains)

    return jsonify({
        "success": True,
        "message": f"Train {sanitized['train_number']} ({sanitized['train_name']}) added successfully.",
        "train": sanitized
    }), 201


@app.route('/api/trains/<train_number>', methods=['PUT'])
def api_update_train(train_number):
    """Updates an existing train's details."""
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"success": False, "error": "Invalid JSON body provided."}), 400

    trains = load_trains_from_disk()
    target_idx = None
    for idx, t in enumerate(trains):
        if str(t.get('train_number', '')).strip() == str(train_number).strip():
            target_idx = idx
            break

    if target_idx is None:
        return jsonify({"success": False, "error": f"Train {train_number} not found."}), 404

    is_valid, errors, sanitized = validate_train_payload(
        payload, is_update=True, existing_train_number=train_number
    )
    if not is_valid:
        return jsonify({"success": False, "errors": errors, "error": "; ".join(errors)}), 400

    trains[target_idx] = sanitized
    save_trains_to_disk(trains)

    return jsonify({
        "success": True,
        "message": f"Train {sanitized['train_number']} updated successfully.",
        "train": sanitized
    }), 200


@app.route('/api/trains/<train_number>', methods=['DELETE'])
def api_delete_train(train_number):
    """Deletes a train from the schedule."""
    trains = load_trains_from_disk()
    new_trains = [t for t in trains if str(t.get('train_number', '')).strip() != str(train_number).strip()]

    if len(new_trains) == len(trains):
        return jsonify({"success": False, "error": f"Train {train_number} not found."}), 404

    save_trains_to_disk(new_trains)
    return jsonify({
        "success": True,
        "message": f"Train {train_number} deleted successfully."
    }), 200


@app.route('/api/allocations', methods=['GET'])
def api_get_allocations():
    """
    Executes the Heap-based Platform Allocation algorithm on current trains.
    Returns assigned platforms, timetable structure, and conflict status.
    """
    trains = load_trains_from_disk()
    allocation_result = allocate_platforms(trains)

    # Compute timeline boundaries for visual gantt chart
    if trains:
        min_arr = min(time_to_minutes(t['arrival_time']) for t in trains)
        max_dep = max(time_to_minutes(t['departure_time']) for t in trains)
    else:
        min_arr = 0
        max_dep = 1440

    allocation_result["timeline_start_minutes"] = min_arr
    allocation_result["timeline_end_minutes"] = max_dep
    allocation_result["timeline_start_str"] = minutes_to_time(min_arr)
    allocation_result["timeline_end_str"] = minutes_to_time(max_dep)

    return jsonify({
        "success": True,
        "data": allocation_result
    })


@app.route('/api/statistics', methods=['GET'])
def api_get_statistics():
    """
    Calculates dynamic statistics for dashboard summary cards.
    Query param `time`: simulated 24-hr time "HH:MM" (defaults to current server time).
    """
    trains = load_trains_from_disk()
    alloc_res = allocate_platforms(trains)
    min_res = find_minimum_platforms(trains)

    # Determine reference time
    ref_time_str = request.args.get('time', '').strip()
    if ref_time_str:
        try:
            ref_minutes = time_to_minutes(ref_time_str)
        except ValueError:
            now = datetime.datetime.now()
            ref_minutes = now.hour * 60 + now.minute
            ref_time_str = minutes_to_time(ref_minutes)
    else:
        now = datetime.datetime.now()
        ref_minutes = now.hour * 60 + now.minute
        ref_time_str = minutes_to_time(ref_minutes)

    # Count currently occupied platforms at ref_minutes
    currently_docked = []
    occupied_platform_numbers = set()

    for alloc in alloc_res["allocations"]:
        # Train is docked if arrival_minutes <= ref_minutes < departure_minutes
        if alloc["arrival_minutes"] <= ref_minutes < alloc["departure_minutes"]:
            currently_docked.append(alloc)
            occupied_platform_numbers.add(alloc["allocated_platform"])

    total_platforms = alloc_res["total_platforms_used"]
    num_occupied = len(occupied_platform_numbers)
    num_available = max(0, total_platforms - num_occupied)

    # Utilization rate
    utilization_rate = round((num_occupied / total_platforms * 100), 1) if total_platforms > 0 else 0.0

    return jsonify({
        "success": True,
        "reference_time": ref_time_str,
        "reference_minutes": ref_minutes,
        "total_trains": len(trains),
        "total_platforms": total_platforms,
        "platforms_currently_occupied": num_occupied,
        "available_platforms": num_available,
        "minimum_platforms_required": min_res["min_platforms"],
        "utilization_percentage": utilization_rate,
        "currently_docked_trains": currently_docked,
        "conflicts_detected": alloc_res["conflicts_detected"]
    })


@app.route('/api/analysis', methods=['GET'])
def api_get_analysis():
    """
    Provides DAA algorithmic analysis, execution traces, and worked example.
    """
    trains = load_trains_from_disk()
    current_run = find_minimum_platforms(trains, record_steps=True)
    alloc_run = allocate_platforms(trains)

    # Syllabus worked example:
    # Train A: 09:00 - 09:30
    # Train B: 09:10 - 09:40
    # Train C: 09:20 - 09:50
    # Train D: 09:30 - 10:00
    worked_example_trains = [
        {"train_number": "12001", "train_name": "Train A (Shatabdi)", "arrival_time": "09:00", "departure_time": "09:30"},
        {"train_number": "12002", "train_name": "Train B (Rajdhani)", "arrival_time": "09:10", "departure_time": "09:40"},
        {"train_number": "12003", "train_name": "Train C (Vande Bharat)", "arrival_time": "09:20", "departure_time": "09:50"},
        {"train_number": "12004", "train_name": "Train D (Duronto)", "arrival_time": "09:30", "departure_time": "10:00"}
    ]
    worked_min_res = find_minimum_platforms(worked_example_trains, record_steps=True)
    worked_alloc_res = allocate_platforms(worked_example_trains)

    return jsonify({
        "success": True,
        "current_schedule_analysis": {
            "trains_count": len(trains),
            "minimum_platforms": current_run["min_platforms"],
            "max_occupancy": current_run["max_simultaneous_occupancy"],
            "execution_time_ms": current_run["execution_time_ms"],
            "step_log": current_run["step_log"][:30],  # cap at 30 for UI brevity
            "total_steps": len(current_run["step_log"])
        },
        "worked_example": {
            "trains": worked_example_trains,
            "minimum_platforms": worked_min_res["min_platforms"],
            "step_log": worked_min_res["step_log"],
            "allocations": worked_alloc_res["allocations"],
            "explanation": (
                "At 09:30, Train A departs at the exact moment Train D arrives. "
                "Because departures are processed first under the station's turnaround rule, "
                "Platform 1 is freed and immediately reused for Train D. "
                "Hence, only 3 platforms are needed rather than 4."
            )
        },
        "theoretical_complexities": {
            "minimum_platforms": {
                "algorithm": "Greedy Algorithm (Sorting + Two Pointers)",
                "time_complexity": "O(n log n)",
                "space_complexity": "O(n)",
                "rationale": "Sorting arrival and departure arrays takes O(n log n). Linear two-pointer sweep takes O(n)."
            },
            "platform_allocation": {
                "algorithm": "Greedy Interval Coloring with Min-Heap (heapq)",
                "time_complexity": "O(n log n)",
                "space_complexity": "O(n)",
                "rationale": "Sorting trains takes O(n log n). Each train undergoes log(n) heap push/pop operations."
            }
        }
    })


@app.route('/api/performance-test', methods=['POST'])
def api_performance_test():
    """
    Executes empirical performance benchmarks for train sizes.
    Body JSON: {"sizes": [100, 500, 1000, 5000]}
    """
    payload = request.get_json(silent=True) or {}
    sizes = payload.get('sizes', [100, 500, 1000, 5000])

    # Validate sizes to protect local machine from excessive memory allocation
    valid_sizes = []
    for s in sizes:
        try:
            val = int(s)
            if 10 <= val <= 10000:
                valid_sizes.append(val)
        except (ValueError, TypeError):
            pass

    if not valid_sizes:
        valid_sizes = [100, 500, 1000, 5000]

    benchmark_data = run_performance_benchmarks(valid_sizes)
    return jsonify({
        "success": True,
        "data": benchmark_data
    })


@app.route('/api/trains/reset-demo', methods=['POST'])
def api_reset_demo():
    """Resets the station train dataset to the rich default Indian Railways demo dataset."""
    save_trains_to_disk(DEFAULT_DEMO_TRAINS)
    return jsonify({
        "success": True,
        "message": "Train schedule successfully reset to Indian Railways demo dataset.",
        "count": len(DEFAULT_DEMO_TRAINS)
    })


@app.route('/api/export/csv', methods=['GET'])
def api_export_csv():
    """Exports train schedules and platform allocations as a downloadable CSV."""
    trains = load_trains_from_disk()
    alloc_res = allocate_platforms(trains)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Train Number", "Train Name", "Arrival Time", "Departure Time",
        "Arrival Day", "Departure Day", "Allocated Platform", "Turnaround Duration (Mins)", "Status"
    ])

    for a in alloc_res["allocations"]:
        writer.writerow([
            a["train_number"],
            a["train_name"],
            a["arrival_time"],
            a["departure_time"],
            a["arrival_day"],
            a["departure_day"],
            f"Platform {a['allocated_platform']}",
            a["duration_minutes"],
            a["allocation_status"]
        ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=railway_platform_allocations.csv"
    return response


@app.route('/api/export/json', methods=['GET'])
def api_export_json():
    """Exports train schedules and allocations as a downloadable JSON file."""
    trains = load_trains_from_disk()
    alloc_res = allocate_platforms(trains)
    min_res = find_minimum_platforms(trains)

    export_obj = {
        "export_timestamp": datetime.datetime.now().isoformat(),
        "total_trains": len(trains),
        "minimum_platforms_required": min_res["min_platforms"],
        "total_platforms_allocated": alloc_res["total_platforms_used"],
        "conflicts_detected": alloc_res["conflicts_detected"],
        "allocations": alloc_res["allocations"],
        "platform_schedules": alloc_res["platform_schedules"]
    }

    response = Response(json.dumps(export_obj, indent=2), mimetype="application/json")
    response.headers["Content-Disposition"] = "attachment; filename=railway_platform_allocations.json"
    return response


if __name__ == '__main__':
    # Ensure default data file exists on startup
    if not os.path.exists(TRAINS_FILE):
        save_trains_to_disk(DEFAULT_DEMO_TRAINS)
    
    print("\n" + "=" * 70)
    print("RAILWAY PLATFORM ALLOCATION SYSTEM (DAA PROJECT)")
    print("Greedy Minimum Platforms & Heap-based Platform Allocation")
    print("Starting Flask web server at: http://127.0.0.1:5000")
    print("=" * 70 + "\n")

    app.run(host='127.0.0.1', port=5000, debug=True)
