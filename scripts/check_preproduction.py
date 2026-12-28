#!/usr/bin/env python3
"""Fail-closed structural preflight for narrated 3D Vibe explainers.
No network or generation. Requires Python 3.9+. It checks explicit plans, coverage,
measured timing and reuse risks; real factual/audio/visual judgment remains manual.
"""
import argparse, copy, json, math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_asset_design import validate as validate_assets

KINDS={"statement","question","reveal","comparison","reversal","transition"}
CLAIMS={"fact","analysis","example","scenario"}
LAYERS={"action","sound","cut"}
RANGES={"thought":(.55,.9),"reveal":(.8,1.2),"reversal":(1.3,1.8)}
MODES={"cgi","h3","evidence","mixed"}
DIMS=("set","subject","action","angle","mode")
REUSES={"comparison","continuity","callback"}
def nonempty(x):
    return isinstance(x,str) and bool(x.strip())
def normal(x):
    return re.sub(r"[\W_\s]","",str(x),flags=re.UNICODE)
def num(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def seq(x):
    return isinstance(x,list) and bool(x)
def dictval(x):
    return x if isinstance(x,dict) else {}
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def validate(p,stage,demo=False,base=None):
    errors=[]; warnings=[]; repeats=[]
    def error(loc,msg): errors.append(f"{loc}: {msg}")
    def warn(loc,msg): warnings.append(f"{loc}: {msg}")
    def fields(obj,names,loc):
        for name in names:
            if not nonempty(obj.get(name)):error(loc+"."+name,"required nonempty string")
    def listed(obj,key,loc,required=False):
        v=obj.get(key)
        if not isinstance(v,list) or (required and not v):
            error(loc+"."+key,"required list"+(" (nonempty)" if required else ""));return []
        return v
    def unique(item,seen,loc):
        id=item.get("id")
        if not nonempty(id):error(loc+".id","required");return None
        if id in seen:error(loc+".id","duplicate "+id)
        seen.add(id);return id
    if not isinstance(p,dict):return {"stage":stage,"passed":False,"errors":["root: object required"],"warnings":[],"repeat_candidates":[]}
    if p.get("illustrative") and not demo:error("root","illustrative plan is not real production evidence; use --demo only for example")
    asset_result=validate_assets(p,"render" if stage=="render" else "outline",demo,base)
    errors.extend("five-layer: "+e for e in asset_result["errors"])
    if demo and not p.get("illustrative"):error("root","--demo only for an explicitly illustrative example")
    def reference(ref,loc):
        if demo or not nonempty(ref):return
        if ref.startswith("illustrative:"):
            error(loc,"illustrative reference cannot certify actual work");return
        if ref.startswith(("libfile_","libfile-","sediment://","https://chatgpt.com/library?file_id=")):
            return  # Authorized connected media must be opened and judged by the creator.
        if ref.startswith("sandbox:"):ref=ref.removeprefix("sandbox:")
        if "://" in ref:
            error(loc,"use a local sample or authorized connected Library reference, not an unverified external URL");return
        if base is not None:
            path=Path(ref)
            if not path.is_absolute():path=Path(base)/path
            if not path.is_file():error(loc,"local evidence file does not exist: "+ref)
    brief=dictval(p.get("brief"));fields(brief,("audience","goal","style","language"),"brief")
    target=brief.get("target_cps",4.8);dur=brief.get("target_seconds")
    if not num(dur) or dur<=0:error("brief.target_seconds","positive approximate target required")
    if not num(target) or target<=0:error("brief.target_cps","positive approved speech-rate reference required");target=4.8
    sids=set()
    for i,item in enumerate(listed(p,"sources","root")):
        x=dictval(item);l=f"sources[{i}]";unique(x,sids,l);fields(x,("title","locator","date"),l)
    def refs(o,loc,required=False):
        refs=listed(o,"source_ids",loc,required)
        for ref in refs:
            if not isinstance(ref,str) or ref not in sids:error(loc+".source_ids",f"unregistered source: {ref!r}")
        return refs
    outlines={}
    seen=set()
    for i,item in enumerate(listed(p,"outline","root",True)):
        x=dictval(item);l=f"outline[{i}]";id=unique(x,seen,l);fields(x,("chapter","intent","new_info","visual_idea","visual_family","visual_variant","delivery_intent","pause_intent"),l)
        if x.get("kind") not in KINDS:error(l+".kind","outline must anticipate statement/question/reveal/comparison/reversal/transition")
        for oldid,z in outlines.items():
            same_family=normal(x.get("visual_family","")).casefold()==normal(z.get("visual_family","")).casefold() and nonempty(x.get("visual_family"))
            same_idea=normal(x.get("visual_idea","")).casefold()==normal(z.get("visual_idea","")).casefold() and nonempty(x.get("visual_idea"))
            same_variant=normal(x.get("visual_variant","")).casefold()==normal(z.get("visual_variant","")).casefold()
            if (same_idea or (same_family and same_variant)) and not nonempty(x.get("reuse_reason")):error(l+".visual_idea",f"repeats outline {oldid}; design new visual meaning or explain necessary reuse before drafting")
        typ=x.get("claim_type")
        if typ not in CLAIMS:error(l+".claim_type",f"expected one of {sorted(CLAIMS)}")
        refs(x,l,typ=="fact")
        if id is not None:outlines[id]=x
    if stage=="outline":
        return {"stage":stage,"passed":not errors,"errors":errors,"warnings":warnings,"repeat_candidates":repeats,"outline_count":len(outlines)}
    beats=listed(p,"beats","root",True); seen=set();covered=set();text_all=[];previous=None;seq_shots=[];sfids=set();cursor=0
    fps=p.get("fps",24)
    if stage=="render" and (not isinstance(fps,int) or isinstance(fps,bool) or fps<=0):error("fps","positive integer frame rate required");fps=24
    def ratecheck(rate,reason,loc):
        if not num(rate) or rate<=0:error(loc,"positive measured/planned speech rate required");return
        if abs(rate-target)/target>.10:
            if not nonempty(reason):error(loc,f"deviation >10% from {target:g}; explain natural, purposeful exception or adjust before proceeding")
            else:warn(loc,f"approved exception requires listening/semantic confirmation ({rate:g} vs {target:g})")
        if abs(rate-target)/target>.22:warn(loc,"large deviation; prioritize actual speech and approved intent, not mechanical stretch")
    for i,item in enumerate(beats):
        b=dictval(item);l=f"beats[{i}]";id=unique(b,seen,l);oid=b.get("outline_id")
        if oid not in outlines:error(l+".outline_id","must refer to verified outline")
        else:covered.add(oid)
        t=b.get("text");fields(b,("text","outline_id"),l)
        if not nonempty(t):t=""
        text_all.append(t)
        kind=b.get("kind")
        if kind not in KINDS:error(l+".kind",f"expected {sorted(KINDS)}")
        delivery=dictval(b.get("delivery"));fields(delivery,("tone","stress"),l+".delivery");ratecheck(delivery.get("target_cps"),delivery.get("rate_reason"),l+".delivery.target_cps")
        qmarks=len(re.findall(r"[？?]",t))
        if qmarks>1:error(l+".text","split consecutive questions into separate semantic beats before TTS")
        if qmarks and kind!="question":error(l+".kind","a real question must have a question beat and its own delivery plan")
        if kind=="question":
            if not re.search(r"[？?]\s*$",t):error(l+".text","question beat must end with a complete question punctuation")
            fields(delivery,("question_ending","question_contour"),l+".delivery")
            if nonempty(delivery.get("question_ending")) and not normal(t).endswith(normal(delivery["question_ending"])):error(l+".delivery.question_ending","anchor must be actual question tail")
        pause=dictval(b.get("pause"));pk=pause.get("kind")
        if pk not in {"none",*RANGES}:error(l+".pause.kind","explicit none/thought/reveal/reversal required")
        if pk=="none":
            if not nonempty(pause.get("reason")):error(l+".pause.reason","record why ordinary continuous flow is appropriate")
            if pause.get("target_seconds",0)!=0:error(l+".pause.target_seconds","none must be 0")
        elif pk in RANGES:
            fields(pause,("after","continues","release","recover","reason"),l+".pause")
            anchor=pause.get("after")
            if nonempty(anchor):
                # Normalized anchor must correspond to a real phrase boundary.
                # Require end of beat or actual punctuation immediately following exact anchor.
                a=anchor.strip()
                if a not in t or not (re.search(r"[，。！？；：、,.?!;:]$",a) or re.search(re.escape(a)+r"(?:[，。！？；：、,.?!;:]|$)",t)):
                    if not t.endswith(a):error(l+".pause.after","must be actual text boundary at punctuation/end, not arbitrary mid-word")
            sec=pause.get("target_seconds");lo,hi=RANGES[pk]
            if not num(sec) or sec<=0:error(l+".pause.target_seconds","positive planned semantic gap required")
            elif not lo<=sec<=hi and not nonempty(pause.get("exception_reason")):error(l+".pause.target_seconds",f"outside reference {lo}–{hi}s; explain the story-specific exception or adjust")
            layers=listed(pause,"layers",l+".pause",True)
            if any(x not in LAYERS for x in layers):error(l+".pause.layers","action/sound/cut only; choose one or more")
            if pause.get("no_spoiler") is not True:error(l+".pause.no_spoiler","explicitly prohibit premature answer/reveal")
        if previous and previous.get("kind")=="question" and kind=="question":
            prev_pause=dictval(previous.get("pause"))
            if prev_pause.get("kind")=="none" and not nonempty(prev_pause.get("consecutive_question_reason")):error(l,"previous question has no thought gap; design one or record why tightly connected questions need no gap")
        previous=b
        chunks=listed(b,"caption_chunks",l,True)
        if not all(nonempty(x) for x in chunks):error(l+".caption_chunks","nonempty text chunks required")
        if normal("".join(str(x) for x in chunks))!=normal(t):error(l+".caption_chunks","planned caption text omits, duplicates or changes narration")
        for chunk in chunks:
            if isinstance(chunk,str) and len(normal(chunk))>22:warn(l+".caption_chunks","long caption; split into short mobile-readable semantic lines")
        if stage!="render":continue
        frames=b.get("frames")
        if not isinstance(frames,int) or isinstance(frames,bool) or frames<=0:error(l+".frames","positive exact frame count required");frames=0
        total=frames/fps
        voice=dictval(b.get("voice"));fields(voice,("audio_ref","measured_review"),l+".voice");reference(voice.get("audio_ref"),l+".voice.audio_ref")
        if voice.get("text_verified") is not True:error(l+".voice.text_verified","actual speech/keywords must be verified")
        a,e=voice.get("start"),voice.get("end")
        if not (num(a) and num(e) and 0<=a<e<=total+1/fps):error(l+".voice","measured local speech start/end must fit locked frame duration")
        ratecheck(voice.get("ordinary_cps"),voice.get("rate_reason"),l+".voice.ordinary_cps")
        if pk in RANGES:
            a0,e0=pause.get("observed_start"),pause.get("observed_end")
            if not (num(a0) and num(e0) and 0<=a0<e0<=total+1/fps):error(l+".pause","actual gap measured in local seconds required")
            elif num(pause.get("target_seconds")) and abs((e0-a0)-pause["target_seconds"])>.22 and not nonempty(pause.get("observed_exception_reason")):error(l+".pause","measured gap differs >0.22s; adjust before video render or justify with reviewed playback")
        caps=listed(b,"captions",l,True);ct=[];last=0
        for j,c in enumerate(caps):
            loc=f"{l}.captions[{j}]"
            if not (isinstance(c,list) and len(c)==3 and num(c[0]) and num(c[1]) and nonempty(c[2])):error(loc,"expected [local_start,local_end,text]");continue
            if not (0<=c[0]<c[1]<=total+1/fps and c[0]>=last-.001):error(loc,"caption time outside shot or overlaps/out of order")
            last=c[1];ct.append(c[2])
        if normal("".join(ct))!=normal(t):error(l+".captions","actual captions differ from narration (omission/duplication)")
        shots=listed(b,"visuals",l,True);end_frame=0
        for j,item2 in enumerate(shots):
            v=dictval(item2);loc=f"{l}.visuals[{j}]";sid=unique(v,sfids,loc)
            fields(v,("family","set","subject","action","angle","movement","new_info","continuity"),loc)
            if v.get("mode") not in MODES:error(loc+".mode","cgi/h3/evidence/mixed required")
            if v.get("subtitle_safe") is not True:error(loc+".subtitle_safe","must plan safe overlay/readability")
            st,en=v.get("start_frame"),v.get("end_frame")
            if not (isinstance(st,int) and not isinstance(st,bool) and isinstance(en,int) and not isinstance(en,bool) and st==end_frame and st<en<=frames):error(loc,"local frame intervals must be exact, continuous and within the beat")
            else:end_frame=en
            vr=refs(v,loc)
            if v.get("mode")=="evidence" or (v.get("mode")=="mixed" and v.get("evidence") is not None):
                ev=dictval(v.get("evidence"));fields(ev,("source_id","claim","crop_review"),loc+".evidence")
                if ev.get("source_id") not in sids or ev.get("source_id") not in vr:error(loc+".evidence.source_id","must be a registered, shot-linked original source")
            if v.get("generic_photo") is True:error(loc,"generic illustration photos must not pass as factual evidence; use actual narrative or real evidence")
            if sid is not None:seq_shots.append((sid,loc,dict(outlines.get(oid,{})),cursor+(st if isinstance(st,int) else 0),v))
        if end_frame!=frames:error(l+".visuals","shots must cover all beat frames, no gap or overflow")
        cursor+=frames
    if set(outlines)-covered:error("beats","outline beats missing: "+str(sorted(set(outlines)-covered)))
    if not nonempty(p.get("script_text")) or re.sub(r"\s+","",p["script_text"])!=re.sub(r"\s+","","".join(text_all)):error("script_text","canonical script must match every beat in sequence, including question/reveal punctuation")
    if stage=="render":
        # model supplies semantically meaningful families/dimensions; checks are risk flags, not image similarity.
        earlier={}
        for id,loc,outline,start,v in seq_shots:
            reuse=dictval(v.get("reuse"));prior=reuse.get("of");reuse_ok=False
            if reuse:
                fields(reuse,("of","kind","reason","new_state"),loc+".reuse")
                if prior not in earlier:error(loc+".reuse.of","must reference a real earlier shot")
                elif reuse.get("kind") not in REUSES:error(loc+".reuse.kind","comparison/continuity/callback only")
                else:reuse_ok=all(nonempty(reuse.get(k)) for k in ("reason","new_state"))
            for eid,(eoutline,estart,ev) in earlier.items():
                equal=lambda a,b:normal(a).casefold()==normal(b).casefold() and bool(normal(a))
                dims=[k for k in DIMS if not equal(v.get(k,""),ev.get(k,""))]
                family=equal(v.get("family",""),ev.get("family",""))
                nearby=outline.get("chapter")==eoutline.get("chapter") or start-estart<=60*fps
                exact=len(dims)==0
                risky=exact or (family and nearby and len(dims)<2) or (family and len(dims)<=1 and equal(v.get("action",""),ev.get("action","")))
                if risky:
                    accepted=reuse_ok and prior==eid
                    repeats.append({"shot":id,"prior":eid,"nearby":nearby,"same_family":family,"changed_dimensions":dims,"documented_reuse":accepted})
                    if not accepted:error(loc,f"visual repetition with {eid}: redesign at least two meaningful dimensions or document justified comparison/continuity/callback")
                elif family and nearby:warn(loc,f"same family as {eid}; compare actual design and motion, not file names/palette")
            earlier[id]=(outline,start,v)
        reviews=dictval(p.get("reviews"))
        required={"ordinary_voice","visual_variety","motion_sample"}
        if any(dictval(x).get("kind")=="question" for x in beats):required.add("question_voice")
        if any(dictval(x).get("kind") in ("reveal","reversal") for x in beats):required.add("impact_sample")
        if any(v.get("mode")=="evidence" or v.get("evidence") for *_,v in seq_shots):required.add("evidence_sample")
        for k in sorted(required):
            review=dictval(reviews.get(k));fields(review,("ref","observed"),"reviews."+k)
            if review.get("status")!="pass":error("reviews."+k,"actual reviewed sample/contact sheet must pass before bulk render")
            reference(review.get("ref"),"reviews."+k+".ref")
        wanted=brief.get("target_seconds")
        if num(wanted) and wanted>0 and abs(cursor/fps-wanted)>max(2,wanted*.15):warn("timeline","duration differs substantially from brief; check actual locked audio and user intent")
    return {"stage":stage,"passed":not errors,"errors":errors,"warnings":warnings,"repeat_candidates":repeats,"outline_count":len(outlines),"beat_count":len(beats),"shot_count":len(seq_shots),"planned_frames":cursor,"note":"Structural preflight only; actual factual, audio, visual and semantic judgments must be reviewed before generation and again at final delivery."}

def self_test():
    p=load(Path(__file__).resolve().parents[1]/"examples"/"preproduction-plan.json")
    for stage in ("outline","script","render"):
        r=validate(p,stage,True);assert r["passed"],r
    cases=[]
    def expect(stage,mutate,label):
        x=copy.deepcopy(p);mutate(x);r=validate(x,stage,True);assert not r["passed"],(label,r);cases.append(label)
    expect("outline",lambda x:x.pop("asset_design"),"missing hero-asset plan")
    expect("render",lambda x:x["asset_design"]["assets"][0]["layers"].pop("material"),"missing five-layer material design")
    expect("render",lambda x:x["beats"][0]["visuals"][0]["render_plan"].update(cgi_sampling="duplicate"),"false native CGI frames")
    expect("outline",lambda x:x["outline"][0].update(visual_idea=""),"missing visual idea before writing")
    expect("outline",lambda x:x["outline"][2].update(visual_family=x["outline"][0]["visual_family"],visual_idea=x["outline"][0]["visual_idea"],visual_variant=x["outline"][0]["visual_variant"]),"duplicate visual idea blocked before draft")
    expect("script",lambda x:x["beats"][0].update(caption_chunks=["重复","重复"]),"caption loss/duplicate")
    expect("script",lambda x:x["beats"][0]["delivery"].update(target_cps=2.5),"unexplained slow rate")
    expect("script",lambda x:x["beats"][1]["delivery"].update(question_contour=""),"missing question contour")
    expect("script",lambda x:x["beats"][1]["pause"].update(after="错误锚点"),"invalid semantic pause")
    expect("render",lambda x:x["reviews"]["motion_sample"].update(status="pending"),"failed sample blocks bulk render")
    expect("render",lambda x:x["beats"][2]["visuals"][0].update({k:v for k,v in x["beats"][0]["visuals"][0].items() if k not in ("id","start_frame","end_frame")}),"nonadjacent visual duplicate")
    expect("render",lambda x:x["beats"][0]["captions"].__setitem__(0,[0,1,"遗漏字幕"]),"actual caption mismatch")
    expect("render",lambda x:x["beats"][0]["voice"].update(text_verified=False),"unverified speech")
    expect("script",lambda x:x.update(script_text=x["script_text"].replace("？","。")),"canonical question punctuation mismatch")
    expect("outline",lambda x:x["outline"][0].update(claim_type="fact"),"fact missing verified source")
    # Intentional callback is possible; a repeat is not automatically a defect.
    callback=copy.deepcopy(p)
    old=callback["beats"][0]["visuals"][0];new=callback["beats"][2]["visuals"][0]
    new.update({k:v for k,v in old.items() if k not in ("id","start_frame","end_frame","asset_ids","render_plan")})
    new["reuse"]={"of":old["id"],"kind":"callback","reason":"reprise for explicit comparison","new_state":"same setup, newly resolved meaning at the ending"}
    assert validate(callback,"render",True)["passed"]
    assert not validate(p,"render",False)["passed"]
    return {"self_test":"PASS","positive_stages":3,"documented_callback":"PASS","negative_cases":cases+["illustrative example cannot certify real work"]}

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("plan",nargs="?",type=Path);arg.add_argument("--stage",choices=("outline","script","render"),default="render");arg.add_argument("--out",type=Path);arg.add_argument("--demo",action="store_true");arg.add_argument("--self-test",action="store_true");a=arg.parse_args()
    if a.self_test:out=self_test();rc=0
    elif a.plan:
        try:out=validate(load(a.plan),a.stage,a.demo,a.plan.resolve().parent);rc=0 if out["passed"] else 1
        except (OSError,ValueError,TypeError,KeyError) as e:out={"stage":a.stage,"passed":False,"errors":[str(e)]};rc=1
    else:arg.error("provide a plan or --self-test")
    payload=json.dumps(out,ensure_ascii=False,indent=2)
    if a.out:a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(payload+"\n",encoding="utf-8")
    print(payload);return rc
if __name__=="__main__":sys.exit(main())
