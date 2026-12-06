"""Export the tutorial equations as local SVGs for offline transcripts."""
import importlib.util,hashlib,shutil,json
from pathlib import Path
from manim import MathTex,config
ROOT=Path(__file__).resolve().parent
(ROOT/'output/equation-cache').mkdir(exist_ok=True)
config.media_dir=str(ROOT/'output/equation-cache')
records=[]
for name in ['learning','finance']:
    spec=importlib.util.spec_from_file_location(name,ROOT/'source'/f'{name}.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    folder=ROOT/'output'/name/'equations';folder.mkdir(exist_ok=True)
    for ci,c in enumerate(m.CHAPTERS):
        for si,s in enumerate(c['scenes']):
            for j,st in enumerate(s['steps']):
                raw=st['eq'];key=hashlib.sha256(raw.encode()).hexdigest()[:16]
                expr=r'\begin{gathered}'+raw.replace(r'\quad',r'\\')+r'\end{gathered}' if len(raw)>85 and r'\quad' in raw else raw
                tex=MathTex(expr)
                shutil.copyfile(tex.file_name,folder/f'{key}.svg')
                records.append(dict(project=name,scene=f'{ci+1:02}-{si+1:02}',step=j,sha256=hashlib.sha256(raw.encode()).hexdigest(),equation=raw))
(ROOT/'output/equations.json').write_text(json.dumps(records,indent=2)+'\n')
print('COMPILED',len(records),'equations',flush=True)
