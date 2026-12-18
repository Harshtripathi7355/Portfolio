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
    const on = meta.onRoad[Math.round(t)].toLocaleString('en-IN');
    if (clock.dataset.at !== label) {
      clock.dataset.at = label;
      // one fixed-width cell per character, so the time does not wobble as it runs
      const cell = (textContent, className) => Object.assign(document.createElement('span'), { textContent, className });
      clock.replaceChildren(...[...label].map((ch) => cell(ch, ch === ':' ? 'colon' : 'digit')), cell(min < 720 ? ' AM' : ' PM', 'half'));
      count.textContent = on;
    }
  };

  const loop = (now) => {
    raf = 0;
    if (!playing || held || !visible || document.hidden) { prev = 0; return; }
    if (prev) t += (Math.min(now - prev, 100) / 1000) * SPEED;
    prev = now;
    if (t >= last) t = 0;
    draw();
    raf = requestAnimationFrame(loop);
  };
  const wake = () => { if (!raf) raf = requestAnimationFrame(loop); };
  const setPlaying = (on) => {
    playing = on;
    clock.setAttribute('aria-label', on ? 'Pause the buses' : 'Run the buses');
    hint.textContent = on ? 'Click the time to stop. Drag the map to change it.' : 'Stopped. Click the time to run.';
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
