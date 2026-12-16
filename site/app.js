import { projects, github } from './projects.js';
import { VS, FS } from './shaders.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, big = projects.filter(p => p.shape);

// ---------- Page content ----------
$('#gh').href = $('#gh2').href = github;
const links = p => p.links.map(([t, u]) => `<a href="${u}" target="_blank" rel="noopener" aria-label="${t}: ${p.name}">${t}</a>`).join('');
$('#stages').innerHTML = big.map(p => `<section class="stage" id="${p.id}" data-shape="${p.shape}" style="--bg:${p.bg};--fg:${p.fg}"><div class="copy"><h2>${p.name.replace(/\S+-\S+/, '<span>$&</span>')}</h2><p class="line">${p.line}</p><p class="text">${p.text}</p>
<ul class="facts">${p.facts.map(f => `<li>${f}</li>`).join('')}</ul><div class="links">${links(p)}</div><div class="pics">${p.pics.map((c, i) => `<button data-pic="${p.shape}-${i + 1}" aria-label="Enlarge: ${c}"><img src="img/${p.shape}-${i + 1}-s.webp" alt="${c}" width="360" height="240" loading="lazy"></button>`).join('')}</div></div>
<p class="dotnote">${matchMedia('(hover: none)').matches && p.touch || p.dots}</p></section>`).join('');
$('#strip').innerHTML = big.map(p => `<a href="#${p.id}">${p.name}</a>`).join('');
$('#rows').innerHTML = projects.map(p => `<li data-type="${p.type}" data-shape="${p.shape || ''}"><time>${p.year}</time><div><b>${p.shape ? `<a href="#${p.id}">${p.name}</a>` : p.name}</b><span>${p.line}</span></div><div class="go">${links(p)}</div></li>`).join('');
$('.filters').innerHTML = ['All', ...new Set(projects.map(p => p.type))].map((t, i) => `<button aria-pressed="${!i}">${t}</button>`).join('');
$('.filters').onclick = e => { const b = e.target.closest('button'); if (!b) return; $$('.filters button').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('#rows li').forEach(l => l.hidden = b.textContent !== 'All' && l.dataset.type !== b.textContent); };

const box = $('#box'); let pics = [], at = 0;
const show = i => { at = (i + pics.length) % pics.length; const b = pics[at], c = $('img', b).alt; $('img', box).src = `img/${b.dataset.pic}.webp`; $('img', box).alt = $('p', box).textContent = c; };
document.addEventListener('click', e => { const b = e.target.closest('[data-pic]'); if (b) { pics = $$('button', b.parentElement); show(pics.indexOf(b)); box.showModal(); } });
box.onclick = e => { const g = e.target.dataset?.go; if (g === '0' || e.target === box) box.close(); else if (g) show(at + +g); };
box.onkeydown = e => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); };

// ---------- Which section are we in ----------
const secs = $$('section[data-shape]'); let stops = [];
// Each section holds its shape from scroll position a to b. Between one's b and the next one's a, the dots travel.
const layout = () => { const h = innerHeight, y = scrollY; stops = secs.map(s => { const r = s.getBoundingClientRect(), t = r.top + y; return { t, a: t - h * .12, b: Math.max(t + r.height - h * .88, t + h * .12) }; }); stops[0].a = -1e9; stops.at(-1).b = 1e9; };
const where = () => { const y = scrollY; for (let i = 0; i < stops.length; i++) if (y <= stops[i].b) { if (y >= stops[i].a || !i) return [i, i, 0]; const p = stops[i - 1].b; return [i - 1, i, (y - p) / (stops[i].a - p)]; } const n = stops.length - 1; return [n, n, 0]; };

// ---------- How each shape sits in view ----------
// yaw/pitch in degrees, hw/hh half the width and height it needs, sway how far it rocks, dot relative dot size
const S = {
  name: { id: 0, yaw: 0, pitch: 0, hw: 1.06, hh: .46, sway: 5, dot: 1 }, iris: { id: 1, yaw: 0, pitch: 0, hw: 1.3, hh: 1, sway: 7, dot: 1 },
  opto: { id: 2, yaw: 24, pitch: 12, hw: 1.3, hh: .9, sway: 12, dot: 1 }, flood: { id: 3, yaw: -14, pitch: 42, hw: 1.62, hh: 1.12, sway: 8, dot: 1.1 },
  cave: { id: 4, yaw: 20, pitch: 42, hw: 1.6, hh: 1, sway: 16, dot: .95 }, car: { id: 5, yaw: 38, pitch: 16, hw: 1.32, hh: .8, sway: 12, dot: .95 },
  race: { id: 6, yaw: 12, pitch: 46, hw: 1.55, hh: .85, sway: 8, dot: 1 }, kart: { id: 7, yaw: -8, pitch: -10, hw: 1.24, hh: 1, sway: 5, dot: .9 } };
const PAPER = { bg: '#DDE3E6', fg: '#12161A' }, look = { name: PAPER, index: PAPER }; big.forEach(p => look[p.shape] = p);
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), mix3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const small = () => innerWidth <= 760;
const frameOf = (sec, sh, W, H, k) => { // where on screen a shape goes: centre x, y, scale, dot size
  const s = S[sh], phone = small(), asp = W / H; let cx = 0, cy = 0, w = .9, h = .7, vis = 1;
  if (sec === 'name') { cy = phone ? .12 : .14; w = phone ? .9 : .94; h = phone ? .6 : .72; }
  else if (sec === 'index') { if (phone) vis = 0; cx = .66; w = .29; }
  else if (phone) { cy = .46 + 2 * Math.max(0, Math.min(scrollY, stops[k].b) - stops[k].t) / innerHeight; h = .4; } else { const l = (Math.min(56, Math.max(20, innerWidth * .034)) + 432) / innerWidth * 2 - .95; cx = (l + .98) / 2; w = (.98 - l) / 2; cy = .06; h = .74; } // beside the 27rem text column
  const z = Math.min(w * asp / s.hw, h / s.hh); return { f: [cx, cy, z, s.dot * vis * Math.min(1.25, Math.max(.62, z * 1.15))], s };
};
const mat = (yaw, pitch) => { const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); return [ca, sa * sb, -sa * cb, 0, 0, cb, sb, 0, sa, -ca * sb, ca * cb, 0, 0, 0, 0, 1]; };

// ---------- WebGL ----------
const cv = $('#dots'), gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
let U, dead = !gl; const buf = {}, N = 48000, cars = {};
function setup() {
  const pr = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }
  gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { console.error(gl.getProgramInfoLog(pr)); return false; }
  gl.useProgram(pr); U = new Proxy({}, { get: (o, k) => k in o ? o[k] : o[k] = gl.getUniformLocation(pr, k) });
  gl.bindVertexArray(gl.createVertexArray()); for (let i = 0; i < 4; i++) gl.enableVertexAttribArray(i); gl.enable(gl.DEPTH_TEST); return true;
}
const get = async f => { const r = await fetch(`data/${f}.bin`); if (!r.ok) throw Error(f); return r.arrayBuffer(); };
const load = n => { if (buf[n]) return; const o = buf[n] = {}; (async () => { const d = await get(n); if (n === 'race') cars.p = new Int16Array(await get('cars')); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); o.gl = b; })().catch(e => { console.error(e); setTimeout(() => delete buf[n], 4000); }); };
// 10 bytes per dot. Phones read every second dot.
const bind = (n, i, skip) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf[n].gl); gl.vertexAttribPointer(i, 3, gl.SHORT, false, 10 * skip, 0); gl.vertexAttribPointer(i + 1, 4, gl.UNSIGNED_BYTE, true, 10 * skip, 6); };

// ---------- Pointer ----------
const ptr = { x: 9, y: 9, gx: 0, gy: 0, yaw: 0, pitch: 0, drag: null, seen: 0 };
addEventListener('pointermove', e => {
  if (e.pointerType === 'touch') return; ptr.x = e.clientX / innerWidth * 2 - 1; ptr.y = 1 - e.clientY / innerHeight * 2; ptr.seen = performance.now();
  if (ptr.drag) { ptr.yaw += (e.clientX - ptr.drag[0]) * .35; ptr.pitch = Math.max(-35, Math.min(35, ptr.pitch + (e.clientY - ptr.drag[1]) * .25)); ptr.drag = [e.clientX, e.clientY]; }
});
addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0 && e.target.closest?.('.stage') && !e.target.closest('.copy, a, button, .dotnote')) { ptr.drag = [e.clientX, e.clientY]; document.body.classList.add('dragging'); e.preventDefault(); } });
const drop = () => { ptr.drag = null; document.body.classList.remove('dragging'); }; for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, drop);

// Pointing at a row in the list turns the dots into that project.
const idx = { from: 'name', to: 'name', t: 1, want: 'name' };
$$('#rows li').forEach(l => { const on = v => { $$('#rows li').forEach(x => x.classList.toggle('on', v && x === l)); idx.want = v && l.dataset.shape || 'name'; }; l.onpointerenter = e => e.pointerType !== 'touch' && on(true); l.onpointerleave = () => on(false); l.onfocusin = () => on(true); l.onfocusout = () => on(false); });

// ---------- Frame ----------
let W = 0, H = 0, last = 0, cur = -1, slow = 0, bad = 0, scale = 1, held = 'name', live = ''; const t0 = performance.now(), aux = new Float32Array(96);
const size = () => { const d = Math.min(devicePixelRatio || 1, 2) * scale; W = Math.max(1, Math.round(cv.clientWidth * d)); H = Math.max(1, Math.round(cv.clientHeight * d)); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } layout(); };
function enter(near, L) {
  cur = near; root.style.setProperty('--now', L.fg); $('meta[name=theme-color]').content = L.bg; document.body.classList.toggle('at-top', near === 0); document.body.classList.toggle('in-list', near === secs.length - 1);
  $$('#strip a').forEach((a, k) => k === near - 1 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
}
// Text steps out of the way while the dots travel.
const fade = (i, j, t) => secs.forEach((s, k) => { const v = k === i && k === j ? 1 : k === i ? Math.max(0, 1 - t * 3.2) : k === j ? Math.max(0, 1 - (1 - t) * 3.2) : 0, o = v.toFixed(2); if (s.dataset.o !== o) { s.dataset.o = o; s.style.opacity = o; } });
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000); last = now;
  const time = still ? 4 : (now - t0) / 1000; let [i, j, t] = where(); fade(i, j, t); if (still) t = t > .5 ? 1 : 0;
  const near = t > .5 ? j : i, sa = secs[i].dataset.shape, sb = secs[j].dataset.shape; if (near !== cur) enter(near, look[secs[near].dataset.shape]);
  const bg = mix3(rgb(look[sa].bg), rgb(look[sb].bg), Math.max(0, Math.min(1, (t - .2) / .6))); const css = `rgb(${bg.map(v => Math.round(v * 255))})`; if (css !== live) { live = css; root.style.backgroundColor = css; root.style.setProperty('--live', css); }
  if (dead) return;
  let A = sa === 'index' ? 'name' : sa, B = sb === 'index' ? 'name' : sb;
  if (sa === 'index' && sb === 'index') { // in the list, changes run on a clock instead of on scroll
    if (idx.t >= 1 && idx.want !== idx.to) { load(idx.want); if (buf[idx.want].gl) { idx.from = idx.to; idx.to = idx.want; idx.t = 0; } }
    idx.t = still ? 1 : Math.min(1, idx.t + dt / .75); A = idx.from; B = idx.to; t = idx.t; if (t >= 1) { A = B; t = 0; }
  } else if (idx.to !== 'name') { idx.from = idx.to = idx.want = 'name'; idx.t = 1; }
  for (const k of [near, near + 1, near - 1]) { const n = secs[k]?.dataset.shape; if (n) load(n === 'index' ? 'name' : n); }
  gl.viewport(0, 0, W, H); gl.clearColor(...bg, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  if (!buf[A]?.gl) A = buf[B]?.gl ? B : held; if (!buf[B]?.gl) B = A; if (!buf[A]?.gl) return; held = t > .5 ? B : A;
  // With no mouse, the eye and the headset follow a slow wander instead.
  const idle = !ptr.seen || now - ptr.seen > 6000, fa = frameOf(sa, A, W, H, i), fb = frameOf(sb, B, W, H, j), clamp = (v, m) => Math.max(-m, Math.min(m, v)), e = 1 - Math.exp(-dt * 8);
  ptr.gx += ((idle ? Math.sin(time * .6) * .8 : clamp((ptr.x - fb.f[0]) * 1.5, 1.2)) - ptr.gx) * e; ptr.gy += ((idle ? Math.sin(time * .43 + 1) * .5 : clamp((ptr.y - fb.f[1]) * 1.4, 1)) - ptr.gy) * e;
  if (!ptr.drag) { const r = Math.exp(-dt * .9); ptr.yaw *= r; ptr.pitch *= r; }
  const pose = f => mat(f.s.yaw + (still ? 0 : Math.sin(time * .28 + f.s.id) * f.s.sway) + ptr.yaw, f.s.pitch + ptr.pitch), uses = n => A === n || B === n;
  aux.fill(0);
  if (uses('opto')) for (let r = 0; r < 3; r++) for (let k = 0; k < 8; k++) { const dx = (k - 3.5) / 3.5 - ptr.gx * 1.05, dy = (1 - r) * .8 - ptr.gy; aux[(r * 8 + k) * 4] = Math.exp(-(dx * dx * 7 + dy * dy * 1.6)) * (still || Math.sin(time * 12.6) > -.35 ? 1 : .15); }
  else if (uses('race') && cars.p) { const f = time * 8 % 538, k = f | 0, u = f - k; for (let c = 0; c < 22; c++) for (let q = 0; q < 3; q++) { const a = cars.p[(k * 22 + c) * 3 + q], b = cars.p[((k + 1) * 22 + c) * 3 + q]; aux[c * 4 + q] = (a + (b - a) * u) / 16384; } }
  const cyc = still ? 1 : Math.min(1, time % 20 / 14), bk = still ? 9 : time % 4.7, blink = bk < .34 ? Math.sin(bk / .34 * Math.PI) ** 2 : 0, skip = small() || slow > 1 ? 2 : 1;
  bind(A, 0, skip); bind(B, 2, skip);
  gl.uniform1i(U.uA, S[A].id); gl.uniform1i(U.uB, S[B].id); gl.uniformMatrix4fv(U.uMA, false, pose(fa)); gl.uniformMatrix4fv(U.uMB, false, pose(fb)); gl.uniform4fv(U.uFA, fa.f); gl.uniform4fv(U.uFB, fb.f);
  gl.uniform2f(U.uProj, 5 * H / W, 5); gl.uniform2f(U.uGaze, ptr.gx * .8, ptr.gy * .8); gl.uniform2f(U.uPtr, still ? 9 : ptr.x, ptr.y); gl.uniform1f(U.uT, t); gl.uniform1f(U.uTime, time); gl.uniform1f(U.uBlink, blink); gl.uniform1f(U.uCyc, cyc); gl.uniform4fv(U.uAux, aux); gl.uniform3fv(U.uBg, bg);
  gl.uniform1f(U.uDot, Math.min(H * .0046, W * .0062 + (small() ? W * .003 : 0)) * (skip > 1 && !small() ? 1.35 : 1)); gl.drawArrays(gl.POINTS, 0, N / skip);
  // If frames keep running long, draw at a lower resolution, then draw half the dots.
  if (time > 4 && dt > .03 && dt < .099) { if (++bad > 90 && slow < 2) { bad = 0; if (++slow === 1) { scale = .7; size(); } } } else bad = Math.max(0, bad - 1);
}
if (gl && !setup()) dead = true; if (dead) { root.classList.add('no-gl'); cv.style.display = 'none'; }
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); dead = true; }); cv.addEventListener('webglcontextrestored', () => { for (const k in buf) delete buf[k]; dead = !setup(); });
addEventListener('resize', size); new ResizeObserver(layout).observe(document.body); size(); requestAnimationFrame(frame);
if (location.hash.length > 1) document.fonts.ready.then(() => { document.getElementById(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' }); layout(); });
