#!/usr/bin/env python3
"""Compare two Cloudflare backup directories for audit diffs."""

from __future__ import annotations

import argparse
import fnmatch
import json
import sys
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def should_ignore(rel: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, pattern) for pattern in patterns)


def collect_files(root: Path, patterns: list[str]) -> dict[str, Path]:
    files: dict[str, Path] = {}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if should_ignore(rel, patterns):
            continue
        files[rel] = path
    return files


def normalize(value: Any) -> Any:
    """Sort lists of dicts by id/name when present for stable compares."""
    if isinstance(value, dict):
        return {key: normalize(val) for key, val in value.items()}
    if isinstance(value, list):
        normalized = [normalize(item) for item in value]
        if normalized and all(isinstance(item, dict) for item in normalized):
            def sort_key(item: dict[str, Any]) -> tuple:
                return (
                    str(item.get("id", "")),
                    str(item.get("name", "")),
                    str(item.get("type", "")),
                    json.dumps(item, sort_keys=True),
                )

            return sorted(normalized, key=sort_key)
        return normalized
    return value


def deep_diff(left: Any, right: Any, path: str = "$") -> list[dict[str, Any]]:
    changes: list[dict[str, Any]] = []
    if type(left) is not type(right):
        changes.append(
            {
                "path": path,
                "change": "type",
                "baseline": type(left).__name__,
                "candidate": type(right).__name__,
            }
        )
        return changes

    if isinstance(left, dict):
        keys = sorted(set(left) | set(right))
        for key in keys:
            child = f"{path}.{key}"
            if key not in left:
                changes.append({"path": child, "change": "added", "candidate": right[key]})
            elif key not in right:
                changes.append({"path": child, "change": "removed", "baseline": left[key]})
            else:
                changes.extend(deep_diff(left[key], right[key], child))
        return changes

    if isinstance(left, list):
        if left == right:
            return changes
        # Prefer id-based set compare when possible.
        if left and right and all(isinstance(i, dict) and "id" in i for i in left + right):
            left_map = {item["id"]: item for item in left}
            right_map = {item["id"]: item for item in right}
            for key in sorted(set(left_map) | set(right_map)):
                child = f"{path}[id={key}]"
                if key not in left_map:
                    changes.append({"path": child, "change": "added", "candidate": right_map[key]})
                elif key not in right_map:
                    changes.append({"path": child, "change": "removed", "baseline": left_map[key]})
                else:
                    changes.extend(deep_diff(left_map[key], right_map[key], child))
            return changes
        max_len = max(len(left), len(right))
        for idx in range(max_len):
            child = f"{path}[{idx}]"
            if idx >= len(left):
                changes.append({"path": child, "change": "added", "candidate": right[idx]})
            elif idx >= len(right):
                changes.append({"path": child, "change": "removed", "baseline": left[idx]})
            else:
                changes.extend(deep_diff(left[idx], right[idx], child))
        return changes

    if left != right:
        changes.append({"path": path, "change": "modified", "baseline": left, "candidate": right})
    return changes


def compare_file(baseline: Path, candidate: Path) -> list[dict[str, Any]]:
    if baseline.suffix.lower() == ".json" and candidate.suffix.lower() == ".json":
        left = normalize(load_json(baseline))
        right = normalize(load_json(candidate))
        return deep_diff(left, right)
    left_text = baseline.read_text(encoding="utf-8", errors="replace")
    right_text = candidate.read_text(encoding="utf-8", errors="replace")
    if left_text != right_text:
        return [
            {
                "path": "$",
                "change": "modified",
                "baseline_sha_hint": abs(hash(left_text)) % (10**8),
                "candidate_sha_hint": abs(hash(right_text)) % (10**8),
                "note": "non-json content differs",
            }
        ]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--ignore", default="")
    args = parser.parse_args()

    baseline_root = Path(args.baseline).resolve()
    candidate_root = Path(args.candidate).resolve()
    ignore = [part.strip() for part in args.ignore.split(",") if part.strip()]

    baseline_files = collect_files(baseline_root, ignore)
    candidate_files = collect_files(candidate_root, ignore)

    only_baseline = sorted(set(baseline_files) - set(candidate_files))
    only_candidate = sorted(set(candidate_files) - set(baseline_files))
    shared = sorted(set(baseline_files) & set(candidate_files))

    file_changes: list[dict[str, Any]] = []
    for rel in shared:
        diffs = compare_file(baseline_files[rel], candidate_files[rel])
        if diffs:
            file_changes.append({"file": rel, "changes": diffs})

    report = {
        "baseline": str(baseline_root),
        "candidate": str(candidate_root),
        "summary": {
            "files_only_in_baseline": len(only_baseline),
            "files_only_in_candidate": len(only_candidate),
            "files_with_content_changes": len(file_changes),
            "total_change_events": sum(len(item["changes"]) for item in file_changes),
        },
        "only_in_baseline": only_baseline,
        "only_in_candidate": only_candidate,
        "content_changes": file_changes,
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    summary = report["summary"]
    print(
        "Compare complete: "
        f"only_baseline={summary['files_only_in_baseline']} "
        f"only_candidate={summary['files_only_in_candidate']} "
        f"changed_files={summary['files_with_content_changes']} "
        f"change_events={summary['total_change_events']} "
        f"report={output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
