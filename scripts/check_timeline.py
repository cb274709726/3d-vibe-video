#!/usr/bin/env python3
"""Validate shot boundaries and optional rhythm cues in a director-table JSON."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

def check_rhythm(cues, total, required):
    """Check authored cues, not the perceived effect of rendered video or audio."""
    if not isinstance(cues, list):
        return ["rhythm_cues must be an array"]
    if required and not cues:
        return ["Expected at least one timed rhythm cue"]
    errors = []
    fields = ("anchor", "motion", "cuts", "camera", "voice", "sound", "impact", "continues")
    keys = ("hold_start", "release", "impact", "recover")
    for index, cue in enumerate(cues):
        name = f"rhythm_cues[{index}]"
        if not isinstance(cue, dict):
            errors.append(f"{name}: expected an object")
            continue
        for field in fields:
            if not isinstance(cue.get(field), str) or not cue[field].strip():
                errors.append(f"{name}: missing or blank {field}")
        layers = cue.get("pause_layers")
        if (not isinstance(layers, list) or not layers or
                any(x not in ("action", "sound", "cut") for x in layers) or
                len(set(layers)) != len(layers)):
            errors.append(f"{name}: select unique pause_layers from action, sound, cut")
        timing = cue.get("timing")
        if timing is None and not required:
            continue  # A phrase-based draft need not invent timecodes.
        if not isinstance(timing, dict) or any(type(timing.get(k)) is not int for k in keys):
            errors.append(f"{name}: timing needs integer hold_start, release, impact, recover")
            continue
        start, release, impact, end = (timing[k] for k in keys)
        if not 0 <= start < release < end <= total:
            errors.append(f"{name}: expected 0 <= hold_start < release < recover <= {total}")
        if not start <= impact < end:
            errors.append(f"{name}: impact outside [hold_start, recover)")
    return errors


def check(doc, require_rhythm=False):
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
    errors.extend(check_rhythm(doc.get("rhythm_cues", []), prior, require_rhythm))
    return {"shots": len(seen), "fps": str(fps), "seconds": float(clock), "frames": prior, "valid": not errors, "errors": errors}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("timeline", type=Path)
    ap.add_argument("--require-rhythm", action="store_true",
                    help="Require at least one cue and timing for every cue on a locked timeline")
    a=ap.parse_args()
    result=check(json.loads(a.timeline.read_text(encoding="utf-8-sig")), require_rhythm=a.require_rhythm)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["valid"] else 1)

if __name__=="__main__": main()
