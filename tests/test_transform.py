from transform import transform_records, summarize


def test_transform_filters_missing_temps():
    records = [
        {"city": "Testville", "date": "2026-01-01", "temp_max": 10.0, "temp_min": 2.0, "precipitation": 0.0},
        {"city": "Testville", "date": "2026-01-02", "temp_max": None, "temp_min": 5.0, "precipitation": 1.0},
    ]
    result = transform_records(records)
    assert result["skipped"] == 1
    assert result["total_processed"] == 2
    assert len(result["records"]) == 1


def test_transform_computes_avg_temp():
    records = [
        {"city": "Testville", "date": "2026-01-01", "temp_max": 10.0, "temp_min": 0.0, "precipitation": 0.0},
    ]
    result = transform_records(records)
    assert result["records"][0]["temp_avg"] == 5.0


def test_transform_swaps_inverted_min_max():
    records = [
        {"city": "Testville", "date": "2026-01-01", "temp_max": 2.0, "temp_min": 10.0, "precipitation": 0.0},
    ]
    result = transform_records(records)
    cleaned = result["records"][0]
    assert cleaned["temp_max"] == 10.0
    assert cleaned["temp_min"] == 2.0


def test_transform_handles_missing_precipitation():
    records = [
        {"city": "Testville", "date": "2026-01-01", "temp_max": 10.0, "temp_min": 0.0, "precipitation": None},
    ]
    result = transform_records(records)
    assert result["records"][0]["precipitation"] == 0.0


def test_summarize_empty_list_returns_none():
    assert summarize([]) is None


def test_summarize_computes_aggregates():
    clean_records = [
        {"city": "Testville", "date": "2026-01-01", "temp_max": 10.0, "temp_min": 0.0, "temp_avg": 5.0, "precipitation": 2.0},
        {"city": "Testville", "date": "2026-01-02", "temp_max": 20.0, "temp_min": 10.0, "temp_avg": 15.0, "precipitation": 3.0},
    ]
    summary = summarize(clean_records)
    assert summary["city"] == "Testville"
    assert summary["days"] == 2
    assert summary["avg_temp"] == 10.0
    assert summary["highest_temp"] == 20.0
    assert summary["lowest_temp"] == 0.0
    assert summary["total_precipitation"] == 5.0
