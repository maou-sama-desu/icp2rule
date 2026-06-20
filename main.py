import json
import os
import re
from collections import defaultdict
from pathlib import Path

RAW_DIR = Path(__file__).parent / "raw_icp_result"
OUTPUT_DIR = Path(__file__).parent / "raw_domain_list"


def extract_suffix(service_licence: str) -> int:
    """Extract the numeric suffix from a serviceLicence string."""
    parts = service_licence.rsplit("-", 1)
    if len(parts) == 2 and parts[1].isdigit():
        return int(parts[1])
    match = re.search(r"(\d+)$", service_licence)
    if match:
        return int(match.group(1))
    return 0


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_files = sorted(RAW_DIR.glob("*.json"))
    if not json_files:
        print("No JSON files found in raw_icp_result/")
        return

    # Group all records by unitName, deduplicating by (serviceLicence, domain)
    groups: dict[str, set[tuple[str, str]]] = defaultdict(set)

    for fp in json_files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)

        for batch in data.get("result", []):
            for item in batch:
                domain = item.get("domain")
                licence = item.get("serviceLicence", "")
                unit_name = item.get("unitName", "")
                if domain and unit_name:
                    groups[unit_name].add((licence, domain))

    if not groups:
        print("No records found.")
        return

    # Sort each group and write output
    for unit_name, items in groups.items():
        sorted_items = sorted(items, key=lambda x: (extract_suffix(x[0]), x[1]))
        output_path = OUTPUT_DIR / f"{unit_name}.list"
        with open(output_path, "w", encoding="utf-8") as f:
            for licence, domain in sorted_items:
                f.write(f"{licence} {domain}\n")
        print(f"  [OK] {unit_name}.list ({len(sorted_items)} domains)")

    print(f"Done. {len(groups)} file(s) written.")


if __name__ == "__main__":
    main()
