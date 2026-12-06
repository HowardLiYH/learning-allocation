"""Prepare available scenes from cached sentence audio without loading the TTS model."""
import importlib.util,hashlib,re,json,sys
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT=Path(__file__).resolve().parent
for name in sys.argv[1:] or ['learning','finance']:
    sp=importlib.util.spec_from_file_location(name,ROOT/'source'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    for ci,ch in enumerate(m.CHAPTERS):
        complete=[]
        for si,sc in enumerate(ch['scenes']):
            chunks=[np.zeros(12000)];pos=.5;caps=[];missing=False
            for st in sc['steps']:
                st['start']=pos
                for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])',st['say']):
                    key=hashlib.sha256(('1.0|'+sentence).encode()).hexdigest()[:20];p=ROOT/'audio'/f'{key}.wav'
                    if not p.exists():missing=True;break
                    try:a,sr=sf.read(p)
                    except Exception:missing=True;break
                    dur=len(a)/sr;parts=[];cur=[]
                    for w in sentence.split():
                        if len(' '.join(cur+[w]))>100 and cur:parts.append(' '.join(cur));cur=[]
                        cur.append(w)
                    if cur:parts.append(' '.join(cur))
                    total=sum(map(len,parts));off=pos
                    for p in parts:
                        length=dur*len(p)/total;caps.append(dict(start=off,end=off+length,text=p));off+=length
                    chunks.extend([a,np.zeros(4800)]);pos+=dur+.2
                if missing:break
                chunks.append(np.zeros(14400));pos+=.6;st['end']=pos
            if missing:continue
            chunks.append(np.zeros(24000));pos+=1;duration=np.ceil(pos*30)/30
            wave=np.concatenate(chunks);wave=np.pad(wave,(0,round(duration*24000)-len(wave)))
            ident=f'{ci+1:02}-{si+1:02}';out=ROOT/'audio'/name;out.mkdir(exist_ok=True)
            sf.write(out/f'{ident}.wav',wave,24000,subtype='PCM_16')
            sc.update(id=ident,duration=duration,captions=caps);complete.append(sc)
        ch['scenes']=complete
    temp=ROOT/'output'/f'{name}-timing.tmp';temp.write_text(json.dumps(dict(title=name,voice='am_michael',speed=1.0,chapters=m.CHAPTERS),indent=2))
    temp.replace(ROOT/'output'/f'{name}-timing.json')
    print(name,sum(len(c['scenes']) for c in m.CHAPTERS))
