"""Generate small synthetic GlobalMart customer records.

This script uses only the Python standard library. The generated records are
fictional and intended for book exercises, never for production identity data.

Example:
    python datasets/generators/generate_globalmart_customers.py --count 100 --seed 42 --output /tmp/customers.csv
"""
from __future__ import annotations

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

FIRST_NAMES = ["Aarav", "Mira", "Kabir", "Anaya", "Rohan", "Ishita", "Dev", "Tara"]
LAST_NAMES = ["Sharma", "Iyer", "Das", "Nair", "Mehta", "Rao", "Sen", "Kapoor"]
CITIES = ["Kolkata", "Bengaluru", "Hyderabad", "Kochi", "Mumbai", "Pune", "Chennai"]
SEGMENTS = ["Consumer", "Corporate", "Small Business"]


def generate_customers(count: int, seed: int) -> list[dict[str, str]]:
    """Return deterministic synthetic customer dictionaries."""
    if count < 1:
        raise ValueError("count must be at least 1")

    rng = random.Random(seed)
    start_date = date(2024, 1, 1)
    records = []

    for index in range(1, count + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        customer_id = f"C{100000 + index}"
        records.append({
            "customer_id": customer_id,
            "customer_name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}.{index}@example.test",
            "city": rng.choice(CITIES),
            "customer_segment": rng.choice(SEGMENTS),
            "signup_date": (start_date + timedelta(days=rng.randint(0, 900))).isoformat(),
        })

    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=25, help="Number of records to generate")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument("--output", type=Path, default=Path("globalmart_customers.csv"))
    args = parser.parse_args()

    records = generate_customers(args.count, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    print(f"Wrote {len(records)} synthetic customers to {args.output}")


if __name__ == "__main__":
    main()
