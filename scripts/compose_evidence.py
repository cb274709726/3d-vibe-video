#!/usr/bin/env python3
"""Compose reviewed, source-backed evidence PNGs over a clean narrated CFR master."""
import argparse, hashlib, json, subprocess as sp, tempfile
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image

ALLOWED={"news","filing","official_release","law","policy","research","original_chart","original_table","source_document"}

def run(program,*args,capture=False):
    proc=sp.run([str(program),*map(str,args)],check=True,capture_output=capture)
    return proc.stdout if capture else None

def probe(path,ffprobe):
    return json.loads(run(ffprobe,"-v","error","-show_streams","-show_format","-of","json",path,capture=True))

def audio_hash(path,ffmpeg):
    return run(ffmpeg,"-v","error","-nostdin","-i",path,"-map","0:a:0","-c:a","copy","-f","hash","-hash","sha256","-",capture=True).decode().strip()

def sec(n,fps):return f"{n/fps:.9f}"

def validate(master,manifest,ffprobe):
    info=probe(master,ffprobe);v=next((x for x in info["streams"] if x["codec_type"]=="video"),None)
    a=next((x for x in info["streams"] if x["codec_type"]=="audio"),None)
    if not v or not a:raise ValueError("Clean master must contain video and approved audio")
    if v["codec_name"]!="h264" or a["codec_name"]!="aac":raise ValueError("Use a checked H.264/AAC master")
    obj=json.loads(manifest.read_text(encoding="utf-8-sig"))
    fps=obj["fps"]
    if type(fps) is not int or fps<1 or fps>120:raise ValueError("fps must be an integer matching the master")
    if Fraction(v["avg_frame_rate"])!=fps or Fraction(v["r_frame_rate"])!=fps:raise ValueError("Master frame rate mismatch")
    n=int(v.get("nb_frames",0));w,h=v["width"],v["height"]
    if not n or w*9!=h*16:raise ValueError("Expected measured frame count and 16:9 master")
    if abs(float(v["duration"])-n/fps)>1/fps:raise ValueError("Master duration mismatch")
    result=[];ids=set()
    for row in obj["entries"]:
        for key in ("id","source_title","source_url","source_locator","claim","overlay"):
            if not isinstance(row.get(key),str) or not row[key].strip():raise ValueError(f"Missing {key} in evidence entry")
        if row["id"] in ids:raise ValueError("Duplicate evidence id")
        ids.add(row["id"])
        if row.get("kind") not in ALLOWED:raise ValueError(f"Not an evidence type: {row.get('kind')}")
        url=urlparse(row["source_url"])
        if url.scheme not in {"http","https"} or not url.netloc:raise ValueError("Use the original public source URL; no invented domains")
        start,end=row.get("start_frame"),row.get("end_frame")
        if type(start) is not int or type(end) is not int or not 0<=start<end<=n:raise ValueError(f"Invalid frame window: {row['id']}")
        f=(manifest.parent/row["overlay"]).resolve()
        with Image.open(f) as im:
            if im.format!="PNG" or im.mode!="RGBA" or im.size!=(w,h):raise ValueError(f"Expected full-canvas RGBA PNG: {f.name}")
            alpha=im.getchannel("A")
            if alpha.getbbox() is None:raise ValueError("Empty evidence overlay")
        result.append(dict(row,overlay_path=f))
    result.sort(key=lambda x:x["start_frame"])
    if not result:raise ValueError("No evidence entries")
    if any(x["end_frame"]>y["start_frame"] for x,y in zip(result,result[1:])):raise ValueError("Evidence windows overlap")
    return result,fps,n,w,h,info

def build_concat(entries,p,fps,n,w,h,fade_frames):
    blank=p/"blank.png";Image.new("RGBA",(w,h)).save(blank)
    seq=[];cursor=0
    def add(path,count):
        if count>0:seq.append((path.name,count))
    for i,x in enumerate(entries):
        start,end=x["start_frame"],x["end_frame"];add(blank,start-cursor)
        im=Image.open(x["overlay_path"]).convert("RGBA");alpha=im.getchannel("A")
        frame=p/f"entry_{i:05d}.png";im.save(frame)
        fade=min(fade_frames,(end-start-1)//2);steps=[]
        for j in range(1,fade+1):
            f=p/f"entry_{i:05d}_fade_{j:02d}.png";over=im.copy()
            over.putalpha(alpha.point(lambda value,j=j:round(value*j/(fade+1))))
            over.save(f);steps.append(f)
        for f in steps:add(f,1)
        add(frame,end-start-2*fade)
        for f in reversed(steps):add(f,1)
        cursor=end
    add(blank,n-cursor)
    if sum(c for _,c in seq)!=n:raise ValueError("Frame allocation mismatch")
    lines=["ffconcat version 1.0"]
    for fn,count in seq:lines.extend([f"file '{fn}'",f"option framerate {fps}",f"duration {sec(count,fps)}"])
    lines.extend([f"file '{seq[-1][0]}'",f"option framerate {fps}"])
    path=p/"evidence.ffconcat";path.write_text("\n".join(lines)+"\n",encoding="utf8");return path

def write_index(entries,index,fps):
    def ts(fr):
        s=fr/fps;return f"{int(s//60):02d}:{s%60:05.2f}"
    lines=["# Evidence source index","", "Narrative shots are illustrative; these entries are original evidence excerpts, not decorative photos.",""]
    for x in entries:
        lines.append(f"- {ts(x['start_frame'])}–{ts(x['end_frame'])} | {x['kind']} | {x['claim']} | {x['source_title']} | {x['source_locator']} | {x['source_url']}")
    index.write_text("\n".join(lines)+"\n",encoding="utf8")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("master",type=Path);ap.add_argument("manifest",type=Path);ap.add_argument("output",type=Path)
    ap.add_argument("--ffmpeg",default="ffmpeg");ap.add_argument("--ffprobe",default="ffprobe")
    ap.add_argument("--qa-dir",type=Path);ap.add_argument("--fade-frames",type=int,default=4)
    ap.add_argument("--dry-run",action="store_true");a=ap.parse_args()
    master,man,out=[x.resolve() for x in (a.master,a.manifest,a.output)]
    if out in (master,man) or (not a.dry_run and out.exists()):raise ValueError("Refuse to overwrite an input or existing output")
    if not 0<=a.fade_frames<=24:raise ValueError("fade-frames must be 0–24")
    entries,fps,n,w,h,original=validate(master,man,a.ffprobe)
    total=sum(x["end_frame"]-x["start_frame"] for x in entries)
    result={"entries":len(entries),"frames":n,"fps":fps,"resolution":[w,h],"evidence_seconds":total/fps,"evidence_coverage":total/n}
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    if a.dry_run:return
    out.parent.mkdir(parents=True,exist_ok=True)
    index=out.with_suffix(".sources.md");receipt=out.with_suffix(".verified.json")
    if index.exists() or receipt.exists():raise ValueError("Refuse to overwrite existing delivery metadata")
    oldhash=audio_hash(master,a.ffmpeg)
    with tempfile.TemporaryDirectory(prefix="evidence-",dir=out.parent) as tmp:
        p=Path(tmp);concat=build_concat(entries,p,fps,n,w,h,a.fade_frames);temp=p/"render.mp4"
        run(a.ffmpeg,"-hide_banner","-loglevel","error","-nostdin","-y","-i",master,"-f","concat","-safe","0","-i",concat,
            "-filter_complex_threads","3","-filter_complex",f"[1:v]fps={fps},format=rgba,setpts=N/({fps}*TB)[e];[0:v][e]overlay=repeatlast=0:eof_action=pass[v]",
            "-map","[v]","-map","0:a:0","-c:a","copy","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-frames:v",n,"-movflags","+faststart",temp)
        m=probe(temp,a.ffprobe);v=next(s for s in m["streams"] if s["codec_type"]=="video")
        if int(v.get("nb_frames",0))!=n or Fraction(v["avg_frame_rate"])!=fps or [v["width"],v["height"]]!=[w,h]:raise ValueError("Rendered video frame metadata mismatch")
        if abs(float(m["format"]["duration"])-float(original["format"]["duration"]))>1/fps+.001:raise ValueError("Output duration changed")
        if audio_hash(temp,a.ffmpeg)!=oldhash:raise ValueError("Audio payload changed")
        run(a.ffmpeg,"-v","error","-xerror","-nostdin","-i",temp,"-f","null","-")
        temp.replace(out)
    if a.qa_dir:
        qa=a.qa_dir.resolve();qa.mkdir(parents=True,exist_ok=True)
        for i,x in enumerate(entries):
            mid=(x["start_frame"]+x["end_frame"])//2
            file=qa/f"{i+1:04d}_frame_{mid}.jpg"
            if file.exists():raise ValueError(f"QA file already exists: {file.name}")
            run(a.ffmpeg,"-hide_banner","-loglevel","error","-nostdin","-ss",sec(mid,fps),"-i",out,"-frames:v","1","-q:v","3",file)
    write_index(entries,index,fps)
    result.update(audio_payload_matches=True,full_decode_passed=True,visual_review_required=True)
    receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print("Verified encoded output, source index and audio payload. Review actual frames before delivery.",flush=True)
if __name__=="__main__":main()

