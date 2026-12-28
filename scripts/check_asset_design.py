#!/usr/bin/env python3
"""Five-layer object and render-route structural gate (V1.4), not a visual judge."""
import argparse, copy, json, math, sys
from pathlib import Path

LAYERS=("geometry","material","micro_detail","lighting","motion_link")
MODES={"cgi","h3","mixed","evidence"}
ACCURACY={"reference","concept","fiction"}
def good(x): return isinstance(x,str) and bool(x.strip())
def mapping(x): return x if isinstance(x,dict) else {}
def seq(x): return x if isinstance(x,list) else []
def rate(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0
def load(p): return json.loads(Path(p).read_text(encoding="utf-8-sig"))

def validate(p,stage,demo=False,base=None):
    errors=[]; warnings=[]
    def err(loc,msg): errors.append(f"{loc}: {msg}")
    def fields(x,keys,loc):
        for key in keys:
            if not good(x.get(key)):err(loc+"."+key,"required meaningful design/observation")
    def ref(x,loc):
        if not good(x):err(loc,"required actual sample or review reference");return
        if demo:return
        if x.startswith("illustrative:"):err(loc,"illustrative reference is not production evidence");return
        if x.startswith(("libfile_","libfile-","sediment://","https://chatgpt.com/library?file_id=")):return
        if "://" in x:err(loc,"use actual local or authorized connected media");return
        if x.startswith("sandbox:"): x=x[len("sandbox:"):]
        if base is not None:
            q=Path(x)
            if not q.is_absolute():q=Path(base)/q
            if not q.is_file():err(loc,"referenced review media does not exist: "+x)
    if not isinstance(p,dict):return {"passed":False,"stage":stage,"errors":["root must be an object"]}
    if bool(p.get("illustrative"))!=bool(demo):err("root","--demo is only for an explicitly illustrative plan; example must not certify production")
    design=mapping(p.get("asset_design"))
    if not isinstance(p.get("asset_design"),dict):err("asset_design","required before drafting, even if no important 3D subject")
    assets={}
    if not isinstance(design.get("assets"),list):err("asset_design.assets","required list")
    for i,raw in enumerate(seq(design.get("assets"))):
        a=mapping(raw);loc=f"asset_design.assets[{i}]";fields(a,("id","name","narrative_role","reference","reference_traits"),loc)
        aid=a.get("id")
        if good(aid):
            if aid in assets:err(loc+".id","duplicate asset")
            assets[aid]=a
        if a.get("accuracy") not in ACCURACY:err(loc+".accuracy","reference/concept/fiction required; mark conceptual reconstruction")
        if stage in ("render","final"):
            fields(mapping(a.get("layers")),LAYERS,loc+".layers")
            fields(a,("scale_adaptation","motion_dependencies","truth_boundary"),loc)
            for key in ("sample_review",)+(("final_review",) if stage=="final" else ()):
                rv=mapping(a.get(key));fields(rv,("near_or_max_scale","wide_or_min_scale","motion_and_contact","light_and_detail","truth_and_consistency"),loc+"."+key)
                if rv.get("status")!="pass":err(loc+"."+key,"actual reviewed sample/final shot must pass")
                ref(rv.get("ref"),loc+"."+key+".ref")
    known=set(assets); outline_coverage=set()
    def asset_ids(x,loc,coverage):
        ids=x.get("asset_ids")
        if not isinstance(ids,list):err(loc+".asset_ids","required list; identify key subjects, not every screw");return []
        if not ids and not good(x.get("asset_exemption")):err(loc+".asset_exemption","explain evidence-only/text-only/non-hero beat rather than omit design")
        for a in ids:
            if not isinstance(a,str) or a not in known:err(loc+".asset_ids",f"unknown asset: {a!r}")
            else:coverage.add(a)
        return ids
    outlines={}
    if not isinstance(p.get("outline"),list) or not p.get("outline"):err("outline","required nonempty concept beats")
    for i,raw in enumerate(seq(p.get("outline"))):
        o=mapping(raw); ids=asset_ids(o,f"outline[{i}]",outline_coverage)
        if good(o.get("id")):outlines[o["id"]]=set(x for x in ids if isinstance(x,str))
    if known-outline_coverage:err("asset_design.assets","unplanned assets: "+str(sorted(known-outline_coverage)))
    if stage in ("render","final"):
        fps=p.get("fps")
        if not rate(fps):err("fps","positive final delivery rate required")
        shots=[];planned_frames=0
        if isinstance(p.get("beats"),list):
            for b in seq(p.get("beats")):
                b=mapping(b)
                count=b.get("frames")
                if not isinstance(count,int) or isinstance(count,bool) or count<=0:err("beats.frames","positive frame count required")
                else:planned_frames+=count
                for v in seq(b.get("visuals")):shots.append((mapping(v),b.get("outline_id")))
        else:
            for v in seq(p.get("shots")):
                v=mapping(v);shots.append((v,v.get("outline_id")))
                count=v.get("frames")
                if not isinstance(count,int) or isinstance(count,bool) or count<=0:err("shots.frames","positive planned frame count required for silent project")
                else:planned_frames+=count
        if not shots:err("shots","actual planned shots required from beats.visuals or silent shots")
        shot_coverage=set(); modes=set()
        for i,(v,oid) in enumerate(shots):
            loc=f"shots[{i}]";mode=v.get("mode");rp=mapping(v.get("render_plan"))
            if mode not in MODES:err(loc+".mode","cgi/h3/mixed/evidence required")
            else:modes.add(mode)
            ids=asset_ids(v,loc,shot_coverage)
            if not isinstance(oid,str) or oid not in outlines:err(loc+".outline_id","must map to an outline beat")
            elif {x for x in ids if isinstance(x,str)}-outlines[oid]:err(loc+".asset_ids","asset missing from this outline beat; revise G0 before rendering")
            if mode!="evidence":
                fields(rp,("route_reason",),loc+".render_plan")
                if mode in ("cgi","mixed") and (mode=="cgi" or rp.get("uses_cgi") is True):
                    if rp.get("cgi_sampling")!="direct":err(loc+".render_plan.cgi_sampling","sample geometry, motion and particles directly at target time; no repeat/interpolation as native")
                    cgi=rp.get("cgi_fps")
                    if not rate(cgi):err(loc+".render_plan.cgi_fps","positive planned native rate required")
                    elif cgi!=60 and not good(rp.get("cgi_fps_reason")):err(loc+".render_plan.cgi_fps_reason","60fps preferred; justify other rate for cost, fixed delivery or creative intent")
                    if rate(cgi) and rate(fps) and cgi!=fps and not good(rp.get("conversion")):err(loc+".render_plan.conversion","describe master-rate conversion without pretending native frames")
                if mode in ("h3","mixed") and (mode=="h3" or rp.get("uses_h3") is True):
                    h3=rp.get("h3_fps")
                    if not rate(h3):err(loc+".render_plan.h3_fps","record measured native H3 sample rate")
                    if rate(h3) and rate(fps) and h3!=fps and not good(rp.get("conversion")):err(loc+".render_plan.conversion","describe H3 cadence/interpolation honestly")
                if mode=="mixed" and rp.get("uses_cgi") is not True and rp.get("uses_h3") is not True:err(loc+".render_plan","mixed shot must identify CGI/H3 components")
        if known-shot_coverage:err("asset_design.assets","asset not linked to shots: "+str(sorted(known-shot_coverage)))
        if modes and modes<={"cgi","evidence"} and "cgi" in modes and fps!=60 and not good(design.get("master_fps_reason")):err("asset_design.master_fps_reason","pure CGI defaults to 60fps master; explain exception")
        if stage=="final":
            final=mapping(design.get("final_output"));fields(final,("cadence_observation","frame_verification","limitations"),"asset_design.final_output")
            ref(final.get("ref"),"asset_design.final_output.ref")
            if final.get("fps")!=fps:err("asset_design.final_output.fps","verified output fps differs from plan")
            if final.get("full_decode") is not True:err("asset_design.final_output.full_decode","full decode must pass before delivery")
            if not isinstance(final.get("frames"),int) or isinstance(final.get("frames"),bool) or final["frames"]<=0:err("asset_design.final_output.frames","positive measured decoded frame count required")
            elif final["frames"]!=planned_frames:err("asset_design.final_output.frames",f"decoded frames {final['frames']} != planned frames {planned_frames}")
    return {"passed":not errors,"stage":stage,"assets":len(assets),"errors":errors,"warnings":warnings,"note":"Structural gate, not visual review or proof of native rendering; open and inspect the referenced samples and output."}

def self_test():
    p=load(Path(__file__).resolve().parents[1]/"examples"/"asset-design-plan.json")
    for phase in ("outline","render","final"):assert validate(p,phase,True)["passed"],validate(p,phase,True)
    tests=[]
    def reject(stage,modify,label):
        q=copy.deepcopy(p);modify(q);assert not validate(q,stage,True)["passed"],label;tests.append(label)
    reject("outline",lambda x:x["outline"][0].update(asset_ids=[]),"unplanned hero")
    reject("render",lambda x:x["asset_design"]["assets"][0]["layers"].pop("micro_detail"),"missing micro detail")
    reject("render",lambda x:x["asset_design"]["assets"][0]["sample_review"].update(status="pending"),"unreviewed sample")
    reject("render",lambda x:x["shots"][0]["render_plan"].update(cgi_sampling="duplicate"),"fake native frames")
    reject("render",lambda x:x["shots"][0]["render_plan"].update(cgi_fps=30),"unexplained non-60 fps")
    reject("render",lambda x:x.update(fps=30),"unexplained master conversion")
    reject("final",lambda x:x["asset_design"]["final_output"].update(full_decode=False),"failed decode")
    reject("final",lambda x:x["asset_design"]["final_output"].update(frames=269),"final frame count mismatch")
    reject("final",lambda x:x["asset_design"]["assets"][0]["final_review"].update(status="fail"),"failed final asset review")
    assert not validate(p,"render",False)["passed"]
    return {"self_test":"PASS","negative_cases":tests,"positive_stages":3}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("plan",nargs="?",type=Path);ap.add_argument("--stage",choices=("outline","render","final"),default="render");ap.add_argument("--demo",action="store_true");ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:r=self_test();rc=0
    elif a.plan:
        try:r=validate(load(a.plan),a.stage,a.demo,a.plan.resolve().parent);rc=0 if r["passed"] else 1
        except (OSError,ValueError,TypeError,KeyError) as e:r={"passed":False,"errors":[str(e)]};rc=1
    else:ap.error("provide plan or --self-test")
    print(json.dumps(r,ensure_ascii=False,indent=2));return rc
if __name__=="__main__":sys.exit(main())

