#!/usr/bin/env python3
"""Validate CFR video frame count, packet PTS/DTS, duration and optional audio payload."""
import argparse, json, subprocess as sp
from fractions import Fraction
from pathlib import Path

def probe(path, args):
    return json.loads(sp.check_output(["ffprobe","-v","error",*args,"-of","json",str(path)]))

def audio_hash(path):
    return sp.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a:0","-c:a","copy","-f","hash","-hash","sha256","-"], text=True).strip()

def verify(path, fps, duration, decode=False, reference=None, no_audio=False):
    data=probe(path,["-show_streams","-show_format"])
    errs=[]
    v=next((s for s in data["streams"] if s["codec_type"]=="video"),None)
    a=next((s for s in data["streams"] if s["codec_type"]=="audio"),None)
    if v is None:
        return {"valid": False,"errors":["Required video stream absent"]}
    if no_audio and reference:
        return {"valid": False,"errors":["Audio reference conflicts with video-only output"]}
    if no_audio and a is not None:
        return {"valid": False,"errors":["Expected video-only output, found audio"]}
    if not no_audio and a is None:
        return {"valid": False,"errors":["Required audio stream absent"]}
    frames=round(fps*duration)
    if Fraction(v.get("avg_frame_rate","0/1"))!=fps: errs.append("Average frame rate mismatch")
    if int(v.get("nb_frames",0)) != frames: errs.append("Header frame count mismatch")
    if abs(Fraction(data["format"]["duration"])-duration)>Fraction(1,1000): errs.append("Container duration mismatch")
    if abs(Fraction(v.get("duration","0"))-duration)>Fraction(1,1000): errs.append("Video duration mismatch")
    if a is not None and abs(Fraction(a.get("duration","0"))-duration)>Fraction(1,1000): errs.append("Audio duration mismatch")
    if any(abs(Fraction(s.get("start_time","0")))>Fraction(1,1000) for s in [v,a] if s is not None): errs.append("Stream starts offset")
    if v["width"]*9!=v["height"]*16: errs.append("Not 16:9")
    if v["codec_name"]!="h264": errs.append("Expected H.264 video")
    if a is not None and a["codec_name"]!="aac": errs.append("Expected AAC audio")
    packets=probe(path,["-select_streams","v:0","-show_packets","-show_entries","packet=pts,dts"])["packets"]
    p=sorted(int(x["pts"]) for x in packets if "pts" in x)
    d=[int(x["dts"]) for x in packets if "dts" in x]
    timebase=Fraction(v["time_base"])
    # Allow 1 stream timebase tick of rounding for nominal fractional frame rates.
    if len(p)!=frames or len(set(p))!=len(p) or any(abs(Fraction(x)*timebase - Fraction(i)/fps)>timebase for i,x in enumerate(p)):
        errs.append("Presentation timestamp grid has missing, duplicate or irregular frames")
    if len(d)!=frames or any(b<=a for a,b in zip(d,d[1:])): errs.append("DTS not strictly monotonic")
    matches=None
    if reference:
        matches=audio_hash(path)==audio_hash(reference)
        if not matches: errs.append("Audio payload differs from reference")
    decoded=None
    if decode:
        proc=sp.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],capture_output=True,text=True)
        decoded=proc.returncode==0 and "non monotonically increasing" not in proc.stderr
        if not decoded: errs.append("Full decode failed or reported timestamp errors")
        actual=probe(path,["-select_streams","v:0","-count_frames","-show_entries","stream=nb_read_frames"])["streams"][0]
        if int(actual.get("nb_read_frames",0))!=frames: errs.append("Decoded frame count mismatch")
    return {"valid":not errs,"errors":errs,"resolution":[v["width"],v["height"]],"frames":frames,"fps":str(fps),"duration_seconds":float(duration),"audio_matches_reference":matches,"full_decode_passed":decoded}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--fps", default="24")
    p.add_argument("--duration", required=True)
    p.add_argument("--decode", action="store_true")
    audio = p.add_mutually_exclusive_group()
    audio.add_argument("--audio-reference",type=Path)
    audio.add_argument("--no-audio", action="store_true", help="Require a video-only file with no audio stream")
    a=p.parse_args();r=verify(a.video,Fraction(a.fps),Fraction(a.duration),a.decode,a.audio_reference,no_audio=a.no_audio)
    print(json.dumps(r,indent=2));raise SystemExit(0 if r["valid"] else 1)
if __name__=="__main__":main()
