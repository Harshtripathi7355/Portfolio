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
            '<p class="ticks" aria-hidden="true"><span>4 pm</span><span>5 pm</span><span>6 pm</span><span>7 pm</span><span>8 pm</span><span>9 pm</span></p>')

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

AIR_LIVE = 'https://harshtripathi7355.github.io/AQI-Trust-Index/'

PROJECTS = [
    dict(slug='mandi-pulse', num='01', name='Mandi Pulse', kind='Batch data pipeline', year='2026', team='Harsh', status='Complete',
         repo=f'{GITHUB}/mandi-pulse', film='mandi', poster='mandi/f07.webp',
         poster_alt='The Mandi Pulse app: onion at Azadpur, Delhi sells for ₹1,938, while Sonepat, 32 km away, pays ₹3,000.',
         film_cap='The real app, recorded on my laptop. It finds a better mandi for onion near Azadpur, Delhi.',
         line='Tells a farmer which nearby mandi pays more for the same crop, after the cost of getting there.',
         stats=[('3.76M', 'clean price rows'), ('1,090', 'days of prices saved'), ('₹1,040', 'extra per quintal, in the example')],
         tools=['Python', 'dbt', 'DuckDB', 'Airflow', 'Streamlit'], figure=MANDI_FIG, card=price_chart(),
         problem='The government shares crop prices from markets (mandis) every day, but the daily feed forgets old prices. The same market is also spelled in many ways, so prices are hard to compare.',
         steps=[('Save', 'A script saves the day’s prices twice a day. Older prices back to January 2024 are loaded too.'),
                ('Match', 'Different spellings of one market are joined. Pairs the computer is unsure about wait for a person.'),
                ('Clean', 'Wrong rows, like a price of zero, go to a separate table with the reason. Nothing is deleted.'),
                ('Compare', 'For each crop, it finds a better price within 50 km and takes away the transport cost.')],
         results=[('3.76 million', 'clean price rows, from 3.91 million saved'), ('7,390 to 4,299', 'market names, after joining spellings'), ('97.8%', 'of automatic name matches were right, in a test of 200 pairs')],
         learned=['Do not delete bad data. 15,938 wrong rows are kept aside, so anyone can check why they were left out.',
                  'The price service blocks computers outside India, so the script that saves prices has to run on a computer here.'],
         limits='Transport cost is an estimate of ₹0.70 per quintal per km. Loading and market fees are not included. 2,265 pairs of market names still wait for a person to check them, and some market locations are approximate.'),
    dict(slug='airtrust', num='02', name='AirTrust', kind='Data quality pipeline', year='2026', team='Harsh', status='Complete, with a live site',
         repo=f'{GITHUB}/AQI-Trust-Index', live=AIR_LIVE, film='aqi', poster='aqi/f05.webp',
         poster_alt='The AirTrust app: two weeks of PM10 readings at DTU, Delhi, with broken readings marked in red.',
         film_cap='The real dashboard, recorded on my laptop. The project also has a live website.',
         line='Checks whether Delhi’s air-quality sensors can be trusted, and what changes when the broken readings are left out.',
         stats=[('93.4M', 'air readings checked'), ('2.64%', 'of days change their AQI label'), ('85%', 'of flags were right in a blind check')],
         tools=['PySpark', 'Delta Lake', 'Great Expectations', 'DuckDB', 'Streamlit'], figure=AIR_FIG, card=air_chart(),
         problem='Air-quality numbers come from machines, and machines break. A stuck sensor keeps sending numbers that look normal, so nobody notices, and the city’s AQI is built on them.',
         steps=[('Load', 'Three years of readings from 62 stations in Delhi NCR are loaded with Spark into Delta tables.'),
                ('Check', 'A Great Expectations contract stops the load if the data looks broken.'),
                ('Find', 'Nine rules look for stuck values, impossible values, sudden spikes, gaps and slow drift.'),
                ('Score', 'Every station gets a trust score, and the AQI is worked out again from trusted readings only.')],
         results=[('262,167', 'readings flagged, about 0.28% of all'), ('1,539 to 37', 'days that got a better AQI label, against a worse one'), ('75', 'automatic tests, all passing')],
         learned=['The time label was wrong. The data said UTC, but it was already Indian time. Changing it would have put about 23% of readings on the wrong day.',
                  'Most broken readings are too high, not too low, so they do not cancel out. The raw AQI looks a little worse than the air really was.'],
         limits='The blind check was labelled by an AI model, not by a person, so it catches clear mistakes but cannot prove a rule is right. Two slow-drift rules could not be checked this way.'),
    dict(slug='delhi-bus', num='03', name='Delhi Bus Reliability', kind='Streaming data pipeline', year='2026', team='Harsh', status='Complete',
         repo=f'{GITHUB}/Delhi-Bus-Reliability', film='bus', poster='bus/f02.webp',
         poster_alt='The Delhi Bus Reliability app: the report card for route 764UP, best in the evening peak, worst at night.',
         film_cap='The real app, recorded on my laptop. It scores route 764UP for every time of day.',
         line='Delhi’s buses often come in groups, then not at all. I measured how much longer that makes people wait.',
         stats=[('1.86×', 'longer wait than evenly spaced buses'), ('7.0M', 'gaps between buses measured'), ('156', 'hours of live GPS recorded')],
         tools=['Kafka', 'Spark Streaming', 'dbt', 'DuckDB', 'Airflow', 'Docker'], figure=BUS_FIG, card=stop_chart(),
         problem='Delhi’s buses share their location all day. But nobody tells you how long you will really wait at a stop, and the timetable does not match what the buses do.',
         steps=[('Save', 'A recorder saves the live GPS feed every 15 seconds and sends it through Kafka.'),
                ('Clean', 'Spark removes repeated and wrong positions. Bad rows go to a separate queue.'),
                ('Measure', 'Each position is placed on the official route. At 6,862 stops I find when each bus passed and how long the gap was.'),
                ('Show', 'dbt turns the gaps into a score for each route. A Streamlit app shows it, and Grafana watches the feed.')],
         results=[('26.8%', 'of gaps were longer than 30 minutes'), ('10.4%', 'of gaps were under 2 minutes: buses arriving in pairs'), ('1,259', 'route directions scored')],
         learned=['The speed value in the feed was wrong. It went down when buses went faster, so I work out speed from the positions.',
                  'I first guessed which routes belong together. The guess was wrong for 470 of 2,103 groups. Now I use the official route list.'],
         limits='It covers eleven days in December, not a whole year, and only cluster buses, not DTC’s own. Only 6.6% of trips match the timetable, so it cannot say if a bus was late. Nobody has stood at a stop to check the times by hand.'),
    dict(slug='fedguard', num='04', name='FedGuard', kind='Private machine learning', year='2026', team='Team of five', status='Complete',
         repo='https://github.com/mayanksharma7804/FedGuard01', card=fed_chart(),
         line='Lets computers learn to spot network attacks together, without sharing private data.',
         stats=[('0.4%', 'honest computers ignored'), ('40%', 'with the usual method'), ('207', 'test runs')],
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

def svg(d):
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
CODE = svg('<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>')
COPY = svg('<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>')
LINKED = svg('<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2zM4 6a2 2 0 1 0 0-4 2 2 0 0 0 0 4z"/>')
DOC = svg('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>')
GLOBE = svg('<circle cx="12" cy="12" r="9"/><path d="M12 3a13.5 13.5 0 0 0 0 18 13.5 13.5 0 0 0 0-18M3 12h18"/>')
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'
ARROW = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def count(v):
    """Numbers that can count up: one number, then words. Anything else is shown as it is."""
    import re
    m = re.fullmatch(r'([\d,]*\.?\d+)(\D*)', v)
    return f'<b data-count="{m[1]}">{v}</b>' if m else f'<b>{v}</b>'

def page(title, desc, main, up=''):
    home = up or './'
    films = '<script src="' + up + 'film.js" defer></script>\n' if 'data-film' in main else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#f6f4ef" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1217" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<script src="{up}theme.js"></script>
<link rel="preconnect" href="https://api.fontshare.com">
<link href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@700,800&display=swap" rel="stylesheet">
<link href="https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap" rel="stylesheet">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}site.css">
<script src="{up}main.js" defer></script>
{films}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav">
  <div class="container nav__in">
    <a class="wordmark" href="{home}"><span class="wordmark__dot" aria-hidden="true"></span>Harsh Tripathi</a>
    <nav aria-label="Primary">
      <ul class="nav__links">
        <li><a href="{up and home}#work">Work</a></li>
        <li><a href="{up and home}#tools">Tools</a></li>
        <li><a href="{up and home}#about">About</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </nav>
    <div class="nav__end">{TOGGLE}<a class="btn btn--primary btn--small" href="{up}resume/">Resume</a></div>
  </div>
</header>
<main id="main">
{main}
</main>
<footer id="contact" class="foot">
  <div class="container">
    <div class="contact">
      <div class="contact__top">
        <h2>Let’s build something with data</h2>
        <p class="contact__line">I am finishing my B.Tech in May 2027 and looking for data engineering work. Write to me.</p>
      </div>
      <div class="contact__row">
        <a class="contact__mail" href="mailto:{MAIL}">{MAIL}</a>
        <button class="btn btn--glass copy" type="button" data-copy="{MAIL}" hidden>{COPY}<span>Copy email</span></button>
      </div>
      <p class="contact__links"><a class="btn btn--glass" href="{GITHUB}">{CODE}GitHub</a><a class="btn btn--glass" href="{LINKEDIN}">{LINKED}LinkedIn</a><a class="btn btn--glass" href="{up}resume/">{DOC}Resume</a></p>
      <p class="contact__src">Data: bus positions from Delhi Transport Stack. Crop prices from Agmarknet, via data.gov.in. Air readings from CPCB, via the <a href="https://github.com/Vonter/india-cpcb-aqi">india-cpcb-aqi</a> dataset (ODbL). Map tiles in the app recordings © OpenStreetMap contributors, © CARTO.</p>
      <p class="contact__name" aria-hidden="true">Harsh Tripathi</p>
    </div>
  </div>
</footer>
</body>
</html>
'''

def links(p, up=''):
    live = f'<a class="btn btn--accent" href="{p["live"]}">{GLOBE}Open the live site</a>' if p.get('live') else ''
    return f'{live}<a class="btn" href="{p["repo"]}">{CODE}Code on GitHub</a>'

def film(p, up=''):
    live = f'<a class="btn btn--small" href="{p["live"]}">{GLOBE}Live site</a>' if p.get('live') else ''
    return f'''<figure class="film" data-film="{up}films/{p["film"]}.json">
          <div class="film__stage">
            <img class="film__poster" src="{up}films/{p["poster"]}" alt="{p["poster_alt"]}" loading="lazy" width="1280" height="800">
            <button class="film__play" type="button">{PLAY}<span>Watch the app run</span></button>
            <div class="film__end" hidden>
              <p>That was the real app, running on my laptop.</p>
              <div class="film__endlinks"><button class="btn btn--accent btn--small film__replay" type="button">Watch again</button>{live}<a class="btn btn--small" href="{p["repo"]}">{CODE}Code</a></div>
            </div>
          </div>
          <figcaption class="film__cap">{p["film_cap"]}</figcaption>
        </figure>'''

def media(p, up=''):
    if p.get('film'):
        return film(p, up)
    return f'''<figure class="panel">
          <div class="panel__chart">{p["card"]}</div>
          <figcaption>Honest computers that were ignored. Lower is better. Ten computers, three levels of privacy.</figcaption>
        </figure>'''

def chapter(p):
    stats = ''.join(f'<div><dt>{b}</dt><dd>{count(a)}</dd></div>' for a, b in p['stats'])
    chips = ''.join(f'<li>{t}</li>' for t in p['tools'])
    return f'''  <section class="chapter" id="{p["slug"]}" aria-labelledby="{p["slug"]}-h">
    <div class="container chapter__in">
      <div class="chapter__text reveal">
        <p class="chapter__num" aria-hidden="true">{p["num"]}</p>
        <h2 id="{p["slug"]}-h">{p["name"]}</h2>
        <p class="chapter__kind">{p["kind"]}, {p["year"]}{", " + p["team"].lower() if p["team"] != "Harsh" else ""}</p>
        <p class="chapter__line">{p["line"]}</p>
        <dl class="stats">{stats}</dl>
        <ul class="chips" aria-label="Tools">{chips}</ul>
        <div class="chapter__links"><a class="btn btn--primary" href="projects/{p["slug"]}/">Read how it works{ARROW}</a>{links(p)}</div>
      </div>
      <div class="chapter__media reveal" style="--i:1">
        {media(p)}
      </div>
    </div>
  </section>'''

STACK = [
    ('Collect', 'Get the data in, on time.', [('python', 'Python'), ('apachekafka', 'Kafka'), ('apacheairflow', 'Airflow')]),
    ('Process', 'Clean it, join it, shape it.', [('apachespark', 'Spark'), ('dbt', 'dbt'), ('pandas', 'Pandas')]),
    ('Store', 'Keep it fast to read.', [('delta', 'Delta Lake'), ('duckdb', 'DuckDB'), ('apacheparquet', 'Parquet')]),
    ('Ship', 'Test it, run it, show it.', [('docker', 'Docker'), ('githubactions', 'GitHub Actions'), ('streamlit', 'Streamlit')]),
]
def stage(i, name, line, tools):
    tiles = ''.join(f'<li class="tool" style="--brand:var(--brand-{slug})"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="{ICONS[slug]}"/></svg><span>{label}</span></li>' for slug, label in tools)
    return f'''        <li class="stage reveal" style="--i:{i}">
          <p class="stage__n" aria-hidden="true">{i + 1}</p>
          <h3>{name}</h3>
          <p>{line}</p>
          <ul class="tools">{tiles}</ul>
        </li>'''

def spark():
    on = json.loads((ROOT / 'data/buses.json').read_text())['onRoad']
    top, last = max(on), len(on) - 1
    pts = ' '.join(f'{i / last * 200:.1f},{44 - v / top * 40:.1f}' for i, v in enumerate(on))
    return (f'<svg class="spark" viewBox="0 0 200 48" preserveAspectRatio="none" aria-hidden="true"><polyline points="{pts}"/>'
            '<circle class="spark__peak" r="3.4" cx="-10" cy="-10"/><circle class="spark__now" r="3" cx="-10" cy="-10"/></svg>')

CONTENTS = '\n'.join(f'''        <li><a href="#{p["slug"]}"><span class="toc__n">{p["num"]}</span><span class="toc__name">{p["name"]}</span><span class="toc__lead" aria-hidden="true"></span><span class="toc__kind">{p["kind"]}</span>{ARROW}</a></li>''' for p in PROJECTS)

HOME = f'''  <section class="hero">
    <div class="map"><div class="map__roads" role="img" aria-label="Map of Delhi’s roads, drawn only from bus GPS positions"></div><canvas aria-hidden="true"></canvas></div>
    <div class="container hero__in">
      <h1>Delhi, drawn by its own buses</h1>
      <p class="hero__line">Hi, I’m Harsh Tripathi, a data engineer. I recorded the live GPS of Delhi’s buses, and by driving, they drew this map.</p>
      <div class="actions">
        <a class="btn btn--primary" href="#work">See my work{ARROW}</a>
        <a class="btn" href="resume/">{DOC}Resume</a>
      </div>
      <aside class="clock" aria-label="The replay" hidden>
        <button type="button" class="clock__time" aria-label="Pause the buses"></button>
        <p class="clock__count"><b>{ON_ROAD:,}</b> buses on the road</p>
        {spark()}
        <p class="peak"><span>Busiest so far</span><b class="peak__n">0</b><span>at <span class="peak__at">3:10 PM</span></span></p>
        <p class="clock__hint"></p>
      </aside>
      <p class="hero__note">Real bus positions from 14 December 2026, 3:10 PM to 10:40 PM.</p>
    </div>
  </section>

  <section class="numbers" aria-label="Numbers from my projects">
    <ul class="container numbers__in">
      <li class="reveal" style="--i:0">{count("93.4M")}<span>air readings checked</span></li>
      <li class="reveal" style="--i:1">{count("7.0M")}<span>gaps between buses measured</span></li>
      <li class="reveal" style="--i:2">{count("3.76M")}<span>crop price rows cleaned</span></li>
      <li class="reveal" style="--i:3">{count("207")}<span>privacy test runs</span></li>
    </ul>
  </section>

  <section id="work" class="work" aria-labelledby="work-h">
    <div class="container work__in">
      <div class="work__head reveal">
        <h2 id="work-h">Selected work</h2>
        <p>Four finished projects, each built on real public data from India. Three of them you can watch running below.</p>
      </div>
      <ol class="toc reveal" style="--i:1">
{CONTENTS}
      </ol>
    </div>
  </section>

{chr(10).join(chapter(p) for p in PROJECTS)}

  <section id="tools" class="stack" aria-labelledby="tools-h">
    <div class="container">
      <div class="head reveal">
        <h2 id="tools-h">How I build a pipeline</h2>
        <p>Data goes through four steps. These are the tools I reach for at each one.</p>
      </div>
      <ol class="stages">
{chr(10).join(stage(i, *x) for i, x in enumerate(STACK))}
      </ol>
    </div>
  </section>

  <section id="about" class="about" aria-labelledby="about-h">
    <div class="container about__in">
      <div class="about__me reveal">
        <h2 id="about-h">About me</h2>
        <p class="about__big">I like taking messy public data and turning it into something people can trust and use.</p>
        <p>I am a final-year computer science student in Ghaziabad. Every project here starts with the raw data: I check it first, then build, and I write down what still does not work.</p>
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
    up = '../../'
    steps = ''.join(f'<li class="reveal" style="--i:{i}"><span class="steps__n" aria-hidden="true">{i + 1}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(p['steps']))
    results = ''.join(f'<li class="reveal" style="--i:{i}">{count(a)}<span>{b}</span></li>' for i, (a, b) in enumerate(p['results']))
    learned = ''.join(f'<p>{x}</p>' for x in p['learned'])
    show = f'<div class="container project__film">{film(p, up)}</div>' if p.get('film') else ''
    return f'''  <article class="project">
    <header class="container project__top">
      <a class="back" href="../../#{p["slug"]}"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>All work</a>
      <div class="project__head">
        <div class="project__title">
          <h1>{p["name"]}</h1>
          <p class="chapter__kind">{p["kind"]}</p>
          <p class="project__line">{p["line"]}</p>
          <div class="chapter__links">{links(p, up)}</div>
        </div>
        <dl class="facts profile">
          <div><dt>Year</dt><dd>{p["year"]}</dd></div>
          <div><dt>Made by</dt><dd>{p["team"]}</dd></div>
          <div><dt>Status</dt><dd>{p["status"]}</dd></div>
          <div><dt>Tools</dt><dd>{", ".join(p["tools"])}</dd></div>
        </dl>
      </div>
    </header>
    {show}
    <div class="container">{p["figure"]}</div>
    <div class="container story">
      <section><h2>The problem</h2><div><p class="big">{p["problem"]}</p></div></section>
      <section><h2>The pipeline, step by step</h2><ol class="steps">{steps}</ol></section>
      <section><h2>Results</h2><ul class="results">{results}</ul></section>
      <section><h2>What I learned</h2><div class="prose">{learned}</div></section>
      <section><h2>What it cannot do</h2><div class="prose"><p>{p["limits"]}</p></div></section>
    </div>
    <div class="container"><a class="next" href="../{nxt["slug"]}/"><span><span>Next project</span><b>{nxt["name"]}</b></span><span class="next__go" aria-hidden="true">{ARROW}</span></a></div>
  </article>'''

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')

write(ROOT / 'index.html', page('Harsh Tripathi, Data Engineer', 'Harsh Tripathi is a data engineer in Delhi. Watch his projects on crop prices, air quality and bus data run.', HOME))
for i, p in enumerate(PROJECTS):
    write(ROOT / 'projects' / p['slug'] / 'index.html',
          page(f'{p["name"]}, a project by Harsh Tripathi', p['line'], project(p, PROJECTS[(i + 1) % len(PROJECTS)]), '../../'))
print('built', 1 + len(PROJECTS), 'pages')
