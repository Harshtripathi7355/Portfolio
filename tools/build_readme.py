"""Draws the images used by github-profile/README.md (light and dark).
Run from the repo root: uv run --with fonttools --with numpy --with pillow python tools/build_readme.py
Text is drawn as outlines because GitHub does not load web fonts inside images."""
import base64, gzip, io, json, os, re, tempfile, urllib.request
import numpy as np
from PIL import Image
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = 'github-profile/'
THEMES = {
    'light': dict(ink='#14203d', muted='#55617a', accent='#ee6a1f', map='#35497a', rule='#d3d9e4', map_a=.62),
    'dark': dict(ink='#eef1f7', muted='#a4aec1', accent='#ff8b42', map='#7f95c4', rule='#333d52', map_a=.6),
}

# ---------- type ----------
def font(family, weight):
    path = os.path.join(tempfile.gettempdir(), f'{family}-{weight}.ttf')
    if not os.path.exists(path):
        css = urllib.request.urlopen(f'https://api.fontshare.com/v2/css?f[]={family}@{weight}').read().decode()
        urllib.request.urlretrieve('https:' + re.search(r"//[^']+\.ttf", css)[0], path)
    f = TTFont(path)
    return f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm

DISPLAY, BODY, BODY_M = font('clash-grotesk', 600), font('switzer', 400), font('switzer', 500)

def width(s, f, size):
    return sum(f[1][f[2][ord(c)]].width for c in s) * size / f[3]

def text(s, f, size, x, y, fill, anchor='start'):
    _, glyphs, cmap, upm = f
    k = size / upm
    if anchor == 'middle': x -= width(s, f, size) / 2
    pen = SVGPathPen(glyphs, lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for c in s:
        g = glyphs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

# ---------- banner ----------
W, H, SECS = 840, 340, 48
SIDE, MX, MY = 560, 352, -118            # the square map, placed so the centre of Delhi sits on the right
meta = json.load(open('data/buses.json'))
raw = np.frombuffer(gzip.decompress(open('data/buses.bin', 'rb').read()), 'u1')
d = raw.reshape(2, -1).T.copy().view('<i2').reshape(2, meta['n'], meta['frames'])
A = np.cumsum(d.astype('i4'), axis=2)

def buses(limit=130):
    out = []
    for m in range(meta['n']):
        seen = np.where(A[0, m] > 0)[0]
        if len(seen) < meta['frames'] * .97: continue
        k = np.arange(0, meta['frames'], 2)
        x, y = (np.interp(k, seen, A[a, m, seen]) / 4096 * SIDE + o for a, o in ((0, MX), (1, MY)))
        r = np.hypot((x - 640) / 190, (y - 170) / 165)
        if (r < 1).mean() > .97 and np.ptp(x) + np.ptp(y) > 40: out.append((x, y))
        if len(out) == limit: break
    return out

BUSES = buses()

def road_png(colour, alpha):
    a = np.asarray(Image.open('data/delhi.png').getchannel('A').resize((800, 800), Image.LANCZOS)).astype(float)
    yy, xx = np.mgrid[0:800, 0:800] * SIDE / 800
    r = np.hypot((xx + MX - 640) / 215, (yy + MY - 170) / 185)      # fade into whatever page colour is behind
    a = a * np.clip((1 - r) / .42, 0, 1) * alpha
    a = (np.round(a / 17) * 17).clip(0, 255).astype('u1')
    im = Image.new('RGBA', (800, 800), colour); im.putalpha(Image.fromarray(a))
    b = io.BytesIO(); im.quantize(32, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode()

def clock(minute):
    h = minute // 60
    return f'{(h - 1) % 12 + 1}:{minute % 60:02d} {"AM" if h < 12 else "PM"}'

def banner(t):
    start = 15 * 60 + 10; span = (meta['frames'] - 1) * 2
    ticks = [(0, start)] + [((m - start) / span, m) for m in range(15 * 60 + 20, start + span, 10)]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Harsh Tripathi. I build data pipelines on India’s public data.">',
         '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.run{display:none}.still{display:inline}}</style>',
         f'<image x="{MX}" y="{MY}" width="{SIDE}" height="{SIDE}" href="data:image/png;base64,{road_png(t["map"], t["map_a"])}"/>']
    still = []
    o.append(f'<g class="run" fill="{t["accent"]}"><animate attributeName="opacity" dur="{SECS}s" repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.02;.98;1"/>')
    for x, y in BUSES:
        v = ';'.join(f'{a:.1f} {b:.1f}' for a, b in zip(x, y))
        o.append(f'<circle r="2.4"><animateTransform attributeName="transform" type="translate" dur="{SECS}s" repeatCount="indefinite" values="{v}"/></circle>')
        still.append(f'<circle r="2.4" cx="{x[75]:.1f}" cy="{y[75]:.1f}"/>')
    o.append(f'</g><g class="still" fill="{t["accent"]}">{"".join(still)}</g>')
    o.append(text('Harsh', DISPLAY, 82, 0, 92, t['ink'])); o.append(text('Tripathi', DISPLAY, 82, 0, 170, t['ink']))
    o.append(text('I build data pipelines on', BODY, 25, 2, 218, t['muted'])); o.append(text('India’s public data.', BODY, 25, 2, 250, t['muted']))
    o.append('<g class="run">')
    for i, (a, m) in enumerate(ticks):
        b = ticks[i + 1][0] if i + 1 < len(ticks) else 1
        vals, keys = ('1;0', f'0;{b:.4f}') if i == 0 else ('0;1', f'0;{a:.4f}') if b == 1 else ('0;1;0', f'0;{a:.4f};{b:.4f}')
        o.append(f'<g opacity="0"><animate attributeName="opacity" calcMode="discrete" dur="{SECS}s" repeatCount="indefinite" values="{vals}" keyTimes="{keys}"/>{text(clock(m), DISPLAY, 25, 2, 314, t["accent"])}</g>')
    o.append(f'</g><g class="still">{text(clock(start + 300), DISPLAY, 25, 2, 314, t["accent"])}</g>')
    o.append(text('Real Delhi buses, 14 Dec 2026', BODY, 18, 112, 313, t['muted']))
    return ''.join(o) + '</svg>'

# ---------- tech stack: four stages, one dot of data passing through them ----------
ICONS = json.load(open('tools/icons.json'))
STACK = [
    ('Collect', [('python', 'Python', '#3776ab', '#6aa9dc'), ('apachekafka', 'Kafka', '#231f20', '#eef1f7'), ('apacheairflow', 'Airflow', '#017cee', '#45a3ff')]),
    ('Process', [('apachespark', 'Spark', '#e25a1c', '#f47a42'), ('dbt', 'dbt', '#ff694b', '#ff8068'), ('pandas', 'Pandas', '#150458', '#b9aef0')]),
    ('Store', [('delta', 'Delta Lake', '#00859b', '#3cc3d6'), ('duckdb', 'DuckDB', '#1f1f1f', '#fff000'), ('apacheparquet', 'Parquet', '#2b86cc', '#50abf1')]),
    ('Ship', [('docker', 'Docker', '#1d7fd6', '#4aa8f7'), ('githubactions', 'Actions', '#2088ff', '#58a6ff'), ('streamlit', 'Streamlit', '#e8403f', '#ff6b6b')]),
]

def stage(i, t, dark):
    name, tools = STACK[i]
    w, x0, x1 = 400, 16 + width(name, DISPLAY, 22), 384
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 148" role="img" aria-label="{name}: {", ".join(x[1] for x in tools)}">',
         '<style>@media (prefers-reduced-motion:reduce){.run{display:none}}</style>',
         text(name, DISPLAY, 22, 0, 30, t['ink']),
         f'<path d="M{x0:.0f} 23H{x1}" stroke="{t["rule"]}" stroke-width="1.5"/>']
    a, b = i / 4, (i + 1) / 4
    keys = sorted({0, a, b, 1})
    pos = ';'.join(f'{x0 if k <= a else x1:.0f} 23' for k in keys)
    ks = ';'.join(f'{k:g}' for k in keys)
    on = {0: ('1;0', '0;.25'), 3: ('0;1', '0;.75')}.get(i, ('0;1;0', f'0;{a:g};{b:g}'))
    o.append(f'<circle class="run" r="4.5" fill="{t["accent"]}" opacity="0"><animateTransform attributeName="transform" type="translate" dur="8s" repeatCount="indefinite" values="{pos}" keyTimes="{ks}"/>'
             f'<animate attributeName="opacity" calcMode="discrete" dur="8s" repeatCount="indefinite" values="{on[0]}" keyTimes="{on[1]}"/></circle>')
    for j, (slug, label, light, dk) in enumerate(tools):
        cx = 52 + j * 138
        thick = f' stroke="{dk if dark else light}" stroke-width=".55"' if slug == 'apacheairflow' else ''  # its lines are too thin at this size
        o.append(f'<path transform="translate({cx - 21} 54) scale(1.75)" fill="{dk if dark else light}" fill-rule="evenodd"{thick} d="{ICONS[slug]}"/>')
        o.append(text(label, BODY_M, 17, cx, 124, t['muted'], 'middle'))
    return ''.join(o) + '</svg>'

for name, t in THEMES.items():
    files = {f'banner-{name}.svg': banner(t)}
    files |= {f'stack-{i + 1}-{name}.svg': stage(i, t, name == 'dark') for i in range(4)}
    for f, s in files.items():
        open(OUT + f, 'w', encoding='utf8', newline='\n').write(s)
        print(f, len(s) // 1024, 'KB')
print(len(BUSES), 'buses')
