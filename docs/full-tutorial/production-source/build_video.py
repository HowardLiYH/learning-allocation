"""Render already narrated scenes. No model fitting or experimental execution."""
import os, sys, json, hashlib, subprocess, time, importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PY=ROOT.parent/'animation-prototypes/learning-allocation-manim/.venv/bin/python'
FF='/opt/homebrew/bin/ffmpeg'
def run(command, log, env=None):
    with open(log,'w') as f:
        subprocess.run([str(x) for x in command],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)

def build(name, tail=0):
    folder=ROOT/'output'/name; folder.mkdir(exist_ok=True)
    logs=folder/'logs';logs.mkdir(exist_ok=True)
    spec=importlib.util.spec_from_file_location(name,ROOT/'source'/f'{name}.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    expected=[f'{ci+1:02}-{si+1:02}' for ci,c in enumerate(mod.CHAPTERS) for si,_ in enumerate(c['scenes'])]
    if tail:expected=expected[-tail:]
    if os.environ.get("TUTORIAL_SCENES"):
        selected=set(os.environ["TUTORIAL_SCENES"].split(","));expected=[x for x in expected if x in selected]
    remaining=set(expected)
    while remaining:
        try: manifest=json.loads((ROOT/'output'/f'{name}-timing.json').read_text())
        except (ValueError,FileNotFoundError):time.sleep(3);continue
        available={s['id']:s for c in manifest['chapters'] for s in c['scenes'] if 'id' in s}
        progress=False
        for ident in expected:
            if ident not in remaining or ident not in available:continue
            sc=available[ident]
            signature=hashlib.sha256((ROOT/'render.py').read_bytes()+json.dumps(sc,sort_keys=True).encode()).hexdigest()
            target=folder/f'{ident}.mp4';receipt=folder/f'{ident}.json'
            if target.exists() and receipt.exists() and json.loads(receipt.read_text()).get('signature')==signature:
                remaining.remove(ident);continue
            print(f'RENDER {name} {ident} {sc["title"]}',flush=True)
            media=folder/'media'/ident
            env=dict(os.environ,PATH='/Library/TeX/texbin:/opt/homebrew/bin:'+os.environ['PATH'],TUTORIAL=name,SCENE_ID=ident)
            start=time.time()
            run([PY,'-m','manim','-qh','--fps','30','--media_dir',media,'render.py','Walkthrough'],logs/f'{ident}-render.log',env)
            silent=media/'videos/render/1080p30/Walkthrough.mp4'
            if not silent.exists():raise RuntimeError(f'Missing render {silent}')
            run([FF,'-y','-i',silent,'-i',ROOT/'audio'/name/f'{ident}.wav',
                 '-map','0:v:0','-map','1:a:0','-c:v','copy','-af','loudnorm=I=-17:TP=-1.5:LRA=11',
                 '-ar','48000','-c:a','aac','-b:a','128k','-t',str(sc['duration']),'-movflags','+faststart',folder/f'{ident}-building.mp4'],logs/f'{ident}-mux.log')
            (folder/f'{ident}-building.mp4').replace(target)
            receipt.write_text(json.dumps(dict(signature=signature,duration=sc['duration'],render_seconds=time.time()-start),indent=2))
            print(f'DONE {name} {ident} {time.time()-start:.1f}s',flush=True)
            # Keep final silent scene for reproducibility, remove regenerable partial segments.
            import shutil
            for p in media.rglob('partial_movie_files'):shutil.rmtree(p)
            remaining.remove(ident);progress=True
        if not progress and remaining:time.sleep(5)
    print('ALL SCENES RENDERED',name,flush=True)

if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0)
