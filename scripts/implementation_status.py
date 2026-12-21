#!/usr/bin/env python3
"""Report Status of Implementation (SoI) from SDD Section 6.

Parses the Status column of the SRS Traceability Matrix tables in
SDD-Keylime-Monitoring-Tool.md and the active-requirement inventory in
SRS-Keylime-Monitoring-Tool.md, then enumerates requirements by status
per category (FR/NFR/SR) and overall.

Percentages:
  * covered  -- denominator is only requirements that have a §6 row
  * full     -- denominator is every active SRS requirement; a
                requirement without a §6 row counts as Not implemented

Weighted score: Implemented = 1.0, Partial = --partial-weight (default
0.5), Not implemented = 0. Removed rows are excluded from denominators.

Exit code is non-zero if a §6 row has a missing/unknown status or a
duplicate requirement ID.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

VOCAB = ("Implemented", "Partial", "Not implemented", "Removed")
CATEGORIES = ("FR", "NFR", "SR")

ROW_RE = re.compile(
    r"^\| (?:~~)?((?:FR|NFR|SR)-\d+)(?:~~)? \|.*\| ([^|]+) \|$"
)
HEADING_RE = re.compile(r"^### ((?:FR|NFR|SR)-\d+): (.+)$", re.MULTILINE)


def active_ids(srs_text: str) -> dict[str, list[str]]:
    """Active SRS requirement IDs per category (removed/unused excluded)."""
    out: dict[str, list[str]] = {c: [] for c in CATEGORIES}
    for m in HEADING_RE.finditer(srs_text):
        rid, title = m.group(1), m.group(2)
        if "~~" in m.group(0) or "(Removed)" in title or "(Unused)" in title:
            continue
        out[rid.split("-")[0]].append(rid)
    return out


def sdd_section6_rows(sdd_text: str) -> tuple[dict[str, str], list[str]]:
    """Return {req_id: status} for §6 rows and a list of problems."""
    marker = "## 6. SRS Traceability Matrix"
    idx = sdd_text.find(marker)
    if idx < 0:
        return {}, [f"SDD Section 6 heading not found: {marker!r}"]
    problems: list[str] = []
    rows: dict[str, str] = {}
    for lineno, line in enumerate(sdd_text[idx:].splitlines(), 1):
        m = ROW_RE.match(line)
        if not m:
            continue
        rid, status = m.group(1), m.group(2).strip()
        if rid in rows:
            problems.append(f"duplicate §6 row for {rid} (near §6 line {lineno})")
            continue
        if status not in VOCAB:
            problems.append(
                f"{rid}: unknown/missing Status {status!r} "
                f"(expected one of {', '.join(VOCAB)}) near §6 line {lineno}"
            )
            continue
        rows[rid] = status
    return rows, problems


def summarise(ids: list[str], rows: dict[str, str], weight: float) -> dict:
    """Summarise statuses for one category (or overall) into counts and percentages."""
    counts = Counter(rows.get(rid, "Not implemented") for rid in ids)
    removed = counts.get("Removed", 0)
    denom_covered = len([r for r in ids if r in rows and rows[r] != "Removed"])
    denom_full = len(ids) - removed
    score = (
        counts.get("Implemented", 0) * 1.0
        + counts.get("Partial", 0) * weight
    )

    def pct(num: float, den: int) -> float:
        """Return num as a percentage of den (0.0 when den is zero)."""
        return round(100.0 * num / den, 1) if den else 0.0

    return {
        "active": len(ids),
        "covered": denom_covered,
        "uncovered": sum(1 for r in ids if r not in rows),
        "implemented": counts.get("Implemented", 0),
        "partial": counts.get("Partial", 0),
        "not_implemented": counts.get("Not implemented", 0),
        "removed": removed,
        "weighted_covered_pct": pct(score, denom_covered),
        "implemented_covered_pct": pct(counts.get("Implemented", 0), denom_covered),
        "weighted_full_pct": pct(score, denom_full),
        "implemented_full_pct": pct(counts.get("Implemented", 0), denom_full),
    }


def main() -> int:
    """Parse the SDD/SRS documents and print (or emit as JSON) the SoI summary."""
    repo_root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--sdd", type=Path, default=repo_root / "SDD-Keylime-Monitoring-Tool.md",
        help="path to SDD document (default: %(default)s)",
    )
    ap.add_argument(
        "--srs", type=Path, default=repo_root / "SRS-Keylime-Monitoring-Tool.md",
        help="path to SRS document (default: %(default)s)",
    )
    ap.add_argument(
        "--partial-weight", type=float, default=0.5,
        help="score credited to Partial rows, 0..1 (default: %(default)s)",
    )
    ap.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = ap.parse_args()
    if not 0.0 <= args.partial_weight <= 1.0:
        ap.error("--partial-weight must be between 0 and 1")

    rows, problems = sdd_section6_rows(args.sdd.read_text(encoding="utf-8"))
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 2

    active = active_ids(args.srs.read_text(encoding="utf-8"))
    cats = {c: summarise(active[c], rows, args.partial_weight) for c in CATEGORIES}
    all_ids = [rid for c in CATEGORIES for rid in active[c]]
    overall = summarise(all_ids, rows, args.partial_weight)
    uncovered = [rid for rid in all_ids if rid not in rows]

    if args.json:
        print(json.dumps(
            {
                "partial_weight": args.partial_weight,
                "categories": cats,
                "overall": overall,
                "uncovered_ids": uncovered,
            },
            indent=2,
        ))
        return 0

    print("Status of Implementation (SDD §6 Status column)")
    print(f"Partial weight: {args.partial_weight} "
          "(Implemented=1.0, Not implemented=0, Removed excluded)")
    print()
    hdr = (
        f"{'Category':<10} {'Active':>7} {'Covered':>8} {'Implemented':>12} "
        f"{'Partial':>8} {'NotImpl':>8} {'Removed':>8}  {'WtdCovered%':>12} {'WtdFull%':>10}"
    )
    print(hdr)
    print("-" * len(hdr))
    for name, s in [*cats.items(), ("Overall", overall)]:
        print(
            f"{name:<10} {s['active']:>7} {s['covered']:>8} {s['implemented']:>12} "
            f"{s['partial']:>8} {s['not_implemented']:>8} {s['removed']:>8}  "
            f"{s['weighted_covered_pct']:>11.1f}% {s['weighted_full_pct']:>9.1f}%"
        )
    print()
    print(f"Overall weighted SoI (covered rows only): {overall['weighted_covered_pct']:.1f}%")
    print(f"Overall weighted SoI (full SRS inventory): {overall['weighted_full_pct']:.1f}%")
    print(
        f"Implemented-only: {overall['implemented_covered_pct']:.1f}% covered, "
        f"{overall['implemented_full_pct']:.1f}% full SRS"
    )
    print(f"Requirements without a §6 row ({len(uncovered)}): {', '.join(uncovered) or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
