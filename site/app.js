import { projects, experience, github } from './projects.js';
import { VS, FS } from './shaders.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
const phone = matchMedia('(max-width: 760px), (max-width: 1000px) and (orientation: portrait)'), small = () => phone.matches; // the same condition as in style.css
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, big = projects.filter(p => p.shape);

// ---------- Page content ----------
$('#gh').href = $('#gh2').href = github;
const links = p => p.links.map(([t, u, c]) => `<a href="${u}" ${c ? `data-video="${c}"` : 'target="_blank" rel="noopener"'} aria-label="${t}: ${p.name}">${t}</a>`).join('');
const tag = p => p.isNew ? ' <span class="new">New</span>' : '';
$('#stages').innerHTML = big.map(p => `<section class="stage" id="${p.id}" data-shape="${p.shape}" style="--c:${p.color};--t:'t-${p.id}';--s:${p.size}"><div class="copy"><h2>${p.title || p.name}</h2><p class="line">${p.line}${tag(p)}</p>${p.awards ? `<ul class="awards">${p.awards.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ul>` : ''}<p class="text">${p.text}</p><div class="links">${links(p)}</div>
${p.role ? `<p class="role"><b>My part:</b> ${p.role}.</p>` : ''}<ul class="facts">${p.facts.map(f => `<li>${f}</li>`).join('')}</ul></div><div class="art"></div>
<div class="more"><div class="pics">${p.pics.map((c, i) => `<button data-pic="${p.shape}-${i + 1}" aria-label="Enlarge: ${c}"><img src="img/${p.shape}-${i + 1}-s.webp" alt="${c}" width="360" height="240" loading="lazy"></button>`).join('')}</div><p class="dotnote">${matchMedia('(hover: none)').matches && p.touch || p.dots}</p><ul class="how">${(p.how || []).map(h => `<li>${h}</li>`).join('')}</ul></div></section>`).join('');
document.head.append(Object.assign(document.createElement('style'), { textContent: big.map(p => `@font-face{font-family:'t-${p.id}';src:url(fonts/t-${p.id}.woff2) format('woff2');font-display:swap}`).join('') }));
$('#strip').innerHTML = big.map(p => `<a href="#${p.id}" style="--c:${p.color}">${p.short || p.name}</a>`).join('');
$('.minis').innerHTML = big.map(p => `<a href="#${p.id}" draggable="false"><span>${p.short || p.name}${tag(p)}</span></a>`).join('') + `<a class="rest" href="#every">And ${projects.length - big.length} more</a>`.repeat(big.length < 15); // the grid has sixteen places, and this link takes two
$('#exp').innerHTML = experience.map(([y, n, t, u]) => `<li><time>${y}</time><div><b><a href="${u}">${n}</a></b><span>${t}</span></div></li>`).join('');
$('#rows').innerHTML = projects.map(p => `<li data-type="${p.type}" data-shape="${p.shape || ''}"><time>${p.year}</time><div><b>${p.shape ? `<a href="#${p.id}">${p.name}</a>` : p.name}${tag(p)}</b><span>${p.line}</span></div><div class="go">${links(p)}</div></li>`).join('');
$('.filters').innerHTML = ['All', ...new Set(projects.map(p => p.type))].map((t, i) => `<button aria-pressed="${!i}">${t}</button>`).join('');
$('.filters').onclick = e => { const b = e.target.closest('button'); if (!b) return; $$('.filters button').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('#rows li').forEach(l => l.hidden = b.textContent !== 'All' && l.dataset.type !== b.textContent); };

const box = $('#box'); let pics = [], at = 0;
const film = $('video', box), mode = v => { film.hidden = !v; $('img', box).hidden = v; $$('[data-go="-1"], [data-go="1"]', box).forEach(b => b.hidden = v || pics.length < 2); if (!v) film.pause(); };
box.onclose = () => film.pause();
const show = i => { mode(false); at = (i + pics.length) % pics.length; const b = pics[at], c = $('img', b).alt; $('img', box).src = `img/${b.dataset.pic}.webp`; $('img', box).alt = $('p', box).textContent = c; };
document.addEventListener('click', e => { const v = e.target.closest('[data-video]'); if (v && !e.ctrlKey && !e.metaKey) { e.preventDefault(); mode(true); film.src = v.href; $('p', box).textContent = v.dataset.video; box.showModal(); film.play().catch(() => {}); return; } const b = e.target.closest('[data-pic]'); if (b) { pics = $$('button', b.parentElement); show(pics.indexOf(b)); box.showModal(); } });
box.onclick = e => { const g = e.target.dataset?.go; if (g === '0' || e.target === box) box.close(); else if (g) show(at + +g); };
box.onkeydown = e => { if (!film.hidden) return; if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); };

// ---------- Which section are we in ----------
const secs = $$('section[data-shape]'), last_ = secs.length - 1, list = $('#all'); let stops = [], spots = [], arts = [];
// On a screen big enough for every project to fit, the page moves one full screen at a time ("paged"). Otherwise it scrolls freely.
// Scrolling freely, each section holds its shape from scroll position a to b, and between one's b and the next one's a the dots travel.
// On phones the picture is pinned to the top and the text slides under it, so a section has arrived once its top edge reaches the picture.
const view = $('#view'); let paged = false, spot = 0, trip = null, queued = null;
const fits = () => {
  if (small() || innerHeight < 540) return false; root.classList.add('paged');
  return secs.slice(0, -1).every((s, i) => { const c = getComputedStyle(s), room = innerHeight - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom) + 2; return i ? $('.copy', s).offsetHeight <= room && $('.art', s).offsetHeight > innerHeight * .3 : s.scrollHeight <= innerHeight + 2; });
};
const layout = () => {
  const was = paged; paged = fits(); root.classList.toggle('paged', paged); if (paged && !trip && (was ? Math.abs(scrollY - spot * innerHeight) > 2 : true)) { if (!was) spot = Math.min(last_, Math.round(scrollY / innerHeight)); scrollTo({ top: spot * innerHeight, behavior: 'instant' }); }
  const h = innerHeight, y = scrollY, P = view.offsetHeight, ph = small(), o = view.getBoundingClientRect();
  stops = secs.map((s, i) => { const r = s.getBoundingClientRect(), t = r.top + y; return paged ? { t, a: t, b: t } : ph ? { a: i === secs.length - 1 ? t - 50 : t - P, b: 0, t } : { t, a: t - h * .12, b: Math.max(t + r.height - h * .88, t + h * .12) }; });
  if (ph) stops.forEach((s, i) => { const n = stops[i + 1]; s.b = !n ? 1e9 : Math.max(s.a, i === stops.length - 2 ? n.t - P * .6 : n.t - P - (h - P) * .75); });
  stops[0].a = -1e9; stops.at(-1).b = 1e9;
  arts = secs.map((s, i) => { const e = $('.art', s); if (!e) return null; const r = e.getBoundingClientRect(), top = r.top + y - stops[i].t; return [r.left, top, r.width, r.height]; });
  spots = $$('.minis a:not(.rest)').map(e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, ph ? r.top - o.top + r.height / 2 : r.top + y + r.height / 2, r.width, r.height]; });
};
const where = () => {
  if (trip) return [trip.from, trip.to, trip.e];
  const y = scrollY; if (paged) { const n = stops.findIndex(s => Math.abs(s.t - y) < 3); if (n >= 0) { spot = n; return [n, n, 0]; } }
  for (let i = 0; i < stops.length; i++) if (y <= stops[i].b) { if (y >= stops[i].a || !i) return [i, i, 0]; const p = stops[i - 1].b; return [i - 1, i, (y - p) / (stops[i].a - p)]; } const n = stops.length - 1; return [n, n, 0];
};

// ---------- One page at a time ----------
// A trip fades the old text out, sends the dots straight to the new shape, and fades the new text in. Halfway through, the scroll position jumps to the new page.
const go = (k, then) => { k = Math.max(0, Math.min(last_, k)); if (trip) { queued = [k, then]; return; } if (k === spot) { then?.(); return; } if (k === last_) list.scrollTop = 0; trip = { from: spot, to: k, t: 0, e: 0, then }; };
const travel = dt => {
  if (!trip) return; trip.t = still ? 1 : Math.min(1, trip.t + dt / .8); const t = trip.t; trip.e = t * t * (3 - 2 * t);
  if (t >= .5 && !trip.jumped) { trip.jumped = true; scrollTo({ top: stops[trip.to].t, behavior: 'instant' }); }
  if (t >= 1) { const { to, then } = trip; spot = to; trip = null; if (spot === last_ && document.activeElement === document.body) list.focus({ preventScroll: true }); then?.(); if (queued) { const q = queued; queued = null; go(...q); } }
};
// One push of the wheel or trackpad is one page. A trackpad keeps sending smaller and smaller steps after the fingers lift, so those are ignored until a new push.
const wheel = { last: 0, sum: 0, spent: false, low: 0, prev: 0 };
addEventListener('wheel', e => {
  if (!paged || box.open || e.ctrlKey) return; const d = e.deltaY * (e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? 800 : 1), m = Math.abs(d), w = wheel, gap = e.timeStamp - w.last; if (!m) return; w.last = e.timeStamp;
  if (gap > 140) w.spent = false; if (gap > 500) w.sum = 0;
  if (spot === last_ && !trip && (d > 0 || list.scrollTop > 1)) { w.spent = true; w.low = w.prev = m; w.sum = 0; return; } // inside the list, scroll as usual
  e.preventDefault(); if (trip) { w.low = w.prev = m; w.spent = true; w.sum = 0; return; }
  if (w.spent && (m > w.low * 1.6 + 12 || m >= 100 && m === w.prev)) { w.spent = false; w.sum = 0; }
  w.low = Math.min(w.low, m); w.prev = m; if (w.spent) return;
  if (Math.sign(w.sum) !== Math.sign(d)) w.sum = 0; w.sum += d; if (Math.abs(w.sum) >= 30) { w.sum = 0; w.spent = true; w.low = m; go(spot + Math.sign(d)); }
}, { passive: false });
addEventListener('keydown', e => {
  if (!paged || box.open || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.target.closest?.('button, input, video') && e.key === ' ') return;
  const k = { ArrowDown: 1, PageDown: 1, ' ': e.shiftKey ? -1 : 1, ArrowUp: -1, PageUp: -1, Home: -99, End: 99 }[e.key]; if (!k) return;
  if (spot === last_ && !trip && (k > 0 || list.scrollTop > 1)) return; e.preventDefault(); if (!trip) go(Math.abs(k) > 1 ? (k > 0 ? last_ : 0) : spot + k);
});
document.addEventListener('click', e => { // links within the page
  const a = e.target.closest('a[href^="#"]'); if (!a || !paged || e.defaultPrevented || e.ctrlKey || e.metaKey) return; const id = a.getAttribute('href').slice(1), el = document.getElementById(id); if (!el) return; e.preventDefault(); visit(el); history.replaceState(null, '', id === 'top' ? location.pathname : '#' + id);
  if (a.classList.contains('skip')) list.focus({ preventScroll: true });
});
const visit = el => { const k = Math.max(0, secs.indexOf(el.closest('[data-shape]'))), n = k === last_ && el !== list ? () => list.scrollTo({ top: el.offsetTop - 84, behavior: 'smooth' }) : null; go(k, n); };
list.addEventListener('focusin', e => { if (paged && !trip && spot !== last_ && e.target !== list) go(last_); });

// ---------- How each shape sits in view ----------
// yaw/pitch in degrees, hw/hh half the width and height it needs, sway how far it rocks, dot relative dot size
const S = {
  name: { id: 0, yaw: 0, pitch: 0, hw: 1, hh: 1, sway: 0, dot: .86 }, iris: { id: 1, yaw: 0, pitch: 0, hw: 1.3, hh: 1, sway: 7, dot: 1 },
  opto: { id: 2, yaw: 24, pitch: 12, hw: 1.3, hh: .9, sway: 12, dot: 1 }, flood: { id: 3, yaw: -24, pitch: 36, hw: 1.56, hh: 1.14, sway: 8, dot: 1.28 },
  cave: { id: 4, yaw: 20, pitch: 42, hw: 1.6, hh: 1, sway: 16, dot: .95 }, car: { id: 5, yaw: 38, pitch: 16, hw: 1.32, hh: .8, sway: 12, dot: .95 },
  race: { id: 6, yaw: 12, pitch: 46, hw: 1.55, hh: .85, sway: 8, dot: 1 }, kart: { id: 7, yaw: -8, pitch: -10, hw: 1.24, hh: 1, sway: 5, dot: .9 },
  rocket: { id: 8, yaw: 26, pitch: 11, hw: 1.32, hh: 1.5, sway: 9, dot: .95 }, globe: { id: 9, yaw: 0, pitch: 16, hw: 1.36, hh: 1.12, sway: 6, dot: 1 },
  ftc: { id: 10, yaw: -52, pitch: 34, hw: 1.72, hh: 1.1, sway: 6, dot: 1 }, gold: { id: 11, yaw: -128, pitch: 17, hw: 1.72, hh: 1.16, sway: 12, dot: 1.12 },
  show: { id: 12, yaw: 0, pitch: 12, hw: 1.62, hh: 1.02, sway: 7, dot: 1 },
  city: { id: 13, yaw: 32, pitch: 28, hw: 1.4, hh: .9, sway: 10, dot: 1 },
  voice: { id: 14, yaw: 0, pitch: 30, hw: 1.42, hh: .62, sway: 9, dot: 1 } };
const BG = [1, 3, 5].map(i => parseInt('#141A2B'.slice(i, i + 2), 16) / 255); // the same as --bg in style.css
// Dots per picture differ (120,000 to 240,000), so each gets a dot size that fills the same area.
const dense = sh => Math.sqrt((small() ? 24000 : 48000) / Math.min(buf[sh]?.n || 120000, NMAX / skip)) * 1.22;
const frameOf = (sec, sh, W, H) => { // where on screen a shape goes: centre x, y, scale, dot size
  const s = S[sh], phone = small(), asp = W / H; let cx = 0, cy = 0, w = .9, h = .7;
  if (sh === 'name') return { f: [0, 0, 1, s.dot * (phone ? .62 : .8) * dense(sh)], s }; // minis() places it
  if (phone) { const ch = cv.clientHeight, hd = 46 / ch; const z = Math.min(.94 * asp / s.hw, (1 - hd - .03) / s.hh) * (s.id > 9 ? .84 : 1); return { f: [0, -hd, z, s.dot * Math.min(.85, Math.max(.5, z * .8)) * dense(sh)], s }; } // the pinned picture, under the header
  if (sec === 'index') { cx = .66; w = .29; } else { const [x, y, aw, ah] = arts[secs.findIndex(q => q.dataset.shape === sec)]; cx = (x + aw / 2) / cv.clientWidth * 2 - 1; cy = 1 - (y + ah / 2) / cv.clientHeight * 2; w = aw / cv.clientWidth; h = ah / cv.clientHeight; } // in the empty box the page leaves for it
  const z = Math.min(w * asp / s.hw, h / s.hh); return { f: [cx, cy, z, s.dot * Math.min(1.25, Math.max(.5, z * 1.15)) * dense(sh)], s };
};
const mat = (yaw, pitch) => { const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); return [ca, sa * sb, -sa * cb, 0, 0, cb, sb, 0, sa, -ca * sb, ca * cb, 0, 0, 0, 0, 1]; };

// The opening screen's dots sit where the page puts its labels. In the project list they stack up on the right instead.
const mini = new Float32Array(64), grow = new Float32Array(16).fill(1), num = big.map(p => S[p.shape].id - 1); mini.fill(99); let over = -1;
$$('.minis a:not(.rest)').forEach((a, i) => { a.onpointerenter = a.onfocus = () => over = i; a.onpointerleave = a.onblur = () => over = -1; });
const minis = (li, W, H, dt) => { // li: 0 on the opening screen, 1 in the project list
  const cw = cv.clientWidth, ch = cv.clientHeight, n = big.length, set = (i, x, y, z, w) => mini.set([(x / cw * 2 - 1) * W / H, 1 - y / ch * 2, z / ch * 2, w], num[i] * 4);
  for (let i = 0; i < n; i++) {
    grow[i] += ((over === i ? 1.16 : 1) - grow[i]) * (1 - Math.exp(-dt * 9)); const [x, y, w, h] = spots[i];
    if (small()) set(i, x, y - 9, Math.min(w * .44, (h - 20) * .62), grow[i]); else { const L = (a, b) => a + (b - a) * li; set(i, L(x, cw * (.715 + (i % 5 < 3 ? i % 5 : i % 5 - 2.5) * .1)), L(y - (paged ? 0 : scrollY) - 13, ch * (.17 + ((i / 5 | 0) * 2 + (i % 5 > 2)) * .135)), L(Math.min(w * .4, (h - 30) * .62), Math.min(cw * .038, ch * .07)), L(grow[i], 1)); }
  }
};

// ---------- Dragging dots ----------
// The screen is split into patches joined to their places by springs. The pointer carries along whatever patches are under it now.
const FW = 80, FH = 45, pos = new Float32Array(FW * FH * 2), vel = new Float32Array(FW * FH * 2); let stir = [], calm = true;
const push = (x, y, dx, dy, grab) => { if (!still) { stir.push([x, y, dx, dy, grab]); calm = false; } };
const settle = dt => {
  if (calm) return false; const asp = cv.clientWidth / cv.clientHeight, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; let e = 0;
  for (const [x, y, dx, dy, grab] of stir) {
    const r = grab ? .2 : .085, pow = grab ? .42 : .14;
    for (let j = 0, i = 0; j < FH; j++) for (let c = 0; c < FW; c++, i += 2) {
      const X = ((c + .5) / FW * 2 - 1) * asp + pos[i] - x * asp, Y = (j + .5) / FH * 2 - 1 + pos[i + 1] - y, w = pow * Math.exp(-(X * X + Y * Y) / (r * r)); if (w < .002) continue;
      pos[i] += dx * asp * w; pos[i + 1] += dy * w; vel[i] = vel[i] * (1 - w) + dx * asp * w * 6; vel[i + 1] = vel[i + 1] * (1 - w) + dy * w * 6;
    }
  }
  stir = []; const K = 70, C = 15; // close to no wobble: back in place in about half a second
  for (let q = 0; q < n; q++) for (let i = 0; i < pos.length; i++) { vel[i] += (-K * pos[i] - C * vel[i]) * h; pos[i] += vel[i] * h; }
  for (let i = 0; i < pos.length; i++) e = Math.max(e, Math.abs(pos[i]), Math.abs(vel[i]) * .2);
  if (e < .0006 && !ptr.drag) { pos.fill(0); vel.fill(0); calm = true; } return true;
};

// ---------- WebGL ----------
const cv = $('#dots'), gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
let U, dead = !gl; const buf = {}, NMAX = 240000, cars = {}; let skip = 2;
const field = () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG16F, FW, FH, 0, gl.RG, gl.FLOAT, pos);
function setup() {
  const pr = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }
  gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { console.error(gl.getProgramInfoLog(pr)); return false; }
  gl.useProgram(pr); U = new Proxy({}, { get: (o, k) => k in o ? o[k] : o[k] = gl.getUniformLocation(pr, k) });
  gl.bindVertexArray(gl.createVertexArray()); for (let i = 0; i < 4; i++) gl.enableVertexAttribArray(i); gl.enable(gl.DEPTH_TEST);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); field(); return true;
}
const get = async f => { const r = await fetch(`data/${f}.bin`); if (!r.ok) throw Error(f); return r.arrayBuffer(); };
// Files hold one column after another, gzipped (see tools/bake.py). Every shape is spread over the same number of dots, so any two can turn into each other.
const unpack = async d => {
  const u = new Uint8Array(await new Response(new Blob([d]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = u.length / 10, o = new Uint8Array(NMAX * 10);
  for (let i = 0, q = 0; i < NMAX; i++) for (let c = 0, k = i * n / NMAX | 0; c < 10; c++, k += n) o[q++] = u[k]; return [o, n];
};
const load = n => { if (buf[n]) return; const o = buf[n] = {}; (async () => { const [d, count] = await unpack(await get(n)); if (n === 'race') cars.p = new Int16Array(await get('cars')); if (n === 'rocket') cars.f = new Float32Array(await get('flight')); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); o.n = count; o.gl = b; })().catch(e => { console.error(e); setTimeout(() => delete buf[n], 4000); }); };
// 10 bytes per dot. `skip` reads every second one, or every fourth: no more than the fuller picture needs, and half that on phones.
const bind = (n, i, skip) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf[n].gl); gl.vertexAttribPointer(i, 3, gl.SHORT, false, 10 * skip, 0); gl.vertexAttribPointer(i + 1, 4, gl.UNSIGNED_BYTE, true, 10 * skip, 6); };

// ---------- Pointer ----------
const ptr = { x: 9, y: 9, gx: 0, gy: 0, yaw: 0, pitch: 0, drag: null, down: null, moved: false, seen: 0 };
// A finger only drags the dots when it moves sideways. Up and down always scrolls the page (touch-action in style.css), and the browser then cancels the pointer.
addEventListener('pointermove', e => {
  const touch = e.pointerType === 'touch'; if (touch && !ptr.down) return; const x = e.clientX / cv.clientWidth * 2 - 1, y = 1 - e.clientY / cv.clientHeight * 2;
  if (ptr.down && !ptr.drag && Math.hypot(e.clientX - ptr.down[0], touch ? 0 : e.clientY - ptr.down[1]) > (touch ? 8 : 4)) { ptr.drag = [e.clientX, e.clientY]; calm = false; document.body.classList.add('dragging'); }
  if (ptr.x < 5 && (ptr.drag || !touch && !e.target.closest?.('.copy, .who, .dotnote, .list, header, #strip, dialog'))) push(x, y, x - ptr.x, y - ptr.y, !!ptr.drag); ptr.x = x; ptr.y = y; ptr.seen = performance.now();
  if (ptr.drag) { const k = 170 / cv.clientWidth; ptr.yaw += (e.clientX - ptr.drag[0]) * k; if (!touch) ptr.pitch = Math.max(-30, Math.min(40, ptr.pitch + (e.clientY - ptr.drag[1]) * k * .6)); ptr.drag = [e.clientX, e.clientY]; }
});
addEventListener('pointerdown', e => {
  ptr.moved = false; if (e.button || !e.target.closest?.('.stage, .hero, #view') || e.target.closest('.copy, button, .dotnote, .who') || e.target.closest('a:not(.minis a)') || small() && !e.target.closest('#view')) return;
  ptr.down = [e.clientX, e.clientY]; ptr.x = e.clientX / cv.clientWidth * 2 - 1; ptr.y = 1 - e.clientY / cv.clientHeight * 2; if (e.pointerType === 'mouse') e.preventDefault();
});
addEventListener('click', e => { if (ptr.moved) { e.preventDefault(); e.stopPropagation(); ptr.moved = false; } }, true); // letting go of the dots over a link is not a click on it
const drop = e => { ptr.moved = !!ptr.drag && e.type === 'pointerup'; ptr.drag = ptr.down = null; if (e.pointerType === 'touch') ptr.x = 9; document.body.classList.remove('dragging'); }; for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, drop);

// Pointing at a row in the list turns the dots into that project.
const idx = { from: 'name', to: 'name', t: 1, want: 'name' };
$$('#rows li').forEach(l => { const on = v => { $$('#rows li').forEach(x => x.classList.toggle('on', v && x === l)); idx.want = v && l.dataset.shape || 'name'; }; l.onpointerenter = e => e.pointerType !== 'touch' && on(true); l.onpointerleave = () => on(false); l.onfocusin = () => on(true); l.onfocusout = () => on(false); });

// The autonomous route, as in the team's code (kept inside the walls): x and y in inches, heading in degrees, 1 to raise the lift there.
const ROUTE = [[9, 111, 0, 0], [9, 130, -45, 1], [9, 131, -35, 0], [12, 135, -55, 1], [14, 135, 0, 0], [14, 135, -65, 1], [16, 135, 50, 0], [12, 135, -65, 1], [50, 90, -90, 0], [55, 80, 90, 0]];
const legs = ROUTE.slice(1).map((b, i) => { const a = ROUTE[i], go = Math.max(.9, Math.hypot(b[0] - a[0], b[1] - a[1]) / 26); return { a, b, go, all: go + (b[3] ? 1.9 : .5) }; }), lap = legs.reduce((t, l) => t + l.all, 0) + 2;
const drive = t => {
  t %= lap; let l; for (l of legs) { if (t < l.all) break; if (l !== legs.at(-1)) t -= l.all; }
  const u = Math.min(1, t / l.go), q = u * u * (3 - 2 * u), m = i => l.a[i] + (l.b[i] - l.a[i]) * q, h = t - l.go;
  return [-(m(0) - 72) / 62, (m(1) - 72) / 62, m(2) * Math.PI / 180, l.b[3] && h > 0 ? Math.max(0, Math.sin(Math.min(1, h / 1.9) * Math.PI)) ** .6 : 0];
};

// ---------- Frame ----------
let W = 0, H = 0, last = 0, cur = -1, slow = 0, bad = 0, scale = 1, held = 'name', live = '', flow = -1; const t0 = performance.now(), aux = new Float32Array(96);
const size = () => { const r = devicePixelRatio || 1, d = (small() ? Math.min(r, 2) : Math.min(2, Math.max(r, innerWidth * innerHeight < 3e6 ? 2 : 1.5))) * scale; /* ordinary screens are drawn at double size and scaled down, for clean edges */ W = Math.max(1, Math.round(cv.clientWidth * d)); H = Math.max(1, Math.round(cv.clientHeight * d)); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } layout(); };
function enter(near) {
  cur = near; document.body.classList.toggle('at-top', near === 0); document.body.classList.toggle('in-list', near === secs.length - 1);
  $$('#strip a').forEach((a, k) => k === near - 1 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
}
// Text steps out of the way while the dots travel.
const fade = (i, j, t) => secs.forEach((s, k) => { const v = small() ? 1 : k === i && k === j ? 1 : k === i ? Math.max(0, 1 - t * 3.2) : k === j ? Math.max(0, 1 - (1 - t) * 3.2) : 0, o = v.toFixed(2); if (s.dataset.o !== o) { s.dataset.o = o; s.style.opacity = o; s.style.transform = paged && v < 1 ? `translateY(${((k === j && i !== j ? 1 : -1) * Math.sign(j - i || 1) * (1 - v) * 28).toFixed(1)}px)` : ''; } });
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000); last = now;
  const time = still ? 4 : (now - t0) / 1000; travel(dt); let [i, j, t] = where();
  if (small()) { // a flick or a tap can skip ahead, so the dots follow at their own pace, from at most one section away
    const u = i + t; if (still || flow < 0) flow = u; if (Math.abs(u - flow) > 1) flow = u - Math.sign(u - flow); flow += (u - flow) * (1 - Math.exp(-dt * 9)); if (Math.abs(u - flow) < .002) flow = u; i = Math.floor(flow); t = flow - i; j = t ? i + 1 : i;
  } else flow = -1;
  fade(i, j, t); if (still) t = t > .5 ? 1 : 0;
  const near = t > .5 ? j : i, sa = secs[i].dataset.shape; let sb = secs[j].dataset.shape; if (near !== cur) enter(near);
  if (small()) {
    const o = Math.max(0, 1 - (i ? 1 : t) * 4).toFixed(2), m = $('.minis'); if (m.style.opacity !== o) { m.style.opacity = o; m.style.visibility = o === '0.00' ? 'hidden' : ''; }
    if (i === secs.length - 1) return; if (j === secs.length - 1) { j = i; t = 0; sb = sa; } // the picture scrolls off with the last project
  }
  if (dead) return;
  let A = sa === 'index' ? 'name' : sa, B = sb === 'index' ? 'name' : sb;
  if (sa === 'index' && sb === 'index') { // in the list, changes run on a clock instead of on scroll
    if (idx.t >= 1 && idx.want !== idx.to) { load(idx.want); if (buf[idx.want].gl) { idx.from = idx.to; idx.to = idx.want; idx.t = 0; } }
    idx.t = still ? 1 : Math.min(1, idx.t + dt / .75); A = idx.from; B = idx.to; t = idx.t; if (t >= 1) { A = B; t = 0; }
  } else if (idx.to !== 'name') { idx.from = idx.to = idx.want = 'name'; idx.t = 1; }
  for (const k of [near, near + 1, near - 1]) { const n = secs[k]?.dataset.shape; if (n) load(n === 'index' ? 'name' : n); }
  gl.viewport(0, 0, W, H); gl.clearColor(...BG, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  if (!buf[A]?.gl) A = buf[B]?.gl ? B : held; if (!buf[B]?.gl) B = A; if (!buf[A]?.gl) return; held = t > .5 ? B : A;
  skip = Math.max(1, Math.floor(NMAX / Math.max(buf[A].n, buf[B].n))) * (small() ? 2 : 1) * (slow > 1 ? 2 : 1);
  // With no mouse, the eye and the headset follow a slow wander instead.
  const idle = !ptr.seen || now - ptr.seen > 6000, fa = frameOf(sa, A, W, H), fb = frameOf(sb, B, W, H), clamp = (v, m) => Math.max(-m, Math.min(m, v)), e = 1 - Math.exp(-dt * 8);
  ptr.gx += ((idle ? Math.sin(time * .6) * .8 : clamp((ptr.x - fb.f[0]) * 1.5, 1.2)) - ptr.gx) * e; ptr.gy += ((idle ? Math.sin(time * .43 + 1) * .5 : clamp((ptr.y - fb.f[1]) * 1.4, 1)) - ptr.gy) * e;
  if (!ptr.drag) { const r = Math.exp(-dt * .9); ptr.yaw *= r; ptr.pitch *= r; }
  const pose = f => mat(f.s.yaw + (still ? 0 : Math.sin(time * .28 + f.s.id) * f.s.sway) + (f.s.id && ptr.yaw), f.s.pitch + (f.s.id && ptr.pitch)), uses = n => A === n || B === n;
  aux.fill(0);
  if (uses('opto')) for (let r = 0; r < 3; r++) for (let k = 0; k < 8; k++) { const dx = (k - 3.5) / 3.5 - ptr.gx * 1.05, dy = (1 - r) * .8 - ptr.gy; aux[(r * 8 + k) * 4] = Math.exp(-(dx * dx * 7 + dy * dy * 1.6)) * (still || Math.sin(time * 12.6) > -.35 ? 1 : .15); }
  else if (uses('race') && cars.p) { const f = time * 8 % 538, k = f | 0, u = f - k; for (let c = 0; c < 22; c++) for (let q = 0; q < 3; q++) { const a = cars.p[(k * 22 + c) * 3 + q], b = cars.p[((k + 1) * 22 + c) * 3 + q]; aux[c * 4 + q] = (a + (b - a) * u) / 16384; } }
  if (uses('name')) minis(A === B ? (sa === 'index') * (1 - t) + (sb === 'index') * t : +((B === 'name' ? sb : sa) === 'index'), W, H, dt);
  if (uses('rocket') && cars.f) { // half speed, then a few seconds standing on the deck
    const f = cars.f, n = f.length / 8 - 1, c = time % 13, u = still ? 60 : Math.min(n, c * 15), k = Math.min(n - 1, u | 0), w = u - k, v = q => f[k * 8 + q] + (f[k * 8 + 8 + q] - f[k * 8 + q]) * w, off = u >= n ? Math.max(0, 1 - (c - n / 15) * 3) : 1;
    gl.uniform4f(U.uRk, v(0), v(1), v(2), 0); gl.uniform4f(U.uUp, v(3), v(4), v(5), v(6) * off); gl.uniform1f(U.uNow, u >= n ? 900 : 10 + 240 * u / n);
  }
  if (uses('ftc')) gl.uniform4fv(U.uBot, drive(still ? 3 : time));
  if (settle(dt)) field();
  const cyc = still ? 1 : Math.min(1, time % 20 / 14), bk = still ? 9 : time % 4.7, blink = bk < .34 ? Math.sin(bk / .34 * Math.PI) ** 2 : 0;
  bind(A, 0, skip); bind(B, 2, skip);
  gl.uniform1i(U.uA, S[A].id); gl.uniform1i(U.uB, S[B].id); gl.uniformMatrix4fv(U.uMA, false, pose(fa)); gl.uniformMatrix4fv(U.uMB, false, pose(fb)); gl.uniform4fv(U.uFA, fa.f); gl.uniform4fv(U.uFB, fb.f);
  gl.uniform2f(U.uProj, 5 * H / W, 5); gl.uniform2f(U.uGaze, ptr.gx * .8, ptr.gy * .8); gl.uniform1f(U.uT, t); gl.uniform1f(U.uTurn, ptr.yaw * Math.PI / 180); gl.uniform1f(U.uTime, time); gl.uniform1f(U.uBlink, blink); gl.uniform1f(U.uCyc, cyc); gl.uniform4fv(U.uAux, aux); gl.uniform4fv(U.uMini, mini); gl.uniform3fv(U.uBg, BG);
  gl.uniform1f(U.uDot, small() ? Math.min(W * .0092, H * .013) : Math.min(H * .0046, W * .0062)); gl.drawArrays(gl.POINTS, 0, NMAX / skip);
  // If frames keep running long, draw at a lower resolution, then draw half the dots.
  if (time > 4 && dt > .03 && dt < .099) { if (++bad > 90 && slow < 2) { bad = 0; if (++slow === 1) { scale = .7; size(); } } } else bad = Math.max(0, bad - 1);
}
if (gl && !setup()) dead = true; if (dead) { root.classList.add('no-gl'); cv.style.display = 'none'; }
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); dead = true; }); cv.addEventListener('webglcontextrestored', () => { for (const k in buf) delete buf[k]; dead = !setup(); });
const dock = () => { (small() ? view : $('.hero')).append($('.minis')); $('.minis').style.cssText = ''; flow = -1; size(); }; phone.addEventListener('change', dock); dock(); // the labels sit on the pinned picture on phones
addEventListener('resize', size); new ResizeObserver(layout).observe(document.body); document.fonts.ready.then(layout); size(); requestAnimationFrame(frame);
if (location.hash.length > 1) document.fonts.ready.then(() => { layout(); const el = document.getElementById(location.hash.slice(1)); if (!el) return; if (!paged) { el.scrollIntoView({ behavior: 'instant' }); layout(); return; } visit(el); if (trip) trip.t = .999; });
