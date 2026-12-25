// 1. Hero: replay of real bus positions over the roads those buses drew.
(async () => {
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const canvas = hero.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const map = hero.querySelector('.map');
  const box = hero.querySelector('.clock');
  const clock = box.querySelector('.clock__time');
  const count = box.querySelector('.clock__count b');
  const hint = box.querySelector('.clock__hint');
  const best = box.querySelector('.peak');
  const bestN = best.querySelector('.peak__n'), bestAt = best.querySelector('.peak__at');
  const spark = box.querySelector('.spark');
  const dotNow = spark.querySelector('.spark__now'), dotPeak = spark.querySelector('.spark__peak');

  let meta, X, Y;
  try {
    const [m, bin] = await Promise.all([fetch('data/buses.json'), fetch('data/buses.bin')]);
    if (!m.ok || !bin.ok) return;
    meta = await m.json();
    const raw = await new Response(bin.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    const b = new Uint8Array(raw), half = b.length / 2, per = meta.n * meta.frames;
    const all = new Uint16Array(half);
    for (let i = 0, v = 0; i < half; i++) {
      if (i % meta.frames === 0) v = 0;
      v = (v + (b[i] | (b[i + half] << 8))) & 0xffff; // stored as differences in time
      all[i] = v;
    }
    X = all.subarray(0, per);
    Y = all.subarray(per);
  } catch { return; } // the road map alone still stands

  const { n, frames } = meta;
  const last = frames - 1;
  const SPEED = 3.2; // recorded steps per second
  let peak = 0, flashed = 0;
  const top = Math.max(...meta.onRoad);
  const at = (i) => { const m = 15 * 60 + 10 + Math.floor((i * meta.stepSec) / 60); return `${Math.floor(m / 60) % 12 || 12}:${String(m % 60).padStart(2, '0')} ${m < 720 ? 'AM' : 'PM'}`; };
  const sx = (i) => (i / last) * 200, sy = (v) => 44 - (v / top) * 40;
  // the record only moves up: a new busiest moment replaces the old one
  const record = (i) => {
    const v = meta.onRoad[i];
    dotNow.setAttribute('cx', sx(i)); dotNow.setAttribute('cy', sy(v));
    if (v <= peak) return;
    peak = v;
    bestN.textContent = v.toLocaleString('en-IN'); bestAt.textContent = at(i);
    dotPeak.setAttribute('cx', sx(i)); dotPeak.setAttribute('cy', sy(v));
    const now = performance.now();
    if (now - flashed > 1400 && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      flashed = now;
      best.classList.remove('is-new'); void best.offsetWidth; best.classList.add('is-new');
    }
  };
  const restart = () => { peak = 0; };
  let t = 70, playing = false, held = false, visible = true, raf = 0, prev = 0, size = 0, dpr = 1, color = '';

  const readColor = () => { color = getComputedStyle(canvas).color; };
  const resize = () => {
    dpr = Math.min(devicePixelRatio || 1, 2);
    size = canvas.clientWidth;
    canvas.width = canvas.height = Math.round(size * dpr);
    draw();
  };

  const draw = () => {
    const k = Math.min(Math.floor(t), last - 1), f = t - k;
    const s = (size * dpr) / 4096, r = Math.max(1.5, size / 560) * dpr;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = ctx.fillStyle = color;
    ctx.lineCap = 'round';
    const tails = new Path2D(), heads = new Path2D();
    for (let i = 0; i < n; i++) {
      const p = i * frames + k, x0 = X[p], x1 = X[p + 1];
      const y0 = Y[p], y1 = Y[p + 1];
      // not seen, or a GPS jump no bus could make in two minutes: draw nothing
      if (!x0 || !x1 || Math.hypot(x1 - x0, y1 - y0) > 200) continue;
      const x = (x0 + (x1 - x0) * f) * s, y = (y0 + (y1 - y0) * f) * s;
      const b = Math.max(0, f - 0.55);
      tails.moveTo((x0 + (x1 - x0) * b) * s, (y0 + (y1 - y0) * b) * s);
      tails.lineTo(x, y);
      heads.moveTo(x + r, y);
      heads.arc(x, y, r, 0, 7);
    }
    ctx.globalAlpha = 0.45; ctx.lineWidth = r * 1.1; ctx.stroke(tails);
    ctx.globalAlpha = 1; ctx.fill(heads);

    const min = 15 * 60 + 10 + Math.floor((t * meta.stepSec) / 60);
    const label = `${Math.floor(min / 60) % 12 || 12}:${String(min % 60).padStart(2, '0')}`;
    const on = meta.onRoad[Math.floor(t)].toLocaleString('en-IN');
    if (clock.dataset.at !== label) {
      clock.dataset.at = label;
      // one fixed-width cell per character, so the time does not wobble as it runs
      const cell = (textContent, className) => Object.assign(document.createElement('span'), { textContent, className });
      clock.replaceChildren(...[...label].map((ch) => cell(ch, ch === ':' ? 'colon' : 'digit')), cell(min < 720 ? ' AM' : ' PM', 'half'));
      count.textContent = on;
    }
    record(Math.floor(t));
  };

  const loop = (now) => {
    raf = 0;
    if (!playing || held || !visible || document.hidden) { prev = 0; return; }
    if (prev) t += (Math.min(now - prev, 100) / 1000) * SPEED;
    prev = now;
    if (t >= last) { t = 0; restart(); }
    draw();
    raf = requestAnimationFrame(loop);
  };
  const wake = () => { if (!raf) raf = requestAnimationFrame(loop); };
  const setPlaying = (on) => {
    playing = on;
    clock.setAttribute('aria-label', on ? 'Pause the buses' : 'Run the buses');
    hint.textContent = on ? 'Click the time to stop. Drag the map to move through the day.' : 'Stopped. Click the time to run again.';
    wake();
  };

  const seek = (to) => { t = Math.max(0, Math.min(last, to)); draw(); };
  clock.addEventListener('click', () => setPlaying(!playing));
  clock.addEventListener('keydown', (e) => {
    const step = { ArrowLeft: -5, ArrowRight: 5 }[e.key]; // ten minutes
    if (step) { e.preventDefault(); seek(t + step); }
  });

  // Holding the map holds the city still; dragging across it moves the time.
  let from = null;
  map.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    from = { x: e.clientX, t };
    held = true;
    map.classList.add('is-held');
    map.setPointerCapture(e.pointerId);
  });
  map.addEventListener('pointermove', (e) => {
    if (from) seek(from.t + ((e.clientX - from.x) / innerWidth) * last);
  });
  const release = () => { from = null; held = false; map.classList.remove('is-held'); wake(); };
  map.addEventListener('pointerup', release);
  map.addEventListener('pointercancel', release);

  addEventListener('themechange', () => { readColor(); draw(); });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { readColor(); draw(); });
  document.addEventListener('visibilitychange', wake);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; wake(); }).observe(canvas);
  new ResizeObserver(resize).observe(canvas);

  readColor();
  box.hidden = false;
  for (let i = 0; i < t; i++) record(i); // the record so far, since the recording began at 3:10 PM
  resize();
  setPlaying(!matchMedia('(prefers-reduced-motion: reduce)').matches);
})();

// 2. Mandi Pulse page: five real comparisons from mart_nearby_better_price.
(() => {
  const root = document.querySelector('.trade');
  if (!root) return;
  const rows = {
    Wheat: ['Shujalpur', 2786, 'Ichhawar', 3320, 49.4, 34.58, 499, '17 Dec 2026'],
    Cotton: ['Petlawad', 10200, 'Thandla', 11500, 23.6, 16.5, 1284, '7 Dec 2026'],
    Mustard: ['Kurawar', 8100, 'Kalapipal', 8700, 26.3, 18.38, 582, '9 Dec 2026'],
    Maize: ['Haatpipliya', 2410, 'Dewas', 2810, 30.1, 21.1, 379, '17 Dec 2026'],
    Onion: ['Aruppukottai', 4750, 'Anna Nagar', 6800, 45, 31.48, 2019, '9 Dec 2026'],
  };
  const rs = (v) => `₹${Math.round(v).toLocaleString('en-IN')}`;
  const set = (k, v) => { root.querySelector(`[data-f="${k}"]`).textContent = v; };
  const form = root.querySelector('form');
  form.hidden = false;
  form.addEventListener('change', () => {
    const [from, own, to, best, km, cost, gain, date] = rows[new FormData(form).get('crop')];
    set('from', from); set('own', rs(own)); set('to', to); set('best', rs(best));
    set('km', `${km} km`); set('gain', rs(gain)); set('cost', rs(cost)); set('date', date);
    root.querySelector('[data-bar]').style.setProperty('--v', own / best);
  });
  form.reset();
})();

// 3. AirTrust page: read any hour off the chart.
(() => {
  const plot = document.querySelector('.plot');
  if (!plot) return;
  const out = document.querySelector('.plot__read');
  const d = JSON.parse(document.getElementById('pusa').textContent);
  const line = plot.querySelector('.plot__cursor');
  const rest = out.textContent;
  const show = (i) => {
    const day = new Date(Date.UTC(2024, 7, 27, i)), h = day.getUTCHours();
    const when = `${day.getUTCDate()} ${day.getUTCMonth() === 7 ? 'Aug' : 'Sep'}, ${h % 12 || 12} ${h < 12 ? 'AM' : 'PM'}`;
    out.textContent = `${when}. Pusa sensor: ${d.pusa[i] ?? 'no reading'}. Middle value of all stations: ${d.city[i]}.`;
    line.style.transform = `translateX(${((i + 0.5) / d.city.length) * plot.clientWidth}px)`;
    line.hidden = false;
  };
  plot.addEventListener('pointermove', (e) => {
    const r = plot.getBoundingClientRect();
    show(Math.max(0, Math.min(d.city.length - 1, Math.floor(((e.clientX - r.left) / r.width) * d.city.length))));
  });
  plot.addEventListener('pointerleave', () => { line.hidden = true; out.textContent = rest; });
})();

// 4. Small touches, each skipped when its element is absent.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Count a number up once, keeping its format (commas, decimals and the words after it).
  const countUp = (el) => {
    const raw = el.dataset.count, end = parseFloat(raw.replace(/,/g, '')), rest = el.textContent.slice(raw.length);
    const dec = (raw.split('.')[1] || '').length, comma = raw.includes(',');
    const fmt = (v) => (comma ? v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : v.toFixed(dec)) + rest;
    const t0 = performance.now(), dur = 1100;
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur);
      el.textContent = fmt(end * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  // Reveal once, the first time each thing comes into view.
  const items = document.querySelectorAll('.reveal');
  if (still || !('IntersectionObserver' in window)) items.forEach((el) => el.classList.add('is-in'));
  else {
    const io = new IntersectionObserver((list) => list.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add('is-in');
      e.target.querySelectorAll('[data-count]').forEach(countUp);
      io.unobserve(e.target);
    }), { rootMargin: '0px 0px -8% 0px' });
    items.forEach((el) => io.observe(el));
  }

  // A soft light that follows the pointer over a project card.
  document.querySelectorAll('.card').forEach((card) => card.addEventListener('pointermove', (e) => {
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', `${e.clientX - r.left}px`);
    card.style.setProperty('--my', `${e.clientY - r.top}px`);
  }));

  // Mark the nav link of the section on screen.
  const links = [...document.querySelectorAll('.nav__links a')].filter((a) => a.hash && document.querySelector(a.hash) && a.pathname === location.pathname);
  if (links.length && 'IntersectionObserver' in window) {
    const seen = new Map();
    const spy = new IntersectionObserver((list) => {
      list.forEach((e) => seen.set(e.target.id, e.isIntersecting));
      const on = links.find((a) => seen.get(a.hash.slice(1)));
      links.forEach((a) => (a === on ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
    }, { rootMargin: '-45% 0px -50% 0px' });
    links.forEach((a) => spy.observe(document.querySelector(a.hash)));
  }

  // Copy the email address.
  document.querySelectorAll('.copy').forEach((btn) => {
    btn.hidden = false;
    const label = btn.querySelector('span'), text = label.textContent;
    const old = () => {  // for browsers that refuse the clipboard API
      const t = Object.assign(document.createElement('textarea'), { value: btn.dataset.copy });
      document.body.append(t); t.select();
      const ok = document.execCommand('copy'); t.remove();
      if (!ok) throw new Error('copy');
    };
    btn.addEventListener('click', async () => {
      try {
        try { await navigator.clipboard.writeText(btn.dataset.copy); } catch { old(); }
        label.textContent = 'Copied'; btn.classList.add('is-done');
      } catch { label.textContent = 'Could not copy'; }
      setTimeout(() => { label.textContent = text; btn.classList.remove('is-done'); }, 1800);
    });
  });
})();
