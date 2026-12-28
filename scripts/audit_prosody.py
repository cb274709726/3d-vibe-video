#!/usr/bin/env python3
"""Offline narration audit. Reports evidence, not a pass for human listening.
JSON input: {target_cps, segments:[{id,text,audio,captions:[[start,end,text]],pause_plan:[{anchor,at,target_min,target_max,intent}]}]}.
Audio paths relative to manifest. Captions local seconds; may be estimates.
Requires numpy. Optional soundfile for non-PCM formats and scipy for resampling; PCM WAV works without soundfile. No network. Use --require-captions for final voiced-video QA.
"""
import argparse,json,math,re,statistics,sys
from pathlib import Path
import numpy as np
try:
    import soundfile as sf
except ImportError:
    sf=None
import wave

def read_audio(p):
    if sf is not None:return sf.read(p,always_2d=True,dtype="float32")
    with wave.open(str(p),"rb") as w:
        rate=w.getframerate();ch=w.getnchannels();width=w.getsampwidth();raw=w.readframes(w.getnframes())
    if width==1:y=(np.frombuffer(raw,dtype="uint8").astype(float)-128)/128
    elif width==2:y=np.frombuffer(raw,dtype="<i2").astype(float)/32768
    elif width==3:
        q=np.frombuffer(raw,dtype=np.uint8).reshape(-1,3).astype(np.int32);v=q[:,0]|(q[:,1]<<8)|(q[:,2]<<16);v=(v^0x800000)-0x800000;y=v.astype(float)/8388608
    elif width==4:y=np.frombuffer(raw,dtype="<i4").astype(float)/2147483648
    else:raise ValueError("Unsupported PCM WAV sample width; install soundfile")
    return y.reshape(-1,ch).astype(np.float32),rate

def normalize_text(text):return re.sub(r"[\W_\s]","",text)
def cues(seg,key):
    return [list(x) if isinstance(x,(list,tuple)) else [x["start"],x["end"],x["text"]] for x in seg.get(key,[])]


def count(text):return len(re.findall(r'[\u3400-\u9fffA-Za-z0-9]',text))
def runs(mask,step=.01):
    a=np.flatnonzero(np.diff(np.r_[False,mask,False]));return [(round(i*step,3),round(j*step,3)) for i,j in zip(a[::2],a[1::2])]
def activity(audio,sr):
    n=max(1,round(sr*.01));y=audio[:len(audio)//n*n].reshape(-1,n);r=np.sqrt((y*y).mean(1));thr=max(.0025,.032*float(r.max(initial=0)));active=r>thr
    for a,b in runs(~active):
        i=round(a*100);j=round(b*100)
        if j-i<=2 and i>0 and j<len(active):active[i:j]=True
    return r,active,thr
def f0(audio,sr,begin,end):
    from math import gcd
    try:
        from scipy.signal import resample_poly
        g=gcd(sr,12000);y=resample_poly(audio,12000//g,sr//g)
    except ImportError:y=np.interp(np.arange(round(len(audio)*12000/sr))*sr/12000,np.arange(len(audio)),audio)
    rate=12000;n=round(.035*rate);out=[]
    for t in np.arange(max(.020,begin),min(end,len(y)/rate-.015),.015):
        i=round(t*rate);w=y[max(0,i-n//2):min(len(y),i+n//2)].copy();w-=w.mean()
        if np.sqrt(np.mean(w*w))<.006:continue
        a=np.correlate(w,w,'full')[len(w)-1:];lo=int(rate/330);hi=min(int(rate/65),len(a)-1);k=int(np.argmax(a[lo:hi])+lo);q=float(a[k]/max(a[0],1e-10));hz=rate/k
        if q>.44:
            if out and abs(math.log2(hz/out[-1][1]))>.73:
                for alt in (hz/2,hz*2):
                    if 65<=alt<=330 and abs(math.log2(alt/out[-1][1]))<.25:hz=alt;break
            out.append([round(float(t),3),round(float(hz),1),round(q,3)])
    return out
def nearest_gap(gaps,t,window=.75):
    valid=[(a,b) for a,b in gaps if b-a>=.085 and a-window<=t<=b+window]
    return min(valid,key=lambda p:abs((p[0]+p[1])/2-t)-.20*min(p[1]-p[0],.5)) if valid else None
def audit(seg,base,target):
    p=Path(seg['audio']);p=p if p.is_absolute() else base/p
    a,sr=read_audio(p);audio=a.mean(1);r,active,thr=activity(audio,sr);ids=np.flatnonzero(active);dur=len(audio)/sr
    if not len(ids):return {'id':seg['id'],'file':str(p),'error':'no active speech','duration':dur}
    onset=float(ids[0])/100;offset=float(ids[-1]+1)/100;window=max(.01,offset-onset);n=count(seg['text']);cps=n/window
    gaps=[(a,b) for a,b in runs(~active) if onset+.02<a<b<offset-.02]
    long=[{'start':a,'end':b,'seconds':round(b-a,3)} for a,b in gaps if b-a>=.75]
    actual_caps=cues(seg,'captions');caps=cues(seg,'sentence_cues') or actual_caps;qs=[];sent=[];acc='';start=None
    mode=seg.get('caption_mode','verbatim');coverage=None;caption_error=None
    if mode=='verbatim' and actual_caps:
        coverage=normalize_text(''.join(t for _,_,t in actual_caps))==normalize_text(seg['text'])
        if not coverage:caption_error='caption text mismatch (omission, duplication or changed words)'
    elif mode not in ('verbatim','none','summary') or (mode!='verbatim' and not str(seg.get('caption_reason','')).strip()):caption_error='non-verbatim/no-caption mode requires an explicit user-requested reason'
    elif mode=='none' and actual_caps:caption_error='caption mode none but caption entries present'
    elif mode=='summary' and not actual_caps:caption_error='summary mode has no caption entries'
    for a,b,t in caps:
        if start is None:start=a
        acc+=t
        if re.search(r'[。？！?!]$',t.strip()):
            g=nearest_gap(gaps,b);end=g[0] if g else b;row={'text':acc,'start_est':round(start,3),'end_est':round(end,3),'rate_est':round(count(acc)/max(.1,end-start),2),'gap_est':round(g[1]-g[0],3) if g else None,'basis':('aligned sentence cue plus nearest gap' if seg.get('sentence_cues') else 'caption plus nearest gap; verify actual word timing')}
            sent.append(row)
            if re.search(r'[？?]$',acc.strip()):
                tail=f0(audio,sr,max(start,end-.42),end)
                if len(tail)>=5:
                    split=max(2,len(tail)//2);early=float(np.median([x[1] for x in tail[:split]]));late=float(np.median([x[1] for x in tail[split:]]));delta=12*math.log2(late/early)
                else:early=late=delta=None
                qs.append(dict(row,early_hz=early,late_hz=late,tail_delta_semitones=round(delta,2) if delta is not None else None,tail=tail,review='check question intent; falling/level tail needs listening, not automatic pitch shift' if delta is None or delta<1 else 'verify natural tone and words'))
            acc='';start=None
    planned=[]; intentional_gaps=set()
    for p0 in seg.get('pause_plan',[]):
        p1=dict(p0);g=nearest_gap(gaps,float(p1['at']),.65);p1['observed_gap']=round(g[1]-g[0],3) if g else None
        p1['review']='check hold/release' if g and p1.get('target_min',0)<=g[1]-g[0]<=p1.get('target_max',99) else 'review gap/alignment';planned.append(p1)
        if g and p1['review']=='check hold/release' and g[1]-g[0]>=.5:intentional_gaps.add(g)
    ordinary_window=max(.01,window-sum(b-a for a,b in intentional_gaps));ordinary_cps=n/ordinary_window
    return {'id':seg['id'],'file':str(p),'duration':round(dur,3),'active_start':round(onset,3),'active_end':round(offset,3),'characters':n,'effective_cps':round(cps,3),'voice_window':round(window,3),'ordinary_cps_est':round(ordinary_cps,3),'intentional_hold_seconds':round(sum(b-a for a,b in intentional_gaps),3),'rate_review':bool(abs(ordinary_cps-target)>target*.10),'severe_rate_review':bool(abs(ordinary_cps-target)>target*.22),'caption_mode':mode,'caption_coverage':coverage,'caption_error':caption_error,'long_gaps':long,'sentences':sent,'questions':qs,'planned_pauses':planned,'evidence':'waveform and estimated pitch only; playback/semantic QA required'}
def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--target-cps',type=float);p.add_argument('--review',type=Path,help='Optional adjudication JSON: segments with id, voice, visual, pauses, status; full_playback and limitations.');p.add_argument('--require-captions',action='store_true',help='For final narrated media require complete verbatim captions, except explicitly user-approved alternative mode.');args=p.parse_args()
    obj=json.loads(args.manifest.read_text('utf-8-sig'));target=args.target_cps or obj.get('target_cps') or 4.8;results=[audit(x,args.manifest.parent,target) for x in obj['segments']];rates=[x['effective_cps'] for x in results if 'effective_cps' in x];errors=[x['id'] for x in results if 'error' in x]
    caption_review_ids=[x['id'] for x in results if x.get('caption_error') or (args.require_captions and x.get('caption_mode','verbatim')=='verbatim' and x.get('caption_coverage') is not True)]
    out={'caption_review_ids':caption_review_ids,'target_cps':target,'segment_count':len(results),'median_cps':round(statistics.median(rates),3) if rates else None,'mean_cps':round(statistics.mean(rates),3) if rates else None,'sd_cps':round(statistics.pstdev(rates),3) if rates else None,'rate_review_ids':[x['id'] for x in results if x.get('rate_review')],'question_count':sum(len(x.get('questions',[])) for x in results),'long_gap_count':sum(len(x.get('long_gaps',[])) for x in results),'errors':errors,'segments':results,'note':'Indicators are candidates for review, not certification. Verify actual audio and audiovisual cut; record playback limits.'}
    if args.review:
        rev=json.loads(args.review.read_text('utf-8-sig'));seen={x.get('id') for x in rev.get('segments',[]) if x.get('voice') and x.get('visual') and x.get('pauses') and x.get('status') in ('verified','revised_verified','limited')};out['unreviewed_ids']=[x['id'] for x in results if x['id'] not in seen];out['playback_review']=rev.get('full_playback');out['limitations']=rev.get('limitations')
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:v for k,v in out.items() if k!='segments'},ensure_ascii=False,indent=2));return 1 if errors or caption_review_ids or out.get('unreviewed_ids') else 0
if __name__=='__main__':sys.exit(main())

