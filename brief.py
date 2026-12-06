"""Build evidence for a passenger brief from one scheduled departure series."""

import argparse
import csv
import json
import re
from pathlib import Path


def service_seconds(time: str) -> int:
    if not re.fullmatch(r"[0-9]{1,3}:[0-5][0-9]:[0-5][0-9]", time):
        raise ValueError(f"Invalid service-day time: {time!r}")
    hours, minutes, seconds = map(int, time.split(":"))
    return hours * 3600 + minutes * 60 + seconds


def summarize(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not {"trip_id", "departure_time"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain trip_id and departure_time columns")
        departures = [
            (service_seconds(row["departure_time"] or ""), row["trip_id"], row["departure_time"])
            for row in reader
        ]
    trip_ids = [trip for _, trip, _ in departures]
    if any(not trip for trip in trip_ids) or len(set(trip_ids)) != len(trip_ids):
        raise ValueError("Expected a unique, nonempty trip_id per departure")
    departures.sort()
    gaps = [
        {
            "evidence_id": f"gap-{index:02}",
            "from_trip": before[1],
            "to_trip": after[1],
            "from_time": before[2],
            "to_time": after[2],
            "gap_seconds": after[0] - before[0],
        }
        for index, (before, after) in enumerate(zip(departures, departures[1:]), start=1)
    ]
    return {
        "scheduled_departures": len(departures),
        "max_gap_seconds": max((gap["gap_seconds"] for gap in gaps), default=None),
        "gaps": gaps,
        "draft_prompt": (
            "Summarize the scheduled service for passengers in two sentences. "
            "Cite gap evidence IDs for headway claims, and explain service-day "
            "times after midnight. Do not infer actual delays or waiting times."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(summarize(args.csv_file), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
