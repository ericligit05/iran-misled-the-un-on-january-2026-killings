"""Check the aggregate arithmetic offline, or compare against matching source editions."""

from pathlib import Path
import argparse
import json
import compare
import screen


def check(record):
    a, b = record["primary"], record["screen"]
    for version in ("first", "revised"):
        compare.require(
            sum(a[version].values()) == 281,
            "Every child-list row must be classified once",
        )
    compare.require(
        a["numerical_age"] + a["category_only"] == a["revised"]["unique"] == b["n"],
        "Age count mismatch",
    )
    compare.require(
        a["same_parent_suffix"]
        <= a["unique_in_both"]
        <= min(a["first"]["unique"], b["n"]),
        "Edition count mismatch",
    )
    compare.require(
        b["adult"] + b["conflict_free"] == b["n"], "Conflicting record count mismatch"
    )
    compare.require(
        b["priority_numeric"]
        <= b["priority"]
        <= b["strict"]
        <= b["both_without_adult"]
        <= b["both"]
        <= min(b["area"], b["day"])
        <= b["hra"]
        <= b["second"]
        <= b["n"],
        "Cross-check nesting failed",
    )
    compare.require(
        b["hra_without_adult"] <= b["second_without_adult"] <= b["conflict_free"],
        "Conflicting record double count",
    )
    compare.require(
        b["revision"]["lost_names"] == a["only_first"], "Lost-name totals differ"
    )
    compare.require(
        a["first"]["none"] - a["only_revised"]
        == a["revised"]["none"] - a["only_first"],
        "Absent-name totals differ",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path)
    args = parser.parse_args()
    record = json.loads(
        Path(__file__).with_name("aggregate.json").read_text(encoding="utf8")
    )
    check(record)
    print("Aggregate arithmetic passed")
    if args.inputs:
        compare.require(
            compare.reproduce(args.inputs) == record["primary"],
            "Primary comparison changed",
        )
        compare.require(
            screen.reproduce(args.inputs) == record["screen"],
            "Additional checks changed",
        )
        print("Source comparison passed")
