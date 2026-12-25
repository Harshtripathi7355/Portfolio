"""Builds index.html and the four project pages. Run from the repo root: python tools/build_pages.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / 'tools/charts.json').read_text(encoding='utf8'))
ON_ROAD = json.loads((ROOT / 'data/buses.json').read_text())['onRoad'][70]
MAIL = 'harshtripathi02325@gmail.com'
GITHUB = 'https://github.com/Harshtripathi7355'
LINKEDIN = 'https://www.linkedin.com/in/harsh-tripathi-49b869360/'
ICONS = json.loads((ROOT / 'tools/icons.json').read_text())

# ---------- charts ----------

def stop_chart():
    """Every bus of route 971 at one stop, 4 PM to 9 PM. Close followers are marked."""
    marks = ''.join(f'<i{" class=\"close\"" if g < 3 else ""} style="--x:{m / 300:.4f}"></i>' for m, g in zip(D['stop']['minutes'], D['stop']['gaps']))
    return (f'<div class="stop" role="img" aria-label="22 buses at Rajeev Nagar between 4 PM and 9 PM. Most come in groups, and one gap lasts 64 minutes.">{marks}'
            '<span class="stop__gap" style="--from:.3583;--to:.5733">64 min, no bus</span></div>'
            '<p class="ticks" aria-hidden="true"><span>4 PM</span><span>5 PM</span><span>6 PM</span><span>7 PM</span><span>8 PM</span><span>9 PM</span></p>')

def price_chart():
    return ('<div class="bars"><p><span>Shujalpur</span><b>₹2,786</b></p><i style="--v:.839"></i>'
            '<p><span>Ichhawar, 49 km away</span><b>₹3,320</b></p><i class="hot" style="--v:1"></i></div>')

def air_chart():
    top, w, h = 110, 1440, 340
    def path(v):
        s, pen = '', False
        for i, y in enumerate(v):
            if y is None:
                pen = False
                continue
            s += ('L' if pen else 'M') + f'{(i + .5) * 10:g} {h - y / top * h:.1f}'
            pen = True
        return s
    grid = ''.join(f'<path class="g" d="M0 {h - y / top * h:.1f}H{w}"/>' for y in (0, 50, 100))
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="The Pusa sensor stays at exactly 43.9 from 28 to 31 August 2024, while the middle value for the city moves between 9 and 59">'
            f'<rect class="flag" x="395" y="0" width="670" height="{h}"/>{grid}<path class="city" d="{path(D["pusa"]["city"])}"/><path class="pusa" d="{path(D["pusa"]["pusa"])}"/></svg>')

def fed_chart():
    return ('<div class="bars"><p><span>Common method (AutoGM)</span><b>40%</b></p><i style="--v:.4"></i>'
            '<p><span>FedGuard</span><b>0.4%</b></p><i class="hot" style="--v:.004"></i></div>')

# ---------- full-size versions for the project pages ----------

BUS_FIG = f'''<figure class="figure">
  <h2>One stop, one evening</h2>
  <p class="figure__lead">Each line is a bus on route 971 at Rajeev Nagar, 14 December 2026. Four came within 3 minutes. Later, none came for 64 minutes.</p>
  {stop_chart()}
  <figcaption class="key"><span class="k k--ink">Bus</span><span class="k k--hot">Bus less than 3 minutes behind another</span></figcaption>
</figure>'''

CROPS = ['Wheat', 'Cotton', 'Mustard', 'Maize', 'Onion']
MANDI_FIG = f'''<figure class="figure trade">
  <h2>Pick a crop</h2>
  <p class="figure__lead">Real prices from December 2026, for 100 kg (one quintal).</p>
  <form hidden><fieldset><legend class="visually-hidden">Crop</legend>{"".join(f'<label><input type="radio" name="crop" value="{c}"{" checked" if c == "Wheat" else ""}><span>{c}</span></label>' for c in CROPS)}</fieldset></form>
  <div class="bars" aria-live="polite">
    <p><span data-f="from">Shujalpur</span><b data-f="own">₹2,786</b></p><i data-bar></i>
    <p><span><span data-f="to">Ichhawar</span>, <span data-f="km">49.4 km</span> away</span><b data-f="best">₹3,320</b></p><i class="hot" style="--v:1"></i>
  </div>
  <figcaption><b><span data-f="gain">₹499</span> more</b> after about <span data-f="cost">₹35</span> for transport. Prices of <span data-f="date">17 Dec 2026</span>.</figcaption>
</figure>'''

AIR_FIG = f'''<figure class="figure">
  <h2>A sensor that got stuck</h2>
  <p class="figure__lead">In August 2024 the Pusa sensor showed 43.9 for 67 hours. Other sensors in the city kept changing.</p>
  <p class="key"><span class="k k--ink">Pusa sensor</span><span class="k k--blue">Middle value of all stations</span><span class="k k--flag">Marked as stuck</span></p>
  <div class="plot">{air_chart()}<span class="plot__y" style="--y:.455">50</span><span class="plot__y" style="--y:.909">100</span><span class="plot__cursor" hidden></span></div>
  <p class="ticks ticks--days" aria-hidden="true"><span>27 Aug</span><span>28</span><span>29</span><span>30</span><span>31</span><span>1 Sep</span></p>
  <figcaption class="plot__read">PM2.5 (fine dust) in µg/m³. Move over the chart to read any hour.</figcaption>
  <script type="application/json" id="pusa">{json.dumps(D["pusa"], separators=(",", ":"))}</script>
</figure>'''

FED_FIG = f'''<figure class="figure">
  <h2>Honest computers that were ignored</h2>
  <p class="figure__lead">Lower is better. Ten computers, with three different levels of privacy.</p>
  {fed_chart()}
  <figcaption>Both methods were about equally accurate in this test.</figcaption>
</figure>'''

# ---------- projects ----------

PROJECTS = [
    dict(slug='delhi-bus', name='Delhi Bus Reliability', kind='Live data pipeline', year='2026', team='Harsh', status='Working, based on 36.5 hours of data',
         repo=f'{GITHUB}/Delhi-Bus-Reliability', card=stop_chart(), note='22 buses at one stop, one evening. Orange means right behind another bus.',
         line='Delhi’s buses come in groups. I measured how much longer that makes people wait.',
         tools=['Kafka', 'Spark Streaming', 'dbt', 'DuckDB', 'Docker'], figure=BUS_FIG,
         problem='Delhi’s buses share their location all day. But nobody tells you how long you will really wait at a stop, and there is no timetable good enough to compare with.',
         steps=[('Save', 'A script saves the live GPS feed every 15 seconds.'),
                ('Clean', 'Spark removes repeated and wrong positions. Bad rows are kept in a separate queue.'),
                ('Measure', 'For every stop, I find when each bus passed and how long the gap was.'),
                ('Show', 'dbt turns the gaps into a score for each route. A Streamlit app shows it.')],
         results=[('1.96×', 'the wait, compared with the same buses spaced evenly'), ('693,013', 'gaps between buses measured'), ('27.2%', 'of gaps were longer than 30 minutes')],
         learned=['The speed value in the feed was wrong. It went down when buses went faster, so I work out speed from the positions.',
                  'I first guessed which routes belong together. The guess was wrong for 470 of 2,103 groups. Now I use the official route list.'],
         limits='The data covers parts of three days in December. It has cluster buses only, not DTC’s own buses.'),
    dict(slug='mandi-pulse', name='Mandi Pulse', kind='Crop price pipeline', year='2026', team='Harsh', status='Complete',
         repo=f'{GITHUB}/mandi-pulse', card=price_chart(), note='Wheat price for 100 kg, 17 December 2026',
         line='Shows farmers which nearby market pays more for their crop.',
         tools=['dbt', 'DuckDB', 'Airflow', 'Python', 'Streamlit'], figure=MANDI_FIG,
         problem='The government shares crop prices from markets (mandis) every day, but the daily feed does not keep old prices. The same market is also spelled in many ways, so prices are hard to compare.',
         steps=[('Save', 'A script saves the day’s prices twice a day. Older prices back to January 2024 are loaded too.'),
                ('Match', 'Different spellings of one market are joined. A person checks the unsure ones.'),
                ('Clean', 'Wrong rows, like a price of zero, go to a separate table with the reason.'),
                ('Compare', 'For each crop, it finds a better price within 50 km and takes away the transport cost.')],
         results=[('3.84 million', 'price rows processed'), ('7,309 to 4,223', 'market names, after joining spellings'), ('97.8%', 'of automatic name matches were right, in a test of 200 pairs')],
         learned=['Do not delete bad data. 15,938 wrong rows are kept aside, so anyone can check why they were removed.',
                  'The price service blocks computers outside India, so the script that saves prices runs on a computer here.'],
         limits='Transport cost is an estimate of ₹0.70 per quintal per km. Loading and market fees are not included, and some market locations are approximate.'),
    dict(slug='airtrust', name='AirTrust', kind='Data quality checks', year='2026', team='Harsh', status='In progress',
         repo=f'{GITHUB}/AQI-Trust-Index', card=air_chart(), note='One sensor stuck at 43.9 for 67 hours',
         line='Finds air-quality sensors in Delhi that are giving wrong readings.',
         tools=['PySpark', 'Delta Lake', 'Great Expectations', 'DuckDB'], figure=AIR_FIG,
         problem='Air-quality numbers come from machines, and machines break. A stuck sensor keeps sending numbers that look normal, so nobody notices.',
         steps=[('Load', 'Three years of readings from Delhi NCR are loaded with Spark.'),
                ('Check', 'Great Expectations stops the load if the data looks broken.'),
                ('Find', 'Rules look for stuck values, impossible values, gaps and slow drift.'),
                ('Explain', 'Every mark says which rule caught it and why.')],
         results=[('93.4 million', 'readings processed'), ('62', 'stations in Delhi NCR'), ('9', 'rules for finding faults')],
         learned=['The time label was wrong. The data said UTC, but the sun was strongest at 12, so it was already Indian time. Changing it would have put about 23% of readings on the wrong day.',
                  'Some stations send one value for a whole hour. That is normal, so the stuck-sensor rule has to know each station.'],
         limits='The trust score and the AQI comparison are built but have not run on all the data yet. There is no official list of broken sensors to check my results against.'),
    dict(slug='fedguard', name='FedGuard', kind='Private machine learning', year='2026', team='Team of five', status='Complete',
         repo='https://github.com/mayanksharma7804/FedGuard01', card=fed_chart(), note='Honest computers ignored, lower is better',
         line='Lets computers learn to spot network attacks together, without sharing private data.',
         tools=['PyTorch', 'Opacus', 'Flower', 'Python'], figure=FED_FIG,
         problem='To protect private data, each computer adds random noise to what it sends. The usual safety check sees that noise, thinks the computer is an attacker, and ignores it.',
         steps=[('Train', 'Each computer trains on its own data. The data never leaves it.'),
                ('Hide', 'Noise is added to the update, so private details cannot be read from it.'),
                ('Check', 'FedGuard works out how much noise to expect. Only the extra difference looks suspicious.'),
                ('Combine', 'The updates are joined into one shared model.')],
         results=[('0.4%', 'of honest computers ignored, against 40% with AutoGM'), ('Within 1%', 'of the real noise, when FedGuard predicts it'), ('207', 'test runs, all in the repository')],
         learned=['A safety check must know about privacy noise. Without that, it punishes the people who ask for the most privacy.',
                  'One test is not enough. We ran every main test three times with different starting points.'],
         limits='FedGuard does not win every time. When 40% of the computers are attackers, every method we tried fails, including ours.'),
]

# ---------- shared page parts ----------

TOGGLE = '''<button class="theme" type="button" role="switch" aria-checked="false" aria-label="Dark theme" hidden><span class="theme__knob"><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6 19 19M19 5l-1.4 1.4M6.4 17.6 5 19"/></svg><svg class="moon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg></span></button>'''
CODE = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/></svg>'

def svg(d, **kw):
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
COPY = svg('<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>')
LINKED = svg('<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2zM4 6a2 2 0 1 0 0-4 2 2 0 0 0 0 4z"/>')
DOC = svg('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>')
ARROW = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def count(v):
    """Numbers that can count up: one number, then words. Anything else is shown as it is."""
    import re
    m = re.fullmatch(r'([\d,]*\.?\d+)(\D*)', v)
    return f'<b data-count="{m[1]}">{v}</b>' if m else f'<b>{v}</b>'

def page(title, desc, main, up=''):
    home = up or './'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<script src="{up}theme.js"></script>
<link rel="preconnect" href="https://api.fontshare.com">
<link href="https://api.fontshare.com/v2/css?f[]=clash-grotesk@500,600&display=swap" rel="stylesheet">
<link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}site.css">
<script src="{up}main.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav">
  <div class="container nav__in">
    <a class="wordmark" href="{home}">Harsh Tripathi</a>
    <nav aria-label="Primary">
      <ul class="nav__links">
        <li><a href="{up and home}#projects">Projects</a></li>
        <li><a href="{up and home}#stack">Tools</a></li>
        <li><a href="{up and home}#about">About</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </nav>
    <div class="nav__end">{TOGGLE}<a class="btn btn--small" href="{up}resume/">Resume</a></div>
  </div>
</header>
<main id="main">
{main}
</main>
<footer id="contact" class="foot">
  <div class="container">
    <div class="contact">
      <h2>Let’s talk about data</h2>
      <p class="contact__line">If you need a data engineer, write to me.</p>
      <div class="contact__row">
        <a class="contact__mail" href="mailto:{MAIL}">{MAIL}</a>
        <button class="btn btn--glass copy" type="button" data-copy="{MAIL}" hidden>{COPY}<span>Copy email</span></button>
      </div>
      <p class="contact__links"><a class="btn btn--glass" href="{GITHUB}">{CODE}GitHub</a><a class="btn btn--glass" href="{LINKEDIN}">{LINKED}LinkedIn</a><a class="btn btn--glass" href="{up}resume/">{DOC}Resume</a></p>
      <p class="contact__src">Data: bus positions from Delhi Transport Stack. Crop prices from Agmarknet, via data.gov.in. Air readings from CPCB, via the <a href="https://github.com/Vonter/india-cpcb-aqi">india-cpcb-aqi</a> dataset (ODbL).</p>
      <p class="contact__name" aria-hidden="true">Harsh Tripathi</p>
    </div>
  </div>
</footer>
</body>
</html>
'''

def card(p, i):
    tags = ''.join(f'<li>{t}</li>' for t in p['tools'][:4])
    return f'''      <article class="card reveal{" card--wide" if i in (0, 3) else ""}" style="--i:{i % 2}">
        <div class="card__top"><p class="card__kind">{p["kind"]}</p><span class="card__go" aria-hidden="true">{ARROW}</span></div>
        <div class="card__pic"><div class="card__chart">{p["card"]}</div><p class="card__note">{p["note"]}</p></div>
        <h3><a href="projects/{p["slug"]}/">{p["name"]}</a></h3>
        <p class="card__line">{p["line"]}</p>
        <div class="card__foot"><ul class="tags" aria-label="Tools">{tags}</ul><a class="card__code" href="{p["repo"]}" aria-label="{p["name"]} code on GitHub">{CODE}Code</a></div>
      </article>'''

STACK = [
    ('Collect', 'Get the data in, on time.', [('python', 'Python'), ('apachekafka', 'Kafka'), ('apacheairflow', 'Airflow')]),
    ('Process', 'Clean it, join it, shape it.', [('apachespark', 'Spark'), ('dbt', 'dbt'), ('pandas', 'Pandas')]),
    ('Store', 'Keep it fast to read.', [('delta', 'Delta Lake'), ('duckdb', 'DuckDB'), ('apacheparquet', 'Parquet')]),
    ('Ship', 'Test it, run it, show it.', [('docker', 'Docker'), ('githubactions', 'GitHub Actions'), ('streamlit', 'Streamlit')]),
]
def stage(i, name, line, tools):
    tiles = ''.join(f'<li class="tool" style="--brand:var(--brand-{slug})"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="{ICONS[slug]}"/></svg><span>{label}</span></li>' for slug, label in tools)
    return f'''        <li class="stage reveal" style="--i:{i}">
          <h3><span class="stage__n">{i + 1}</span>{name}</h3>
          <p>{line}</p>
          <ul class="tools">{tiles}</ul>
        </li>'''
STAGES = '\n'.join(stage(i, *x) for i, x in enumerate(STACK))

HOME = f'''  <section class="hero">
    <div class="map"><div class="map__roads" role="img" aria-label="Map of Delhi’s roads, drawn only from bus GPS positions"></div><canvas aria-hidden="true"></canvas></div>
    <div class="container hero__in">
      <h1>Delhi, drawn by its own buses</h1>
      <p class="hero__line">Hi, I’m Harsh Tripathi, a data engineer. I saved the live GPS data of Delhi’s buses, and it drew this map.</p>
      <div class="actions">
        <a class="btn btn--primary" href="#projects">See my projects</a>
        <a class="btn" href="resume/">Read my resume</a>
      </div>
      <p class="hero__note">Real bus positions from 14 December 2026. 1,300 buses shown.</p>
      <div class="clock" hidden>
        <button type="button" class="clock__time" aria-label="Pause the buses"></button>
        <p class="clock__count"><b>{ON_ROAD:,}</b> buses on the road</p>
        <p class="clock__hint"></p>
      </div>
    </div>
  </section>

  <section class="numbers" aria-label="Some numbers from my projects">
    <ul class="container numbers__in">
      <li class="reveal" style="--i:0">{count("93.4M")}<span>air readings checked</span></li>
      <li class="reveal" style="--i:1">{count("3.84M")}<span>crop price rows cleaned</span></li>
      <li class="reveal" style="--i:2">{count("693,013")}<span>gaps between buses measured</span></li>
      <li class="reveal" style="--i:3">{count("207")}<span>privacy test runs</span></li>
    </ul>
  </section>

  <section id="projects" class="projects">
    <div class="container">
      <div class="head reveal">
        <h2>Projects</h2>
        <p>Four projects, all built on real data. Open one to see the problem, how it works and what I found.</p>
      </div>
      <div class="cards">
{chr(10).join(card(p, i) for i, p in enumerate(PROJECTS))}
      </div>
    </div>
  </section>

  <section id="stack" class="stack">
    <div class="container">
      <div class="head reveal">
        <h2>My tools</h2>
        <p>Data goes through four steps. These are the tools I use for each one.</p>
      </div>
      <ol class="stages">
{STAGES}
      </ol>
    </div>
  </section>

  <section id="about" class="about">
    <div class="container about__in">
      <div class="about__me reveal">
        <h2>About me</h2>
        <p>I am a final-year computer science student. I like taking messy public data and turning it into something people can trust and use.</p>
        <p>Every project here starts with the raw data. I check it first, then build, and I write down what still does not work.</p>
      </div>
      <dl class="profile reveal" style="--i:1">
        <div><dt>Degree</dt><dd>B.Tech, Computer Science, CGPA 7.81</dd></div>
        <div><dt>College</dt><dd>Ajay Kumar Garg Engineering College, Ghaziabad</dd></div>
        <div><dt>Years</dt><dd>October 2023 to May 2027</dd></div>
        <div><dt>Based in</dt><dd>Delhi, India</dd></div>
        <div><dt>Courses</dt><dd>Python Programming (Infosys), Full-Stack Web Development (Udemy), Artificial Intelligence (PBEL)</dd></div>
      </dl>
    </div>
  </section>'''

def project(p, nxt):
    steps = ''.join(f'<li class="reveal" style="--i:{i}"><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(p['steps']))
    results = ''.join(f'<li class="reveal" style="--i:{i}">{count(a)}<span>{b}</span></li>' for i, (a, b) in enumerate(p['results']))
    learned = ''.join(f'<p>{x}</p>' for x in p['learned'])
    return f'''  <article class="project">
    <header class="container project__top">
      <a class="back" href="../../#projects">All projects</a>
      <div class="project__title">
        <h1>{p["name"]}</h1>
        <p class="project__line">{p["line"]}</p>
        <a class="btn btn--primary" href="{p["repo"]}">{CODE}View code on GitHub</a>
      </div>
      <dl class="facts profile">
        <div><dt>Type</dt><dd>{p["kind"]}</dd></div>
        <div><dt>Year</dt><dd>{p["year"]}</dd></div>
        <div><dt>Made by</dt><dd>{p["team"]}</dd></div>
        <div><dt>Status</dt><dd>{p["status"]}</dd></div>
        <div><dt>Tools</dt><dd>{", ".join(p["tools"])}</dd></div>
      </dl>
    </header>
    <div class="container">{p["figure"]}</div>
    <div class="container story">
      <section><h2>The problem</h2><div><p class="big">{p["problem"]}</p></div></section>
      <section><h2>How it works</h2><ol class="steps">{steps}</ol></section>
      <section><h2>Results</h2><ul class="results">{results}</ul></section>
      <section><h2>What I learned</h2><div>{learned}</div></section>
      <section><h2>What it cannot do yet</h2><div><p>{p["limits"]}</p></div></section>
    </div>
    <div class="container"><a class="next" href="../{nxt["slug"]}/"><span><span>Next project</span><b>{nxt["name"]}</b></span><span class="card__go" aria-hidden="true">{ARROW}</span></a></div>
  </article>'''

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')

write(ROOT / 'index.html', page('Harsh Tripathi, Data Engineer', 'Harsh Tripathi is a data engineer in Delhi. See his projects on bus, crop price and air-quality data.', HOME))
for i, p in enumerate(PROJECTS):
    write(ROOT / 'projects' / p['slug'] / 'index.html',
          page(f'{p["name"]}, a project by Harsh Tripathi', p['line'], project(p, PROJECTS[(i + 1) % len(PROJECTS)]), '../../'))
print('built', 1 + len(PROJECTS), 'pages')
