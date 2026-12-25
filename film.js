// A recorded walkthrough of a real app. Every frame is a screenshot of the app running on a laptop,
// and every click lands where the recording clicked. The film stops at each note until "Next".
(() => {
  const films = document.querySelectorAll('.film[data-film]');
  if (!films.length) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const W = 1280, H = 800, BAR = 44;
  const CANCEL = Symbol('cancel');
  const all = [];
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const icon = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const PLAY = icon('<path d="M7 4.5v15l12-7.5z" fill="currentColor" stroke="none"/>');
  const PAUSE = icon('<path d="M8 5v14M16 5v14"/>');
  const AGAIN = icon('<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>');

  class Film {
    constructor(root) {
      this.root = root;
      this.base = root.dataset.film.replace(/[^/]*$/, '');
      this.gen = 0; this.paused = false; this.userPaused = false; this.started = false; this.running = false;
      this.anims = new Set(); this.next = null; this.scroll = 0; this.cx = 640; this.cy = 420; this.ready = null;
      this.play = root.querySelector('.film__play');
      this.play?.addEventListener('click', () => this.start());
    }

    load() {
      this.ready ??= (async () => {
        const res = await fetch(this.root.dataset.film);
        this.f = await res.json();
        this.notes = this.f.steps.map((s, i) => (s.t === 'note' ? i : -1)).filter((i) => i >= 0);
        this.build();
        // decode every frame before the first click, so nothing flashes in
        this.imgs = await Promise.all(this.f.frames.map(async (fr) => {
          const img = new Image(); img.src = this.base + fr.src;
          try { await img.decode(); } catch {}
          return img;
        }));
      })();
      return this.ready;
    }

    build() {
      const r = this.root, f = this.f;
      this.stage = r.querySelector('.film__stage');
      this.screen = el('div', 'film__screen'); this.screen.setAttribute('aria-hidden', 'true');

      // terminal
      this.term = el('div', 'film__term');
      const tb = el('div', 'film__termbar'); tb.append(el('span', '', f.shell || 'Windows PowerShell'));
      this.lines = el('div', 'film__lines');
      this.term.append(tb, this.lines);

      // browser
      this.web = el('div', 'film__web');
      const bar = el('div', 'film__bar');
      const tab = el('span', 'film__tab'); tab.append(el('i', 'film__fav'), el('span', '', f.title));
      const url = el('span', 'film__url', f.url);
      bar.append(tab, url);
      this.view = el('div', 'film__view');
      this.page = el('div', 'film__page');
      this.img = el('img', 'film__img'); this.img.alt = '';
      this.typed = el('div', 'film__typed'); this.typed.hidden = true;
      this.spot = el('div', 'film__spot'); this.spot.hidden = true;
      this.page.append(this.img, this.typed, this.spot);
      this.view.append(this.page);
      this.web.append(bar, this.view);

      this.cursor = el('div', 'film__cursor');
      this.cursor.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2.5v17.2l4.6-4.4 3 6.7 3.1-1.4-3-6.6h6.4z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
      this.ring = el('div', 'film__ring');
      this.screen.append(this.term, this.web, this.cursor, this.ring);
      this.stage.prepend(this.screen);

      // the note, read by screen readers as it appears
      this.note = el('div', 'film__note'); this.note.hidden = true;
      this.note.setAttribute('role', 'status');
      this.noteN = el('p', 'film__noten'); this.noteT = el('p', 'film__notet'); this.noteB = el('p', 'film__noteb');
      this.nextBtn = el('button', 'btn btn--accent btn--small film__next', 'Next'); this.nextBtn.type = 'button';
      this.nextBtn.addEventListener('click', () => this.advance());
      this.note.append(this.noteN, this.noteT, this.noteB, this.nextBtn);
      this.stage.after(this.note);

      // controls
      const c = el('div', 'film__controls');
      this.toggle = el('button', 'film__btn'); this.toggle.type = 'button';
      this.again = el('button', 'film__btn'); this.again.type = 'button'; this.again.innerHTML = AGAIN; this.again.setAttribute('aria-label', 'Start again');
      this.again.addEventListener('click', () => this.start());
      this.toggle.addEventListener('click', () => {
        if (!this.started) return this.start();
        if (this.ended) return this.start();
        this.userPaused = !this.paused; this.paused ? this.resume() : this.pause();
      });
      this.prog = el('ol', 'film__prog');
      this.notes.forEach((si, n) => {
        const li = el('li'), b = el('button', 'film__seg'); b.type = 'button';
        b.setAttribute('aria-label', `Go to note ${n + 1}: ${f.steps[si].title}`);
        b.addEventListener('click', () => this.start(si));
        li.append(b); this.prog.append(li);
      });
      this.count = el('span', 'film__count');
      c.append(this.toggle, this.again, this.prog, this.count);
      this.note.after(c);
      this.setToggle();

      this.end = r.querySelector('.film__end');
      this.end?.querySelector('.film__replay')?.addEventListener('click', () => this.start());

      this.root.addEventListener('keydown', (e) => {
        if (this.next && (e.key === 'ArrowRight' || e.key === 'Enter') && e.target.tagName !== 'A') { e.preventDefault(); this.advance(); }
      });
      new ResizeObserver(() => this.fit()).observe(this.stage);
      this.fit();
      this.root.classList.add('is-ready');
    }

    fit() {
      const w = this.stage.clientWidth;
      this.k = w / W;
      this.screen.style.transform = `scale(${this.k})`;
      this.stage.style.setProperty('--k', this.k);
      this.root.classList.toggle('film--narrow', w < 640);
      if (this.next && this.cur) this.place(this.cur.box);
    }

    // waits that stop while paused and give up when the film is restarted
    async wait(ms, g) {
      if (still) ms = Math.min(ms, 60);
      let left = ms;
      while (left > 0) {
        if (g !== this.gen) throw CANCEL;
        await new Promise((r) => setTimeout(r, 40));
        if (!this.paused) left -= 40;
      }
      if (g !== this.gen) throw CANCEL;
    }
    async anim(node, frames, ms, g, easing = 'cubic-bezier(.45,.05,.2,1)') {
      if (g !== this.gen) throw CANCEL;
      const a = node.animate(frames, { duration: still ? 0 : ms, easing, fill: 'forwards' });
      this.anims.add(a);
      if (this.paused) a.pause();
      try { await a.finished; } catch {}
      this.anims.delete(a);
      if (g !== this.gen) { a.cancel(); throw CANCEL; }
      a.commitStyles(); a.cancel();
    }
    pause() { this.paused = true; this.anims.forEach((a) => a.pause()); this.setToggle(); }
    resume() {
      this.paused = false; this.anims.forEach((a) => a.play()); this.setToggle();
      all.forEach((o) => { if (o !== this && o.running && !o.paused) o.pause(); });
    }
    setToggle() {
      const on = this.started && !this.paused && !this.ended;
      this.toggle.innerHTML = on ? PAUSE : PLAY;
      this.toggle.setAttribute('aria-label', on ? 'Pause the demo' : 'Play the demo');
    }

    // where the cursor sits on the screen, from a point on the page
    moveTo(x, y) { this.cx = x; this.cy = y; this.cursor.style.transform = `translate(${x}px, ${y - this.scroll + BAR}px)`; }
    setScroll(y) {
      const fr = this.f.frames[this.frame] || { h: H };
      this.scroll = Math.max(0, Math.min(y, fr.h - H));
      this.page.style.transform = `translateY(${-this.scroll}px)`;
    }
    showFrame(i) {
      this.frame = i;
      const img = this.imgs[i];
      this.img.src = img.src;
      this.page.style.height = `${this.f.frames[i].h}px`;
      this.setScroll(this.scroll);
    }

    reset() {
      this.next = null; this.cur = null; this.ended = false;
      this.note.hidden = true; this.spot.hidden = true; this.typed.hidden = true;
      if (this.end) this.end.hidden = true;
      this.anims.forEach((a) => a.cancel()); this.anims.clear();
      this.lines.replaceChildren();
      this.scroll = 0; this.page.style.transform = '';
      this.showFrame(0);
      this.moveTo(W * 0.62, H * 0.55);
      this.cursor.style.opacity = '';
    }

    async start(from = 0) {
      await this.load();
      const g = ++this.gen;
      this.started = true; this.running = true; this.paused = false; this.userPaused = false;
      this.root.classList.add('is-on');
      if (this.play) this.play.hidden = true;
      all.forEach((o) => { if (o !== this && o.running && !o.paused) o.pause(); });
      this.reset();
      this.setToggle();
      try {
        if (from === 0) await this.terminal(g);
        else {
          // jump: replay the state up to that step without moving anything
          this.term.hidden = true; this.web.hidden = false;
          for (const s of this.f.steps.slice(0, from)) {
            if (s.t === 'frame') this.showFrame(s.i);
            else if (s.t === 'move') this.moveTo(s.x, s.y);
            else if (s.t === 'scroll') this.setScroll(s.y);
          }
          this.moveTo(this.cx, this.cy);
        }
        for (let i = from; i < this.f.steps.length; i++) await this.step(this.f.steps[i], i, g);
        this.finish();
      } catch (e) { if (e !== CANCEL) throw e; }
    }

    async terminal(g) {
      this.term.hidden = false; this.web.hidden = true; this.cursor.style.opacity = '0';
      this.term.style.opacity = '1'; this.term.style.transform = '';
      this.mark(-1);
      await this.wait(500, g);
      let env = '';
      for (const c of this.f.term) {
        const line = el('div', 'film__line');
        const prompt = el('span', 'film__prompt', `${env}PS `), path = el('span', 'film__path', `${c.cwd}>`), cmd = el('span', 'film__cmd'), caret = el('span', 'film__caret');
        line.append(prompt, path, ' ', cmd, caret);
        this.lines.append(line);
        await this.wait(450, g);
        for (const ch of c.cmd) { cmd.textContent += ch; await this.wait(still ? 0 : 24 + Math.random() * 30, g); }
        await this.wait(380, g);
        caret.remove();
        if (c.env) env = `(${c.env}) `;
        for (const o of c.out || []) { this.lines.append(el('div', 'film__out', o || '\u00a0')); await this.wait(110, g); }
      }
      const idle = el('div', 'film__line');
      idle.append(el('span', 'film__caret'));
      this.lines.append(idle);
      await this.wait(1100, g);
      // the browser opens over the terminal
      this.web.hidden = false;
      await Promise.all([
        this.anim(this.web, [{ opacity: 0, transform: 'translateY(24px) scale(.97)' }, { opacity: 1, transform: 'none' }], 620, g, 'cubic-bezier(.16,1,.3,1)'),
        this.anim(this.term, [{ opacity: 1 }, { opacity: 0 }], 500, g),
      ]);
      this.term.hidden = true;
      this.cursor.style.opacity = '';
      await this.anim(this.cursor, [{ opacity: 0 }, { opacity: 1 }], 250, g);
    }

    async step(s, i, g) {
      if (s.t === 'frame') { this.showFrame(s.i); await this.wait(350, g); }
      else if (s.t === 'wait') await this.wait(s.ms, g);
      else if (s.t === 'move') {
        const d = Math.hypot(s.x - this.cx, s.y - this.cy);
        const from = this.cursor.style.transform;
        this.cx = s.x; this.cy = s.y;
        const to = `translate(${s.x}px, ${s.y - this.scroll + BAR}px)`;
        await this.anim(this.cursor, [{ transform: from }, { transform: to }], Math.max(380, Math.min(1150, d * 1.1)), g);
        this.cursor.style.transform = to;
        await this.wait(120, g);
      } else if (s.t === 'click') {
        this.ring.style.transform = `translate(${this.cx}px, ${this.cy - this.scroll + BAR}px)`;
        await Promise.all([
          this.anim(this.ring, [{ opacity: 0.9, scale: 0.2 }, { opacity: 0, scale: 1 }], 520, g, 'ease-out'),
          this.anim(this.cursor.firstChild, [{ scale: 1 }, { scale: 0.82 }, { scale: 1 }], 220, g),
        ]);
        await this.wait(160, g);
      } else if (s.t === 'type') {
        Object.assign(this.typed.style, { left: `${s.x + 1}px`, top: `${s.y + 1}px`, width: `${s.w - 2}px`, height: `${s.h - 2}px` });
        this.typed.textContent = ''; this.typed.hidden = false;
        await this.wait(200, g);
        for (const ch of s.text) { this.typed.textContent += ch; await this.wait(110, g); }
        await this.wait(450, g);
        this.typed.hidden = true;
      } else if (s.t === 'scroll') {
        const fr = this.f.frames[this.frame];
        const to = Math.max(0, Math.min(s.y, fr.h - H));
        if (to !== this.scroll) {
          const a = `translateY(${-this.scroll}px)`, b = `translateY(${-to}px)`;
          const dy = to - this.scroll;
          const c0 = this.cursor.style.transform;
          this.scroll = to;
          await this.anim(this.page, [{ transform: a }, { transform: b }], Math.max(600, Math.min(1300, Math.abs(dy) * 1.2)), g);
          this.page.style.transform = b;
          this.cursor.style.transform = c0;
          this.cy += dy; // the pointer stays still on the screen while the page moves under it
        }
        await this.wait(250, g);
      } else if (s.t === 'note') await this.showNote(s, i, g);
    }

    mark(i) {
      const n = this.notes.indexOf(i);
      const at = n >= 0 ? n : this.notes.filter((x) => x < i).length - 1;
      [...this.prog.children].forEach((li, k) => {
        li.classList.toggle('is-done', k < at || (this.ended && k <= at));
        li.classList.toggle('is-now', k === at && n >= 0);
      });
      this.count.textContent = n >= 0 ? `${n + 1} of ${this.notes.length}` : '';
    }

    async showNote(s, i, g) {
      const b = s.box, pad = 8;
      Object.assign(this.spot.style, { left: `${b.x - pad}px`, top: `${b.y - pad}px`, width: `${b.w + pad * 2}px`, height: `${b.h + pad * 2}px` });
      this.spot.hidden = false;
      const n = this.notes.indexOf(i);
      this.noteN.textContent = `${n + 1} of ${this.notes.length}`;
      this.noteT.textContent = s.title; this.noteB.textContent = s.body;
      this.nextBtn.textContent = n === this.notes.length - 1 ? 'Finish' : 'Next';
      this.cur = s; this.note.hidden = false;
      this.place(b);
      this.mark(i);
      await this.anim(this.spot, [{ opacity: 0 }, { opacity: 1 }], 260, g, 'ease-out');
      if (this.root.contains(document.activeElement)) this.nextBtn.focus({ preventScroll: true });
      await new Promise((r) => { this.next = r; });
      this.next = null;
      if (g !== this.gen) throw CANCEL;
      this.note.hidden = true;
      await this.anim(this.spot, [{ opacity: 1 }, { opacity: 0 }], 200, g);
      this.spot.hidden = true;
    }
    advance() { if (this.next) { const r = this.next; this.next = null; if (this.paused) this.resume(); r(); } }

    // the note sits beside what it explains; on a phone it sits under the film
    place(b) {
      const n = this.note;
      if (this.root.classList.contains('film--narrow')) { n.style.left = n.style.top = ''; return; }
      const k = this.k, sw = this.stage.clientWidth, sh = this.stage.clientHeight, gap = 14;
      const x = b.x * k, y = (b.y - this.scroll + BAR) * k, w = b.w * k, h = b.h * k;
      const nw = n.offsetWidth, nh = n.offsetHeight;
      let top;
      if (y + h + gap + nh <= sh - 8) top = y + h + gap;
      else if (y - gap - nh >= 8) top = y - gap - nh;
      else top = Math.max(8, sh - nh - 12);
      const left = Math.max(12, Math.min(x + w / 2 - nw / 2, sw - nw - 12));
      n.style.left = `${left}px`; n.style.top = `${top}px`;
    }

    finish() {
      this.running = false; this.ended = true;
      this.mark(this.notes[this.notes.length - 1]);
      this.count.textContent = 'Done';
      this.setToggle();
      if (this.end) this.end.hidden = false;
    }
  }

  films.forEach((root) => {
    const f = new Film(root);
    all.push(f);
    // fetch the frames a little before the film is on screen; play it once it is mostly in view
    new IntersectionObserver(([e]) => { if (e.isIntersecting) f.load().catch(() => root.classList.add('film--off')); }, { rootMargin: '900px 0px' }).observe(root);
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!f.started && !still) f.start();
        else if (f.running && f.paused && !f.userPaused && !f.next) f.resume();
      } else if (f.running && !f.paused) f.pause();
    }, { threshold: 0.55 }).observe(root.querySelector('.film__stage'));
  });
})();
