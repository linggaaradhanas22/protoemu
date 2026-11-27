"""Compare extracted timing and physical-check metrics, not pre-route estimates."""

import argparse
import json
from pathlib import Path


def compare(baseline, candidate):
    old, new = (json.loads(path.read_text()) for path in (baseline, candidate))
    corner_metrics = (
        "timing__setup__ws", "timing__hold__ws",
        "timing__setup_vio__count", "timing__hold_vio__count",
        "design__max_fanout_violation__count", "design__max_cap_violation__count",
    )
    suffix = "__corner:"
    corners = {
        key.split(suffix)[1] for key in old if key.startswith(corner_metrics[0] + suffix)
    }
    candidate_corners = {
        key.split(suffix)[1] for key in new if key.startswith(corner_metrics[0] + suffix)
    }
    if not corners or corners != candidate_corners:
        raise ValueError(f"Mismatched timing corners: {corners} vs {candidate_corners}")

    for corner in sorted(corners):
        print(corner)
        for metric in corner_metrics:
            key = metric + suffix + corner
            print(f"  {metric}: {old[key]:.9g} -> {new[key]:.9g}")

    for key in sorted(old.keys() | new.keys()):
        if key in ("design__die__area", "design__instance__count__class:buffer", "route__drc_errors") or key.startswith((
            "magic__drc", "klayout__drc", "design__lvs", "antenna__",
        )):
            print(f"{key}: {old.get(key, 'not reported')} -> {new.get(key, 'not reported')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    compare(args.baseline, args.candidate)
