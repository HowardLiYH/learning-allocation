"""Measure the renderer's text boxes; no video re-render or source modification."""
import json, sys, textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import render
from manim import config
config.media_dir=str(OUT/'layout-cache')
config.pixel_width=1920; config.pixel_height=1080
reports=[]
def bounds(obj):
    return [float(obj.get_left()[0]),float(obj.get_bottom()[1]),float(obj.get_right()[0]),float(obj.get_top()[1])]
def intersects(a,b):
    return min(a[2],b[2])>max(a[0],b[0])+1e-7 and min(a[3],b[3])>max(a[1],b[1])+1e-7
for name in ['learning','finance']:
    data=json.loads((ROOT/'output'/f'{name}-timing.json').read_text())
    issues=[]; short=[]; min_gaps=[]; ncap=neq=nscene=0; offset=0
    for ci,ch in enumerate(data['chapters'],1):
        brand='LEARNING ALLOCATION' if name=='learning' else 'FINANCIAL RISK AND CONTROL'
        for sc in ch['scenes']:
            nscene+=1
            static={
                'kicker':bounds(render.txt(f'{brand}   /   {ci:02}  {ch["title"]}',16,width=12.8).move_to([0,3.65,0])),
                'title':bounds(render.txt(sc['title'],34,width=12.6).move_to([0,2.98,0])),
                'source':bounds(render.txt(ch['source'],13,width=12.8).move_to([0,-3.76,0])),
                'note':bounds(render.txt(sc['note'],14,width=12.5).move_to([0,-2.63,0]))}
            boxes=json.loads((ROOT/'output/layout'/f'{name}-{sc["id"]}.json').read_text())
            for i,b in enumerate(boxes):
                neq+=1; cx=0 if sc['visual']=='math' else 3.3
                eq=[cx-b['eq_width']/2,b['min_y'],cx+b['eq_width']/2,b['max_y']]
                for label,box in static.items():
                    if intersects(eq,box):issues.append([sc['id'],i,'equation/'+label])
            for cap in sc['captions']:
                ncap+=1
                obj=render.txt(textwrap.fill(cap['text'],width=72),22,width=12.4).move_to([0,-3.13,0])
                if obj.height>.64:obj.scale_to_fit_height(.64)
                cb=bounds(obj)
                if cb[0]<-64/9 or cb[2]>64/9 or cb[1]<-4 or cb[3]>4:
                    issues.append([sc['id'],'caption outside frame',cap])
                for label,box in static.items():
                    if intersects(cb,box):issues.append([sc['id'],'caption/'+label,cap])
                for b in boxes:
                    cx=0 if sc['visual']=='math' else 3.3
                    eq=[cx-b['eq_width']/2,b['min_y'],cx+b['eq_width']/2,b['max_y']]
                    if intersects(cb,eq):issues.append([sc['id'],'caption/equation',cap])
                min_gaps.append(static['note'][1]-cb[3])
                dur=cap['end']-cap['start']
                if dur<1.2:short.append(dict(scene=sc['id'],start=offset+cap['start'],duration=dur,text=cap['text']))
            offset+=sc['duration']
    reports.append(dict(project=name,scenes=nscene,equations=neq,captions=ncap,
                        text_box_collisions=issues,min_note_caption_gap_pixels=min(min_gaps)*135,
                        cues_under_1point2_seconds=short,
                        limitations='Static headline/note/source/equation/caption rectangles; internal diagram labels and animation semantics require visual inspection. No assertion about every intermediate animation frame.'))
(OUT/'text-layout-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps([{k:v for k,v in r.items() if k!='cues_under_1point2_seconds'}|{'short_cues':len(r['cues_under_1point2_seconds'])} for r in reports],indent=2))
