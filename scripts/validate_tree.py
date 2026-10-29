"""Checks that the metric tree adds up and the issue tree is MECE.

    python scripts/validate_tree.py

Uses only the Python standard library.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


months = {row["month"]: {k: int(v) for k, v in row.items() if k != "month"} for row in read("otd_monthly.csv")}
stages = read("late_orders_by_first_stage.csv")
failures = []


def check(condition, message):
    print(("PASS  " if condition else "FAIL  ") + message)
    if not condition:
        failures.append(message)


for month, m in months.items():
    check(m["on_time"] + m["late"] == m["orders_due"], f"{month}: on time + late = orders due")
    print(f"      {month} OTD = {m['on_time'] / m['orders_due']:.1%}")

july, august = months["July"], months["August"]
otd_change = (august["on_time"] / august["orders_due"] - july["on_time"] / july["orders_due"]) * 100
check(round(otd_change, 6) == -12, "OTD fell by 12 percentage points")
check(august["late"] - july["late"] == 120, "late orders rose by 120")

stage_total = sum(int(s["late_orders"]) for s in stages)
check(stage_total == august["late"], f"collectively exhaustive: branches sum to {stage_total} = August late orders")
names = [s["first_delayed_stage"] for s in stages]
check(len(names) == len(set(names)), "mutually exclusive: each first-delayed stage appears once")

hypotheses = [h for s in stages for h in s["hypotheses"].split(";")]
check(len(hypotheses) == len(set(hypotheses)), "each hypothesis belongs to exactly one branch")

top_two = sum(int(s["late_orders"]) for s in stages if s["first_delayed_stage"] in ("Production", "Procurement / receiving"))
print(f"      production + procurement = {top_two} of {stage_total} late orders ({top_two / stage_total:.0%})")

raise SystemExit(1 if failures else 0)
