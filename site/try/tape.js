// A small simulation of the tape-following car. The steering numbers come from the real script; the floor, car and speed are simplified.
const KP = .55, KD = .06, NEAR = .7, SMOOTH = .6, MAX_STEER = .45, SLOW = .5, MAX_D = .15, LOST = .6, ROI = .55;
const $ = q => document.querySelector(q), floor = $('#floor'), f = floor.getContext('2d'), tape = document.createElement('canvas'), t = tape.getContext('2d', { willReadFrequently: true }), cam = $('#cam'), c = cam.getContext('2d'), CW = cam.width, CH = cam.height, view = c.createImageData(CW, CH);
let W = 0, H = 0, M = 1, px = null, car, start, pen = null, stroke = [], err = null, prev = 0, seen = 0, steer = 0, going = 0, dirty = true;

// M is pixels per metre, so the car keeps the same size next to the tape on every screen. The floor is about 5 metres across on a computer.
const size = () => { const r = floor.getBoundingClientRect(); if (Math.round(r.width) === W && Math.round(r.height) === H) return; W = Math.round(r.width); H = Math.round(r.height); M = Math.max(Math.min(W / 5.2, H / 2.9), 92); const d = Math.min(devicePixelRatio || 1, 2); floor.width = W * d; floor.height = H * d; f.setTransform(d, 0, 0, d, 0, 0); tape.width = W; tape.height = H; track(); };
const lay = pts => { t.strokeStyle = '#F2C21A'; t.lineWidth = .05 * M; t.lineCap = t.lineJoin = 'round'; t.beginPath(); pts.forEach(([x, y], i) => i ? t.lineTo(x, y) : t.moveTo(x, y)); t.stroke(); dirty = true; };
const put = (x, y, a) => { start = [x, y, a]; car = { x, y, a }; err = null; prev = 0; steer = 0; seen = performance.now(); };
const track = () => { // a gentle closed loop that fits the floor
  t.clearRect(0, 0, W, H); const p = [], m = .42 * M, rx = W / 2 - m, ry = H / 2 - m; for (let i = 0; i <= 240; i++) { const a = i / 240 * Math.PI * 2, k = 1 - .1 * (1 - Math.cos(a * 3)) / 2; p.push([W / 2 + rx * Math.cos(a) * k, H / 2 + ry * Math.sin(a) * k]); }
  lay(p); put(p[150][0], p[150][1], Math.atan2(p[151][1] - p[150][1], p[151][0] - p[150][0]));
};

// The camera sits 12 cm up at the front and looks down at the floor. Each row of its picture is a distance ahead, each column a direction.
const yellow = (x, y) => { x |= 0; y |= 0; return x >= 0 && y >= 0 && x < W && y < H && px[(y * W + x) * 4 + 3] > 90; };
const look = () => {
  if (dirty) { px = t.getImageData(0, 0, W, H).data; dirty = false; }
  const ca = Math.cos(car.a), sa = Math.sin(car.a), d = view.data, top = CH * ROI | 0, sum = [0, 0, 0], n = [0, 0, 0];
  for (let r = 0; r < CH; r++) {
    const ahead = .11 / Math.max(.02, (r / CH - .3) * 1.05), near = r >= top, band = Math.min(2, (r - top) / ((CH - top) / 3) | 0);
    for (let q = 0; q < CW; q++) {
      const s = (q / (CW - 1) * 2 - 1), z = (ahead + .18) * M, w = s * ahead * 1.05 * M, hit = r > CH * .34 && yellow(car.x + ca * z - sa * w, car.y + sa * z + ca * w), i = (r * CW + q) * 4;
      if (hit && near) { sum[band] += s; n[band]++; }
      const g = r < CH * .34 ? 58 : 150 - ahead * 18; d[i] = hit ? 246 : g; d[i + 1] = hit ? 200 : g + 2; d[i + 2] = hit ? 30 : g + 6; d[i + 3] = near ? 255 : 120;
    }
  }
  c.putImageData(view, 0, 0); c.strokeStyle = 'rgb(255 255 255 / .55)'; c.lineWidth = 1; for (let b = 0; b < 3; b++) { const y = Math.round(top + b * (CH - top) / 3) + .5; c.beginPath(); c.moveTo(0, y); c.lineTo(CW, y); c.stroke(); }
  const off = b => n[b] > 14 ? sum[b] / n[b] : null, far = off(0), close = off(2);
  return close !== null && far !== null ? [NEAR * close + (1 - NEAR) * far, far - close] : close !== null ? [close, 0] : far !== null ? [far, 0] : null;
};

const drive = (dt, now) => {
  const r = look(); let v = 0, word;
  if (r) {
    seen = now; err = err === null ? r[0] : SMOOTH * err + (1 - SMOOTH) * r[0]; const D = Math.max(-MAX_D, Math.min(MAX_D, KD * (err - prev) / dt)); prev = err;
    steer = Math.max(-MAX_STEER, Math.min(MAX_STEER, KP * err + D)); const effort = Math.min(1, Math.abs(err) + Math.abs(r[1])); v = .62 * (1 - SLOW * effort); word = effort > .45 ? 'Bend ahead, slowing down' : 'Following the tape';
  } else if (now - seen < LOST * 1000) { v = .25; word = 'Lost it for a moment'; } else { steer = 0; err = null; prev = 0; word = 'No tape in view, so it stopped'; }
  going += (v - going) * Math.min(1, dt * 8); if (!r && v === 0) going = 0;
  car.a += going / .256 * Math.tan(steer) * dt; car.x += Math.cos(car.a) * going * M * dt; car.y += Math.sin(car.a) * going * M * dt;
  if ($('#state').textContent !== word) $('#state').textContent = word;
};

const draw = () => {
  f.fillStyle = '#8E9196'; f.fillRect(0, 0, W, H); f.strokeStyle = 'rgb(0 0 0 / .1)'; f.lineWidth = 1; f.beginPath(); for (let x = M * .6; x < W; x += M * .6) { f.moveTo(x, 0); f.lineTo(x, H); } for (let y = M * .6; y < H; y += M * .6) { f.moveTo(0, y); f.lineTo(W, y); } f.stroke();
  f.drawImage(tape, 0, 0, W, H); f.save(); f.translate(car.x, car.y); f.rotate(car.a); f.scale(M, M);
  f.fillStyle = 'rgb(255 255 255 / .2)'; f.beginPath(); f.moveTo(.2, -.03); f.lineTo(.62, -.46); f.lineTo(.62, .46); f.lineTo(.2, .03); f.fill();
  f.fillStyle = '#17181B'; for (const [x, y, s] of [[-.12, -.1, 0], [-.12, .1, 0], [.13, -.1, steer], [.13, .1, steer]]) { f.save(); f.translate(x, y); f.rotate(s); f.fillRect(-.04, -.018, .08, .036); f.restore(); }
  f.fillStyle = '#C62F2B'; f.beginPath(); f.roundRect(-.2, -.085, .4, .17, .035); f.fill(); f.fillStyle = '#22252A'; f.beginPath(); f.roundRect(-.09, -.065, .16, .13, .02); f.fill(); f.fillStyle = '#F2F0EA'; f.beginPath(); f.arc(.16, 0, .018, 0, 7); f.fill(); f.restore();
};

const spot = e => { const r = floor.getBoundingClientRect(); return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * H / r.height]; };
floor.addEventListener('pointerdown', e => { if (e.button) return; floor.setPointerCapture(e.pointerId); pen = spot(e); stroke = [pen]; });
floor.addEventListener('pointermove', e => {
  if (!pen) return; const p = spot(e); if (Math.hypot(p[0] - pen[0], p[1] - pen[1]) < 5) return;
  if (stroke.length === 1) t.clearRect(0, 0, W, H); // a new drawing replaces the old tape
  stroke.push(p); lay([pen, p]); pen = p; if (stroke.length === 9) { const a = stroke[0], b = stroke[8]; put(a[0], a[1], Math.atan2(b[1] - a[1], b[0] - a[0])); }
});
for (const n of ['pointerup', 'pointercancel']) floor.addEventListener(n, () => { if (pen && stroke.length > 20 && Math.hypot(pen[0] - stroke[0][0], pen[1] - stroke[0][1]) < .45 * M) lay([pen, stroke[0]]); pen = null; }); // nearly closed loops are joined up
$('#reset').onclick = track; $('#again').onclick = () => put(...start);

let last = 0; const tick = now => { requestAnimationFrame(tick); const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; if (!pen || stroke.length < 30) { if (pen) seen = now; else drive(dt, now); } else drive(dt, now); draw(); };
new ResizeObserver(size).observe(floor); size(); requestAnimationFrame(tick); window.demo = { get car() { return car; }, get W() { return W; }, get H() { return H; } };
