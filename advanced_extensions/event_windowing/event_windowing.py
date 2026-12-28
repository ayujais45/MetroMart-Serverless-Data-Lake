
import json
from pathlib import Path
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "stream_events.jsonl"
OUTPUT_FILE = BASE_DIR / "event_window_results.json"

WINDOW_MINUTES = 5


def parse_timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_events():
    events = []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                event = json.loads(line)

                event["parsed_event_time"] = parse_timestamp(
                    event["event_time"]
                )

                event["parsed_ingestion_time"] = parse_timestamp(
                    event["ingestion_time"]
                )

                events.append(event)

    return events


def calculate_windows(events):

    events.sort(key=lambda x: x["parsed_event_time"])

    results = []

    unique_times = sorted({
        event["parsed_event_time"] for event in events
    })

    for current_time in unique_times:

        window_start = current_time - timedelta(
            minutes=WINDOW_MINUTES
        )

        window_events = [
            event for event in events
            if window_start <= event["parsed_event_time"] <= current_time
        ]

        order_count = sum(
            1 for event in window_events
            if event["event_type"] == "order_placed"
        )

        payment_total = sum(
            float(event["payload"].get("amount", 0))
            for event in window_events
            if event["event_type"] == "payment_received"
        )

        late_events = sum(
            1 for event in window_events
            if event["parsed_ingestion_time"] - event["parsed_event_time"] > timedelta(minutes=2)
        )

        result = {
            "window_start": window_start.isoformat(),
            "window_end": current_time.isoformat(),
            "order_count": order_count,
            "payment_total": payment_total,
            "late_events": late_events
        }

        results.append(result)

    return results


def main():

    events = load_events()

    results = calculate_windows(events)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\n===== EVENT-TIME WINDOWING RESULTS =====")

    for result in results:
        print(json.dumps(result, indent=4))

    print("\nTotal events processed:", len(events))
    print("Late events detected:", sum(
    1 for event in events
    if event["parsed_ingestion_time"] - event["parsed_event_time"] > timedelta(minutes=2)
))
    print("\nResults saved to:", OUTPUT_FILE)
    print("EVENT-TIME WINDOWING COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
