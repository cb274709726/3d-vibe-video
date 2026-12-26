#!/usr/bin/env python3
"""Validate narration-driven frame boundaries in a director-table JSON."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

def check(doc):
    fps = Fraction(str(doc["fps"]))
    if fps <= 0:
        raise ValueError("fps must be positive")
    clock, prior = Fraction(0), 0
    seen = set()
    errors = []
    for shot in doc["shots"]:
        name = shot["id"]
        if name in seen: errors.append(f"duplicate shot {name}")
        seen.add(name)
        dur = Fraction(str(shot["duration_seconds"]))
        if dur <= 0: errors.append(f"{name}: duration must be positive")
        clock += dur
        end = round(clock*fps)
        if shot["start_frame"] != prior or shot["end_frame"] != end:
            errors.append(f"{name}: expected [{prior}, {end}), got [{shot['start_frame']}, {shot['end_frame']})")
        if end <= prior: errors.append(f"{name}: not enough duration for a frame")
        prior = end
    if not seen: errors.append("No shots")
    return {"shots": len(seen), "fps": str(fps), "seconds": float(clock), "frames": prior, "valid": not errors, "errors": errors}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("timeline", type=Path)
    a=ap.parse_args()
    result=check(json.loads(a.timeline.read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["valid"] else 1)

if __name__=="__main__": main()
