"""Turns a recording (tools/films/rec_*.mjs, run against the real app) into films/<name>/ + films/<name>.json.

Run from the repo root:
    uv run --no-project --with pillow python tools/build_films.py <recordings dir>
The recordings dir holds one folder per film, each with film.json and its webp frames.
Every frame is cropped to the part of the page the film ever scrolls to, so the download stays small.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1])
H = 800

# What the terminal shows before the browser opens. These are the commands each README gives.
FILMS = {
    'mandi': dict(title='Mandi Pulse', url='localhost:8501', term=[
        dict(cwd=r'D:\Harsh Tripathi', cmd=r'cd "Mandi Price Intelligence\mandi-pulse"'),
        dict(cwd=r'D:\Harsh Tripathi\Mandi Price Intelligence\mandi-pulse', cmd=r'.venv\Scripts\activate', env='.venv'),
        dict(cwd=r'D:\Harsh Tripathi\Mandi Price Intelligence\mandi-pulse', cmd='streamlit run app/streamlit_app.py',
             out=['', '  You can now view your Streamlit app in your browser.', '', '  Local URL: http://localhost:8501', '']),
    ]),
    'bus': dict(title='Delhi Bus Reliability', url='localhost:8501', term=[
        dict(cwd=r'D:\Harsh Tripathi', cmd=r'cd "Delhi Bus Reliability"'),
        dict(cwd=r'D:\Harsh Tripathi\Delhi Bus Reliability', cmd=r'uv run streamlit run app\streamlit_app.py',
             out=['', '  You can now view your Streamlit app in your browser.', '', '  Local URL: http://localhost:8501', '']),
    ]),
    'aqi': dict(title='AirTrust', url='localhost:8501', term=[
        dict(cwd=r'D:\Harsh Tripathi', cmd=r'cd "AQI Trust Index"'),
        dict(cwd=r'D:\Harsh Tripathi\AQI Trust Index', cmd=r'.venv\Scripts\activate', env='.venv'),
        dict(cwd=r'D:\Harsh Tripathi\AQI Trust Index', cmd='streamlit run dashboard/app.py',
             out=['', '  You can now view your Streamlit app in your browser.', '', '  Local URL: http://localhost:8501', '']),
    ]),
}

for name, extra in FILMS.items():
    rec = json.loads((SRC / name / 'film.json').read_text(encoding='utf8'))
    # how far down each frame is ever seen
    need = [H] * len(rec['frames'])
    cur, scroll = 0, 0
    for s in rec['steps']:
        if s['t'] == 'frame':
            cur = s['i']
        elif s['t'] == 'scroll':
            scroll = max(0, min(s['y'], rec['frames'][cur]['h'] - H))
        elif s['t'] == 'note':
            need[cur] = max(need[cur], s['box']['y'] + s['box']['h'] + 40)
        need[cur] = max(need[cur], scroll + H)
    out = ROOT / 'films' / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*.webp'):
        old.unlink()
    frames = []
    for i, fr in enumerate(rec['frames']):
        im = Image.open(SRC / name / fr['src']).convert('RGB')
        h = min(im.height, need[i])
        im.crop((0, 0, im.width, h)).save(out / fr['src'], 'WEBP', quality=78, method=6)
        frames.append(dict(src=f"{name}/{fr['src']}", h=h))
    film = dict(extra, frames=frames, steps=rec['steps'])
    (ROOT / 'films' / f'{name}.json').write_text(json.dumps(film, separators=(',', ':')), encoding='utf8')
    size = sum(p.stat().st_size for p in out.glob('*.webp'))
    print(f'{name}: {len(frames)} frames, {size / 1024:.0f} KB, {sum(s["t"] == "note" for s in rec["steps"])} notes')
