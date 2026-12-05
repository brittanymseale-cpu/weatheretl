def transform_records(records):
    """Clean and validate raw weather records, computing a summary of the batch."""
    clean = []
    skipped = 0

    for r in records:
        if r["temp_max"] is None or r["temp_min"] is None:
            skipped += 1
            continue

        temp_max = round(float(r["temp_max"]), 1)
        temp_min = round(float(r["temp_min"]), 1)
        precipitation = round(float(r["precipitation"]), 1) if r["precipitation"] is not None else 0.0

        if temp_min > temp_max:
            temp_min, temp_max = temp_max, temp_min

        clean.append({
            "city": r["city"],
            "date": r["date"],
            "temp_max": temp_max,
            "temp_min": temp_min,
            "temp_avg": round((temp_max + temp_min) / 2, 1),
            "precipitation": precipitation,
        })

    return {
        "records": clean,
        "skipped": skipped,
        "total_processed": len(records),
    }


def summarize(clean_records):
    """Compute aggregate stats (avg/min/max temp, total precip) across a batch of clean records."""
    if not clean_records:
        return None

    temps_avg = [r["temp_avg"] for r in clean_records]
    temps_max = [r["temp_max"] for r in clean_records]
    temps_min = [r["temp_min"] for r in clean_records]
    precip_total = sum(r["precipitation"] for r in clean_records)

    return {
        "city": clean_records[0]["city"],
        "days": len(clean_records),
        "avg_temp": round(sum(temps_avg) / len(temps_avg), 1),
        "highest_temp": max(temps_max),
        "lowest_temp": min(temps_min),
        "total_precipitation": round(precip_total, 1),
    }
