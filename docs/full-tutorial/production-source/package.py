"""Package narration, captions, native MP4 chapters, transcripts and local players."""
import json,sys,subprocess,wave,html,hashlib,shutil,os
from pathlib import Path
from references import REFERENCES
ROOT=Path(__file__).resolve().parent
FF='/opt/homebrew/bin/ffmpeg'
NAMES={'learning':'Learning Allocation','finance':'Financial Risk and Control'}
def stamp(t,separator='.'):
    ms=round(t*1000);s,ms=divmod(ms,1000);m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02}{separator}{ms:03}'
def clock(t):
    s=round(t);m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h}:{m:02}:{s:02}' if h else f'{m}:{s:02}'
def run(args,log):
    with open(log,'w') as f:subprocess.run([str(x) for x in args],stdout=f,stderr=subprocess.STDOUT,check=True)
def captions(folder,slug,scenes):
    offset=0;entries=[]
    for sc in scenes:
        for cap in sc['captions']:entries.append(dict(start=offset+cap['start'],end=offset+cap['end'],text=cap['text']))
        offset+=sc['duration']
    (folder/f'{slug}.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(f'{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}' for c in entries)+'\n')
    (folder/f'{slug}.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(c["start"],",")} --> {stamp(c["end"],",")}\n{c["text"]}' for i,c in enumerate(entries))+'\n')
    return entries
def audio_join(name,scenes,path):
    with wave.open(str(path),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(24000)
        for sc in scenes:
            with wave.open(str(ROOT/'audio'/name/f'{sc["id"]}.wav'),'rb') as src:out.writeframes(src.readframes(src.getnframes()))

def movie(name,slug,scenes,chapters):
    folder=ROOT/'output'/name
    cat=folder/f'{slug}-concat.txt'
    cat.write_text(''.join(f"file '{sc['id']}.mp4'\nduration {sc['duration']:.9f}\n" for sc in scenes))
    wav=folder/f'{slug}-narration.wav';audio_join(name,scenes,wav)
    caps=captions(folder,slug,scenes)
    meta=folder/f'{slug}-metadata.txt'
    meta.write_text(';FFMETADATA1\ntitle='+NAMES[name]+' — Ground-up tutorial\nartist=Yuhao Li\ncomment=Michael (Kokoro am_michael); original Manim animations; completed-study walkthrough.\n'+''.join(f'\n[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(c["start"]*1000)}\nEND={round(c["end"]*1000)}\ntitle={c["title"]}\n' for c in chapters))
    run([FF,'-y','-f','concat','-safe','0','-i',cat,'-i',wav,'-i',folder/f'{slug}.srt','-i',meta,
         '-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata','3','-map_chapters','3',
         '-c:v','copy','-af','loudnorm=I=-17:TP=-1.5:LRA=11','-c:a','aac','-ar','48000','-b:a','128k',
         '-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0',
         '-t',sum(s['duration'] for s in scenes),'-movflags','+faststart',folder/f'{slug}-building.mp4'],folder/'logs'/f'{slug}-package.log')
    (folder/f'{slug}-building.mp4').replace(folder/f'{slug}.mp4')
    wav.unlink()
    return caps

CSS='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#0d1320;color:#f3f5fa;font:18px/1.65 system-ui,sans-serif}main{max-width:1100px;margin:0 auto;padding:48px 24px}a{color:#83e5c4}h1{font-size:clamp(34px,5vw,58px);line-height:1.1;letter-spacing:-.04em}h2{font-size:29px;margin-top:64px}h3{font-size:23px;color:#67c7f5}.eyebrow{letter-spacing:.14em;text-transform:uppercase;color:#94a3b8;font-size:13px}.muted{color:#94a3b8}video{width:100%;border:1px solid #39475d;border-radius:12px;background:#080d15}nav,.card{border:1px solid #39475d;border-radius:12px;padding:24px;margin:24px 0;background:#111c2d}nav a{display:block;padding:8px 0}button{background:#203b4b;border:1px solid #67c7f5;border-radius:5px;color:#f3f5fa;padding:8px 12px;cursor:pointer;font:inherit}.equation{display:block;background:#fff;padding:22px;border-radius:8px;margin:24px 0;overflow:auto}.equation img{display:block;margin:auto;max-width:100%;min-height:28px;max-height:210px}summary{cursor:pointer;color:#94a3b8}code{white-space:pre-wrap;font-size:14px}section{scroll-margin-top:24px}li{margin:12px 0}footer{margin-top:64px;border-top:1px solid #39475d;padding-top:24px;color:#94a3b8}'''

def package(name):
    p=json.loads((ROOT/'output'/f'{name}-timing.json').read_text())
    scenes=[s for c in p['chapters'] for s in c['scenes']]
    expected=40 if name=='learning' else 44
    assert len(scenes)==expected and all('duration' in s for s in scenes)
    folder=ROOT/'output'/name
    offset=0;chs=[]
    for i,ch in enumerate(p['chapters']):
        d=sum(s['duration'] for s in ch['scenes'])
        chs.append(dict(number=i+1,title=ch['title'],source=ch['source'],start=offset,end=offset+d,file=f'chapter-{i+1:02}.mp4'))
        for s in ch['scenes']:s['global_start']=offset;offset+=s['duration']
    assert abs(offset-sum(s['duration'] for s in scenes))<1e-6
    print('PACKAGING',name,clock(offset),flush=True)
    if os.environ.get('TUTORIAL_DOCUMENTS_ONLY'):
        caps=[cap for sc in scenes for cap in sc['captions']]
    else:
        caps=movie(name,'full-tutorial',scenes,chs)
        for ch,entry in zip(p['chapters'],chs):
            movie(name,f'chapter-{entry["number"]:02}',ch['scenes'],[dict(start=0,end=entry['end']-entry['start'],title=entry['title'])])
            print('CHAPTER',name,entry['number'],flush=True)
    (folder/'chapters.json').write_text(json.dumps(chs,indent=2)+'\n')
    (folder/'chapters.txt').write_text('\n'.join(f'{clock(c["start"])} {c["title"]}' for c in chs)+'\n')
    # No external scripts, fonts or player dependencies. SVG equations are generated locally.
    md=[f'# {NAMES[name]} — Ground-up tutorial','',f'Yuhao Li · Michael (Kokoro am_michael) · {clock(offset)} · {len(chs)} chapters · 1080p / 30 fps','',
        'An illustrated walkthrough of the completed study. Worked examples and schematic diagrams are explicitly distinguished from saved experimental evidence. No new experiments were run for this production.','',
        'Captions use measured sentence boundaries; balanced phrase chunks inside long sentences use proportional text timing rather than forced word alignment. The video includes burned captions and a selectable English subtitle track, with matching SRT and WebVTT files.','', '## Chapters','']
    body=[f'<p class="eyebrow">Yuhao Li / Illustrated paper walkthrough</p><h1>{NAMES[name]}</h1><p class="muted">{clock(offset)} · {len(chs)} chapters · Michael narration · Manim animation · 1080p</p>',
        '<video id="player" controls preload="metadata" poster="poster.jpg"><source src="full-tutorial.mp4" type="video/mp4"><track kind="captions" src="full-tutorial.vtt" srclang="en" label="English"></video>',
        '<p><a href="full-tutorial.mp4">Download full video</a> · <a href="full-tutorial.srt">SRT captions</a> · <a href="full-tutorial.vtt">WebVTT</a> · <a href="transcript.md">Markdown transcript</a> · <a href="../../index.html">Both tutorials</a></p>',
        '<p class="muted">Captions are already visible in the video. Enable the optional subtitle track only if you need it. The original studies are complete; this tutorial adds explanation, not new experimental evidence.</p><nav aria-label="Chapters">']
    for c in chs:
        md.append(f'- {clock(c["start"])} — [{c["title"]}]({c["file"]})')
        body.append(f'<a href="#chapter-{c["number"]}">{clock(c["start"])} · {html.escape(c["title"])}</a>')
    body.append('</nav><h2>Read alongside the animation</h2><p>Each equation is paired with its spoken explanation. Use the play buttons to return to that moment. Tap an equation to open its scalable full-size image.</p>')
    eqdir=folder/'equations';eqdir.mkdir(exist_ok=True)
    for ci,ch in enumerate(p['chapters']):
        md.extend(['',f'## {ci+1}. {ch["title"]}','',f'Source: {ch["source"]}',''])
        body.append(f'<section id="chapter-{ci+1}"><h2>{ci+1}. {html.escape(ch["title"])}</h2><p class="muted">{html.escape(ch["source"])}</p>')
        for sc in ch['scenes']:
            md.extend([f'### {clock(sc["global_start"])} — {sc["title"]}','',sc['note'],''])
            body.append(f'<h3>{html.escape(sc["title"])}</h3><p class="muted">{html.escape(sc["note"])}</p>')
            for si,st in enumerate(sc['steps']):
                t=sc['global_start']+st['start'];md.extend(['$$',st['eq'],'$$','',st['say'],''])
                key=hashlib.sha256(st['eq'].encode()).hexdigest()[:16]
                body.append(f'<button onclick="seek({t:.3f})" aria-label="Play at {clock(t)}">▶ {clock(t)}</button><div class="equation"><a href="equations/{key}.svg" aria-label="Open equation at full size"><img src="equations/{key}.svg" alt="{html.escape(st["eq"],quote=True)}"></a></div><p>{html.escape(st["say"])}</p><details><summary>Equation in LaTeX</summary><code>{html.escape(st["eq"])}</code></details>')
        body.append('</section>')
    md.extend(['## Sources and further reading',''])
    body.append('<h2>Sources and further reading</h2><p>Repository links are locked to the source versions used for this tutorial. Literature links are drawn from those manuscripts; the full reviews record their access limitations.</p><ul>')
    for title,url,role in REFERENCES[name]:
        md.append(f'- [{title}]({url}) — {role}')
        body.append(f'<li><a href="{html.escape(url)}">{html.escape(title)}</a> — {html.escape(role)}</li>')
    body.append('</ul><footer>Original educational animation in Manim Community; no affiliation with 3Blue1Brown. Michael is Kokoro’s am_michael voice. Sentence timing is measured; balanced within-sentence caption subdivisions are estimated. Research evidence remains in the linked repositories.</footer><script>function seek(t){const v=document.getElementById("player");v.currentTime=t;v.play();v.scrollIntoView({behavior:"smooth",block:"center"});}</script>')
    (folder/'transcript.md').write_text('\n'.join(md)+'\n')
    (folder/'index.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{NAMES[name]} — Tutorial</title><style>{CSS}</style><main>'+''.join(body)+'</main></html>')
    (folder/'production.json').write_text(json.dumps(dict(title=NAMES[name],duration=offset,chapters=chs,scenes=len(scenes),caption_cues=len(caps),voice='am_michael',model_revision='f3ff3571791e39611d31c381e3a41a3af07b4987',frame_rate=30,width=1920,height=1080,caption_timing='Measured sentences; balanced phrase subdivisions inside sentences (minimum 1.2 seconds)',new_experiments=False),indent=2)+'\n')
    run([FF,'-y','-ss','9','-i',folder/'full-tutorial.mp4','-frames:v','1','-update','1',folder/'poster.jpg'],folder/'logs'/'poster.log')
    print('PACKAGED',name,flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['learning','finance']:package(name)
