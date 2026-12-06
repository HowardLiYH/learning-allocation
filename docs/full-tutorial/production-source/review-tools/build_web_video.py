"""Same complete 1080p tutorial, compressed for native GitHub playback."""
from pathlib import Path
import subprocess, json, hashlib, concurrent.futures, sys
ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
FF = '/opt/homebrew/bin/ffmpeg'
PROBE = '/opt/homebrew/bin/ffprobe'

def build(name):
    folder = ROOT / 'output' / name
    source = folder / 'full-tutorial.mp4'
    target = folder / 'full-tutorial-web.mp4'
    command = [FF, '-v', 'error', '-y', '-i', str(source),
               '-map', '0:v:0', '-map', '0:a:0', '-map', '0:s:0',
               '-map_metadata', '0', '-map_chapters', '0',
               '-c:v', 'libx264', '-preset', 'medium', '-crf', '24',
               '-tune', 'animation', '-threads', '2', '-g', '120',
               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k',
               '-c:s', 'copy', '-disposition:s:0', '0',
               '-progress', str(HERE / f'{name}-web-progress.txt'), '-movflags', '+faststart', str(target)]
    with (HERE / f'{name}-web-encode.log').open('w') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    info = json.loads(subprocess.check_output([PROBE, '-v', 'error', '-show_streams', '-show_chapters', '-of', 'json', str(target)]))
    video = next(s for s in info['streams'] if s['codec_type'] == 'video')
    assert (video['width'], video['height'], video['r_frame_rate']) == (1920, 1080, '30/1')
    assert target.stat().st_size < 100_000_000, 'Exceeds conservative native attachment size'
    subprocess.run([FF, '-v', 'error', '-i', str(target), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], check=True)
    record = dict(project=name, file=target.name, bytes=target.stat().st_size,
                  sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                  source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  dimensions=[1920,1080], fps=30, duration_seconds=float(video['duration']),
                  chapters=len(info['chapters']), full_decode_passed=True,
                  encoding='H.264 CRF 24, animation tune, 96 kb/s AAC; complete content and burned captions unchanged')
    print('WEB VIDEO READY', name, record['bytes'], flush=True)
    return record

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    records = list(pool.map(build, sys.argv[1:] or ['learning', 'finance']))
manifest = HERE / 'web-video-verification.json'
if manifest.exists():
    records += [r for r in json.loads(manifest.read_text()) if r['project'] not in [x['project'] for x in records]]
(HERE / 'web-video-verification.json').write_text(json.dumps(records, indent=2) + '\n')
