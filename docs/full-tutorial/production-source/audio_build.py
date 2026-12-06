import os,sys,json,re,hashlib,time,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
os.environ.update(HF_HOME=str(WORK/'voice-samples/kokoro/.cache/huggingface'),HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
from kokoro_narration import synthesize,REVISION,VOICE
import numpy as np
import soundfile as sf

def build(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'source'/f'{name}.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    out=ROOT/'audio'/name;out.mkdir(parents=True,exist_ok=True)
    chapters=mod.CHAPTERS
    for ci,ch in enumerate(chapters):
        for si,sc in enumerate(ch['scenes']):
            ident=f'{ci+1:02}-{si+1:02}'
            chunks=[np.zeros(12000)];pos=.5;caps=[]
            for st in sc['steps']:
                st['start']=pos
                sentences=re.split(r'(?<=[.!?])\s+(?=[A-Z])',st['say'])
                for sentence in sentences:
                    key=hashlib.sha256(('1.0|'+sentence).encode()).hexdigest()[:20]
                    path=ROOT/'audio'/f'{key}.wav'
                    if not path.exists(): synthesize(sentence,path,1.0)
                    a,sr=sf.read(path);assert sr==24000
                    dur=len(a)/sr
                    # Sentence boundaries are measured; within-sentence caption splits are proportional.
                    words=sentence.split(); parts=[]; current=[]
                    for word in words:
                        if len(' '.join(current+[word]))>100 and current:
                            parts.append(' '.join(current));current=[]
                        current.append(word)
                    if current:parts.append(' '.join(current))
                    total=sum(len(p) for p in parts);offset=pos
                    for p in parts:
                        length=dur*len(p)/total
                        caps.append(dict(start=offset,end=offset+length,text=p));offset+=length
                    chunks.extend([a,np.zeros(4800)]);pos+=dur+.2
                chunks.append(np.zeros(14400));pos+=.6
                st['end']=pos
            chunks.append(np.zeros(24000));pos+=1
            # Exact frame boundary keeps video/audio/chapter concatenation synchronized.
            duration=np.ceil(pos*30)/30
            wave=np.concatenate(chunks);wave=np.pad(wave,(0,round(duration*24000)-len(wave)))
            sf.write(out/f'{ident}.wav',wave,24000,subtype='PCM_16')
            sc.update(id=ident,duration=duration,captions=caps)
            (ROOT/'output'/f'{name}-timing.json').write_text(json.dumps(dict(title=name,voice=VOICE,model_revision=REVISION,speed=1.0,chapters=chapters),indent=2)+'\n')
            print(name,ident,round(duration,2),flush=True)
    (ROOT/'output'/f'{name}-timing.json').write_text(json.dumps(dict(title=name,voice=VOICE,model_revision=REVISION,speed=1.0,chapters=chapters),indent=2)+'\n')
    print('DONE',name,sum(s['duration'] for c in chapters for s in c['scenes']),flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['learning','finance']:build(name)
