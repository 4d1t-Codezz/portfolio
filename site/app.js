import { projects, experience, github } from './projects.js';
import { VS, FS } from './shaders.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
const phone = matchMedia('(max-width: 760px), (max-width: 1000px) and (orientation: portrait)'), small = () => phone.matches; // the same condition as in style.css
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, big = projects.filter(p => p.shape);

// ---------- Page content ----------
$('#gh').href = $('#gh2').href = github;
const links = p => p.links.map(([t, u, c]) => `<a href="${u}" ${c ? `data-video="${c}"` : 'target="_blank" rel="noopener"'} aria-label="${t}: ${p.name}">${t}</a>`).join('');
const tag = p => p.isNew ? ' <span class="new">New</span>' : '';
$('#stages').innerHTML = big.map(p => `<section class="stage" id="${p.id}" data-shape="${p.shape}" style="--bg:${p.bg};--fg:${p.fg}"><div class="copy"><h2>${p.name.replace(/\S+-\S+/, '<span>$&</span>')}</h2><p class="line">${p.line}${tag(p)}</p>${p.awards ? `<ul class="awards">${p.awards.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ul>` : ''}<p class="text">${p.text}</p>
${p.role ? `<p class="role"><b>My part:</b> ${p.role}.</p>` : ''}<ul class="how">${(p.how || []).map(h => `<li>${h}</li>`).join('')}</ul><ul class="facts">${p.facts.map(f => `<li>${f}</li>`).join('')}</ul><div class="links">${links(p)}</div><div class="pics">${p.pics.map((c, i) => `<button data-pic="${p.shape}-${i + 1}" aria-label="Enlarge: ${c}"><img src="img/${p.shape}-${i + 1}-s.webp" alt="${c}" width="360" height="240" loading="lazy"></button>`).join('')}</div></div>
<p class="dotnote">${matchMedia('(hover: none)').matches && p.touch || p.dots}</p></section>`).join('');
$('#strip').innerHTML = big.map(p => `<a href="#${p.id}">${p.short || p.name}</a>`).join('');
$('.minis').innerHTML = big.map(p => `<a href="#${p.id}" draggable="false"><span>${p.short || p.name}${tag(p)}</span></a>`).join('') + `<a class="rest" href="#every">And ${projects.length - big.length} more</a>`;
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
const secs = $$('section[data-shape]'); let stops = [], spots = [];
// Each section holds its shape from scroll position a to b. Between one's b and the next one's a, the dots travel.
// On phones the picture is pinned to the top and the text slides under it, so a section has arrived once its top edge reaches the picture.
const view = $('#view');
const layout = () => {
  const h = innerHeight, y = scrollY, P = view.offsetHeight, ph = small(), o = view.getBoundingClientRect();
  stops = secs.map((s, i) => { const r = s.getBoundingClientRect(), t = r.top + y; return ph ? { a: i === secs.length - 1 ? t - 50 : t - P, b: 0, t } : { t, a: t - h * .12, b: Math.max(t + r.height - h * .88, t + h * .12) }; });
  if (ph) stops.forEach((s, i) => { const n = stops[i + 1]; s.b = !n ? 1e9 : Math.max(s.a, i === stops.length - 2 ? n.t - P * .6 : n.t - P - (h - P) * .75); });
  stops[0].a = -1e9; stops.at(-1).b = 1e9;
  spots = $$('.minis a:not(.rest)').map(e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, ph ? r.top - o.top + r.height / 2 : r.top + y + r.height / 2, r.width, r.height]; });
};
const where = () => { const y = scrollY; for (let i = 0; i < stops.length; i++) if (y <= stops[i].b) { if (y >= stops[i].a || !i) return [i, i, 0]; const p = stops[i - 1].b; return [i - 1, i, (y - p) / (stops[i].a - p)]; } const n = stops.length - 1; return [n, n, 0]; };

// ---------- How each shape sits in view ----------
// yaw/pitch in degrees, hw/hh half the width and height it needs, sway how far it rocks, dot relative dot size
const S = {
  name: { id: 0, yaw: 0, pitch: 0, hw: 1, hh: 1, sway: 0, dot: .86 }, iris: { id: 1, yaw: 0, pitch: 0, hw: 1.3, hh: 1, sway: 7, dot: 1 },
  opto: { id: 2, yaw: 24, pitch: 12, hw: 1.3, hh: .9, sway: 12, dot: 1 }, flood: { id: 3, yaw: -14, pitch: 42, hw: 1.62, hh: 1.12, sway: 8, dot: 1.1 },
  cave: { id: 4, yaw: 20, pitch: 42, hw: 1.6, hh: 1, sway: 16, dot: .95 }, car: { id: 5, yaw: 38, pitch: 16, hw: 1.32, hh: .8, sway: 12, dot: .95 },
  race: { id: 6, yaw: 12, pitch: 46, hw: 1.55, hh: .85, sway: 8, dot: 1 }, kart: { id: 7, yaw: -8, pitch: -10, hw: 1.24, hh: 1, sway: 5, dot: .9 },
  rocket: { id: 8, yaw: 26, pitch: 11, hw: 1.32, hh: 1.5, sway: 9, dot: .95 }, globe: { id: 9, yaw: 0, pitch: 16, hw: 1.36, hh: 1.12, sway: 6, dot: 1 },
  ftc: { id: 10, yaw: -52, pitch: 34, hw: 1.72, hh: 1.1, sway: 6, dot: 1 }, gold: { id: 11, yaw: -128, pitch: 17, hw: 1.72, hh: 1.16, sway: 12, dot: 1.12 } };
const PAPER = { bg: '#141A2B', fg: '#F1EEE6' }, look = { name: PAPER, index: PAPER }; big.forEach(p => look[p.shape] = p);
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), mix3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const frameOf = (sec, sh, W, H) => { // where on screen a shape goes: centre x, y, scale, dot size
  const s = S[sh], phone = small(), asp = W / H; let cx = 0, cy = 0, w = .9, h = .7;
  if (sh === 'name') return { f: [0, 0, 1, s.dot * (phone ? .62 : .8)], s }; // minis() places it
  if (phone) { const ch = cv.clientHeight, hd = 46 / ch; const z = Math.min(.94 * asp / s.hw, (1 - hd - .03) / s.hh) * (s.id > 9 ? .84 : 1); return { f: [0, -hd, z, s.dot * Math.min(.85, Math.max(.5, z * .8))], s }; } // the pinned picture, under the header
  if (sec === 'index') { cx = .66; w = .29; } else { const l = (Math.min(56, Math.max(20, innerWidth * .034)) + 432) / innerWidth * 2 - .95; cx = (l + .98) / 2; w = (.98 - l) / 2; cy = .1; h = .7; } // beside the 27rem text column
  const z = Math.min(w * asp / s.hw, h / s.hh); return { f: [cx, cy, z, s.dot * Math.min(1.25, Math.max(.62, z * 1.15))], s };
};
const mat = (yaw, pitch) => { const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); return [ca, sa * sb, -sa * cb, 0, 0, cb, sb, 0, sa, -ca * sb, ca * cb, 0, 0, 0, 0, 1]; };

// The opening screen's dots sit where the page puts its labels. In the project list they stack up on the right instead.
const mini = new Float32Array(48), grow = new Float32Array(12).fill(1); let over = -1;
$$('.minis a:not(.rest)').forEach((a, i) => { a.onpointerenter = a.onfocus = () => over = i; a.onpointerleave = a.onblur = () => over = -1; });
const minis = (list, W, H, dt) => {
  const cw = cv.clientWidth, ch = cv.clientHeight, n = big.length, set = (i, x, y, z, w) => mini.set([(x / cw * 2 - 1) * W / H, 1 - y / ch * 2, z / ch * 2, w], i * 4);
  for (let i = 0; i < n; i++) {
    grow[i] += ((over === i ? 1.16 : 1) - grow[i]) * (1 - Math.exp(-dt * 9)); const [x, y, w, h] = spots[i];
    if (small()) set(i, x, y - 9, Math.min(w * .44, (h - 20) * .62), grow[i]); else if (list) set(i, cw * (.715 + (i % 3) * .1), ch * (.23 + (i / 3 | 0) * .18), Math.min(cw * .04, ch * .078), 1); else set(i, x, y - scrollY - 13, Math.min(w * .4, (h - 30) * .62), grow[i]);
  }
};

// ---------- Dragging dots ----------
// The screen is split into patches joined to their places by springs. The pointer carries along whatever patches are under it now.
const FW = 80, FH = 45, pos = new Float32Array(FW * FH * 2), vel = new Float32Array(FW * FH * 2); let stir = [], calm = true;
const push = (x, y, dx, dy, grab) => { if (!still) { stir.push([x, y, dx, dy, grab]); calm = false; } };
const settle = dt => {
  if (calm) return false; const asp = cv.clientWidth / cv.clientHeight, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; let e = 0;
  for (const [x, y, dx, dy, grab] of stir) {
    const r = grab ? .30 : .17, pow = grab ? .95 : .42;
    for (let j = 0, i = 0; j < FH; j++) for (let c = 0; c < FW; c++, i += 2) {
      const X = ((c + .5) / FW * 2 - 1) * asp + pos[i] - x * asp, Y = (j + .5) / FH * 2 - 1 + pos[i + 1] - y, w = pow * Math.exp(-(X * X + Y * Y) / (r * r)); if (w < .002) continue;
      pos[i] += dx * asp * w; pos[i + 1] += dy * w; vel[i] = vel[i] * (1 - w) + dx * asp * w * 6; vel[i + 1] = vel[i + 1] * (1 - w) + dy * w * 6;
    }
  }
  stir = []; const K = ptr.drag ? 5 : 26, C = ptr.drag ? 6 : 5.4;
  for (let q = 0; q < n; q++) for (let i = 0; i < pos.length; i++) { vel[i] += (-K * pos[i] - C * vel[i]) * h; pos[i] += vel[i] * h; }
  for (let i = 0; i < pos.length; i++) e = Math.max(e, Math.abs(pos[i]), Math.abs(vel[i]) * .2);
  if (e < .0006 && !ptr.drag) { pos.fill(0); vel.fill(0); calm = true; } return true;
};

// ---------- WebGL ----------
const cv = $('#dots'), gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
let U, dead = !gl; const buf = {}, N = 48000, cars = {};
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
const load = n => { if (buf[n]) return; const o = buf[n] = {}; (async () => { const d = await get(n); if (n === 'race') cars.p = new Int16Array(await get('cars')); if (n === 'rocket') cars.f = new Float32Array(await get('flight')); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); o.gl = b; })().catch(e => { console.error(e); setTimeout(() => delete buf[n], 4000); }); };
// 10 bytes per dot. Phones read every second dot.
const bind = (n, i, skip) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf[n].gl); gl.vertexAttribPointer(i, 3, gl.SHORT, false, 10 * skip, 0); gl.vertexAttribPointer(i + 1, 4, gl.UNSIGNED_BYTE, true, 10 * skip, 6); };

// ---------- Pointer ----------
const ptr = { x: 9, y: 9, gx: 0, gy: 0, yaw: 0, pitch: 0, drag: null, down: null, moved: false, seen: 0 };
// A finger only drags the dots when it moves sideways. Up and down always scrolls the page (touch-action in style.css), and the browser then cancels the pointer.
addEventListener('pointermove', e => {
  const touch = e.pointerType === 'touch'; if (touch && !ptr.down) return; const x = e.clientX / cv.clientWidth * 2 - 1, y = 1 - e.clientY / cv.clientHeight * 2;
  if (ptr.down && !ptr.drag && Math.hypot(e.clientX - ptr.down[0], touch ? 0 : e.clientY - ptr.down[1]) > (touch ? 8 : 4)) { ptr.drag = [e.clientX, e.clientY]; calm = false; document.body.classList.add('dragging'); }
  if (ptr.x < 5 && (!touch || ptr.drag)) push(x, y, x - ptr.x, y - ptr.y, !!ptr.drag); ptr.x = x; ptr.y = y; ptr.seen = performance.now();
  if (ptr.drag) { ptr.yaw += (e.clientX - ptr.drag[0]) * .05; ptr.drag = [e.clientX, e.clientY]; }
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
const size = () => { const d = Math.min(devicePixelRatio || 1, 2) * scale; W = Math.max(1, Math.round(cv.clientWidth * d)); H = Math.max(1, Math.round(cv.clientHeight * d)); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } layout(); };
function enter(near, L) {
  cur = near; root.style.setProperty('--now', L.fg); $('meta[name=theme-color]').content = L.bg; document.body.classList.toggle('at-top', near === 0); document.body.classList.toggle('in-list', near === secs.length - 1);
  $$('#strip a').forEach((a, k) => k === near - 1 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
}
// Text steps out of the way while the dots travel.
const fade = (i, j, t) => secs.forEach((s, k) => { const v = small() ? 1 : k === i && k === j ? 1 : k === i ? Math.max(0, 1 - t * 3.2) : k === j ? Math.max(0, 1 - (1 - t) * 3.2) : 0, o = v.toFixed(2); if (s.dataset.o !== o) { s.dataset.o = o; s.style.opacity = o; } });
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000); last = now;
  const time = still ? 4 : (now - t0) / 1000; let [i, j, t] = where();
  if (small()) { // a flick or a tap can skip ahead, so the dots follow at their own pace, from at most one section away
    const u = i + t; if (still || flow < 0) flow = u; if (Math.abs(u - flow) > 1) flow = u - Math.sign(u - flow); flow += (u - flow) * (1 - Math.exp(-dt * 9)); if (Math.abs(u - flow) < .002) flow = u; i = Math.floor(flow); t = flow - i; j = t ? i + 1 : i;
  } else flow = -1;
  fade(i, j, t); if (still) t = t > .5 ? 1 : 0;
  const near = t > .5 ? j : i, sa = secs[i].dataset.shape; let sb = secs[j].dataset.shape; if (near !== cur) enter(near, look[secs[near].dataset.shape]);
  const bg = mix3(rgb(look[sa].bg), rgb(look[sb].bg), Math.max(0, Math.min(1, (t - .2) / .6))); const css = `rgb(${bg.map(v => Math.round(v * 255))})`; if (css !== live) { live = css; root.style.backgroundColor = css; root.style.setProperty('--live', css); }
  let back = bg; if (small()) {
    const o = Math.max(0, 1 - (i ? 1 : t) * 4).toFixed(2), m = $('.minis'); if (m.style.opacity !== o) { m.style.opacity = o; m.style.visibility = o === '0.00' ? 'hidden' : ''; }
    if (i === secs.length - 1) return; if (j === secs.length - 1) { j = i; t = 0; sb = sa; back = rgb(look[sa].bg); } // the picture scrolls off with the last project
  }
  if (dead) return;
  let A = sa === 'index' ? 'name' : sa, B = sb === 'index' ? 'name' : sb;
  if (sa === 'index' && sb === 'index') { // in the list, changes run on a clock instead of on scroll
    if (idx.t >= 1 && idx.want !== idx.to) { load(idx.want); if (buf[idx.want].gl) { idx.from = idx.to; idx.to = idx.want; idx.t = 0; } }
    idx.t = still ? 1 : Math.min(1, idx.t + dt / .75); A = idx.from; B = idx.to; t = idx.t; if (t >= 1) { A = B; t = 0; }
  } else if (idx.to !== 'name') { idx.from = idx.to = idx.want = 'name'; idx.t = 1; }
  for (const k of [near, near + 1, near - 1]) { const n = secs[k]?.dataset.shape; if (n) load(n === 'index' ? 'name' : n); }
  gl.viewport(0, 0, W, H); gl.clearColor(...back, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  if (!buf[A]?.gl) A = buf[B]?.gl ? B : held; if (!buf[B]?.gl) B = A; if (!buf[A]?.gl) return; held = t > .5 ? B : A;
  // With no mouse, the eye and the headset follow a slow wander instead.
  const idle = !ptr.seen || now - ptr.seen > 6000, fa = frameOf(sa, A, W, H), fb = frameOf(sb, B, W, H), clamp = (v, m) => Math.max(-m, Math.min(m, v)), e = 1 - Math.exp(-dt * 8);
  ptr.gx += ((idle ? Math.sin(time * .6) * .8 : clamp((ptr.x - fb.f[0]) * 1.5, 1.2)) - ptr.gx) * e; ptr.gy += ((idle ? Math.sin(time * .43 + 1) * .5 : clamp((ptr.y - fb.f[1]) * 1.4, 1)) - ptr.gy) * e;
  if (!ptr.drag) { const r = Math.exp(-dt * .9); ptr.yaw *= r; ptr.pitch *= r; }
  const pose = f => mat(f.s.yaw + (still ? 0 : Math.sin(time * .28 + f.s.id) * f.s.sway) + ptr.yaw, f.s.pitch + ptr.pitch), uses = n => A === n || B === n;
  aux.fill(0);
  if (uses('opto')) for (let r = 0; r < 3; r++) for (let k = 0; k < 8; k++) { const dx = (k - 3.5) / 3.5 - ptr.gx * 1.05, dy = (1 - r) * .8 - ptr.gy; aux[(r * 8 + k) * 4] = Math.exp(-(dx * dx * 7 + dy * dy * 1.6)) * (still || Math.sin(time * 12.6) > -.35 ? 1 : .15); }
  else if (uses('race') && cars.p) { const f = time * 8 % 538, k = f | 0, u = f - k; for (let c = 0; c < 22; c++) for (let q = 0; q < 3; q++) { const a = cars.p[(k * 22 + c) * 3 + q], b = cars.p[((k + 1) * 22 + c) * 3 + q]; aux[c * 4 + q] = (a + (b - a) * u) / 16384; } }
  if (uses('name')) minis((B === 'name' ? sb : sa) === 'index', W, H, dt);
  if (uses('rocket') && cars.f) { // half speed, then a few seconds standing on the deck
    const f = cars.f, n = f.length / 8 - 1, c = time % 13, u = still ? 60 : Math.min(n, c * 15), k = Math.min(n - 1, u | 0), w = u - k, v = q => f[k * 8 + q] + (f[k * 8 + 8 + q] - f[k * 8 + q]) * w, off = u >= n ? Math.max(0, 1 - (c - n / 15) * 3) : 1;
    gl.uniform4f(U.uRk, v(0), v(1), v(2), 0); gl.uniform4f(U.uUp, v(3), v(4), v(5), v(6) * off); gl.uniform1f(U.uNow, u >= n ? 900 : 10 + 240 * u / n);
  }
  if (uses('ftc')) gl.uniform4fv(U.uBot, drive(still ? 3 : time));
  if (settle(dt)) field();
  const cyc = still ? 1 : Math.min(1, time % 20 / 14), bk = still ? 9 : time % 4.7, blink = bk < .34 ? Math.sin(bk / .34 * Math.PI) ** 2 : 0, skip = small() || slow > 1 ? 2 : 1;
  bind(A, 0, skip); bind(B, 2, skip);
  gl.uniform1i(U.uA, S[A].id); gl.uniform1i(U.uB, S[B].id); gl.uniformMatrix4fv(U.uMA, false, pose(fa)); gl.uniformMatrix4fv(U.uMB, false, pose(fb)); gl.uniform4fv(U.uFA, fa.f); gl.uniform4fv(U.uFB, fb.f);
  gl.uniform2f(U.uProj, 5 * H / W, 5); gl.uniform2f(U.uGaze, ptr.gx * .8, ptr.gy * .8); gl.uniform1f(U.uT, t); gl.uniform1f(U.uTime, time); gl.uniform1f(U.uBlink, blink); gl.uniform1f(U.uCyc, cyc); gl.uniform4fv(U.uAux, aux); gl.uniform4fv(U.uMini, mini); gl.uniform3fv(U.uBg, back);
  gl.uniform1f(U.uDot, (small() ? Math.min(W * .0092, H * .013) : Math.min(H * .0046, W * .0062)) * (skip > 1 && !small() ? 1.35 : 1)); gl.drawArrays(gl.POINTS, 0, N / skip);
  // If frames keep running long, draw at a lower resolution, then draw half the dots.
  if (time > 4 && dt > .03 && dt < .099) { if (++bad > 90 && slow < 2) { bad = 0; if (++slow === 1) { scale = .7; size(); } } } else bad = Math.max(0, bad - 1);
}
if (gl && !setup()) dead = true; if (dead) { root.classList.add('no-gl'); cv.style.display = 'none'; }
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); dead = true; }); cv.addEventListener('webglcontextrestored', () => { for (const k in buf) delete buf[k]; dead = !setup(); });
const dock = () => { (small() ? view : $('.hero')).append($('.minis')); $('.minis').style.cssText = ''; flow = -1; size(); }; phone.addEventListener('change', dock); dock(); // the labels sit on the pinned picture on phones
addEventListener('resize', size); new ResizeObserver(layout).observe(document.body); size(); requestAnimationFrame(frame);
if (location.hash.length > 1) document.fonts.ready.then(() => { document.getElementById(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' }); layout(); });
