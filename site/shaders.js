// Each dot belongs to two shapes at once, A and B. uT slides it from one to the other.
// pose() brings a shape to life: cA.a / cB.a is the `extra` byte written by tools/bake.py.
export const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec3 pA; layout(location=1) in vec4 cA; layout(location=2) in vec3 pB; layout(location=3) in vec4 cB;
uniform int uA, uB; uniform mat4 uMA, uMB; uniform vec4 uFA, uFB; uniform vec2 uProj, uGaze; uniform float uTurn, uT, uTime, uDot, uBlink, uCyc; uniform vec4 uAux[24]; uniform vec4 uMini[16], uBot, uRk, uUp; uniform float uNow; uniform sampler2D uField; uniform vec3 uBg;
out vec3 vC;
float H(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
vec3 pose(int id, vec3 q, vec4 c, mat4 M, out vec3 col, out float s) {
  vec3 p = q / 16384.; col = c.rgb; s = 1.; float e = c.a * 255., k = float(gl_VertexID);
  if (id == 0) { // the opening: a small turning copy of each project (extra is its number)
    vec4 m = uMini[int(e + .5) - 1]; float a = e > 8.5 && e < 9.5 ? uTime * .45 : sin(uTime * .55 + e * 1.7) * .55; a += (m.w - 1.) * 1.2 + uTurn; float ca = cos(a), sa = sin(a); p = vec3(p.x * ca + p.z * sa, p.y + .05 * sin(uTime * .9 + e * 2.1), p.z * ca - p.x * sa); p = vec3(m.xy, 0.) + p * m.z * m.w;
    col = min(col * 1.2, 1.); }
  else if (id == 1) { // eye: extra < 250 is the iris, the rest are the lids
    float open = 1. - uBlink, u = min(abs(p.x) / 1.22, 1.);
    if (e < 250.) {
      float n = clamp((length(p.xy) / .62 - .36) / .64, 0., 1.); p.xy *= 1. + .16 * sin(uTime * .7) * (1. - n); p.xy += uGaze * vec2(.30, .17); p.z -= dot(uGaze, uGaze) * .06; u = min(abs(p.x) / 1.22, 1.);
      float top = mix(.78 * (1. - pow(u, 2.2)), -.42 * (1. - u * u), uBlink); if (p.y > top - .02 || p.y < -.60 * (1. - u * u) + .02) s = 0.;
    } else if (p.y > -.1 * (1. - u)) { float lid = .78 * (1. - pow(u, 2.2)); p.y = mix(p.y, -.42 * (1. - u * u) + (p.y - lid), uBlink); }
  }
  else if (id == 2) { if (e > .5) { // headset: extra is the motor number
    float a = uAux[int(e + .5) - 1].x; vec3 n = normalize(vec3(p.x, 0., p.z)); p += n * (.05 * a + .022 * a * sin(uTime * 70. + e)) + (vec3(H(k), H(k + 7.), H(k + 3.)) - .5) * .02 * a; col = mix(col, vec3(1., .93, .42), a * .9); s = 1. + a * .35; } }
  else if (id == 3) { if (e < 252.) { float w = uCyc * 255. - e; // flood: extra below 252 is water, by when it got there. It wells up to its highest level
    if (w < 0.) s = 0.; else { float f = exp(-w * .09), g = .5 + .5 * sin(uTime * 1.6 + p.x * 34. + p.z * 23.); p.y += .003 * g - .018 * f; col = mix(col * (.9 + .25 * g), vec3(.8, .95, 1.), f * .75); s = 1.18; } } }
  else if (id == 4) { float w = uCyc * 255. - e; if (w < 0.) s = 0.; else { float f = exp(-w * .35); col = mix(col, vec3(1.), f * .8); s = 1. + f * 1.1; } } // cave: when the laser hit it
  else if (id == 5) { if (e > 250.) { p.x = mod(p.x + uTime * WIND + 1.6, 3.2) - 1.6; s = .9 * smoothstep(1.35, .8, abs(p.x)); } } // car: road streaks
  else if (id == 6) { if (e > .5) { p += uAux[int(e + .5) - 1].xyz; s = 1.1; } } // race: extra is the car number
  else if (id == 7) { // karts: extra is how far round the lap
    float lane = floor((p.x + 1.224) / .272) + 9. * floor((p.y + .9) / .2), d = fract(uTime * (.07 + .03 * H(lane)) + H(lane + 3.) - c.a);
    if (d < .05) { float f = 1. - d / .05; col = mix(col, vec3(1., .25, .22), smoothstep(0., .3, f)); s = 1. + 1.9 * f; p.z += .01 * f; } }
  else if (id == 8) { // rocket: extra 1 body, 2 flame, 3 ship, 4 sea, 10 and up the planned paths
    if (e < 2.5) {
      vec3 up = uUp.xyz, x = normalize(vec3(up.y, -up.x, 0.)), z = cross(x, up); float f = 0.;
      if (e > 1.5) { f = fract((-.2417 - p.y) / .4333 + uTime * 2.1); p.y = -.2417 - f * .46 * uUp.w; p.xz *= 1. + f * 1.1 - f * f * 1.6; col = mix(vec3(1., .97, .85), mix(vec3(1., .78, .3), vec3(1., .42, .16), f), smoothstep(0., .35, f)); s = uUp.w > .04 ? 1.35 - f * .7 : 0.; }
      p = uRk.xyz + x * p.x + up * p.y + z * p.z;
      if (e > 1.5 && p.y < -.925) { float a = H(k) * 6.2832, d = -.925 - p.y; p.xz += vec2(cos(a), sin(a)) * d * 1.5; p.y = -.92 + d * .12 * H(k + 5.); s *= .9; }
      s *= smoothstep(1.62, 1.3, p.y);
    } else if (e > 3.5 && e < 5.) p.y += .012 * sin(uTime * 1.5 + p.x * 9. + p.z * 5.) + .008 * sin(uTime * 1.1 - p.z * 14.);
    else if (e > 9.) { float w = 1. - smoothstep(4., 14., abs(e - uNow)); col = mix(col * .62 + uBg * .38, vec3(1., .96, .72), w); s = .5 + w * .6; }
  }
  else if (id == 9) { // globe: extra 1 to 250 is a story pin, 255 the ring
    if (e < 254.) { float a = uTime * .16 + .6, ca = cos(a), sa = sin(a); p = vec3(p.x * ca + p.z * sa, p.y, p.z * ca - p.x * sa); }
    if (e > .5 && e < 254.) s = 1.15 + .4 * sin(uTime * 2.2 + e * 2.4);
    vec3 v = (M * vec4(p, 1.)).xyz; if (v.z < 0. && (e < .5 || dot(v.xy, v.xy) < .98)) s = 0.; else if (e < .5) col = mix(uBg, col, smoothstep(-.05, .5, v.z));
  }
  else if (id == 10) { // field: extra 1 robot, 2 its lift, 3 the claw on the lift
    if (e > .5) { if (e > 2.5) p.y += uBot.w * .40; else if (e > 1.5) p.y += uBot.w * .21; float ca = cos(uBot.z), sa = sin(uBot.z); p = vec3(uBot.x - (p.x * ca + p.z * sa), p.y, uBot.y + p.x * sa - p.z * ca); }
    p.y -= .12;
  }
  else if (id == 11) { if (e > .5) { // robot: extra is a ball in the air
    float f = fract(uTime * .34 + e / 7.), u = f * 1.36, a = H(e) - .5; p += vec3(a * .5 + a * u * .1, .18 + 3.1 * u - 2.75 * u * u, -.82 - u * .52); s = smoothstep(0., .05, f) * smoothstep(1., .94, f); } }
  else if (id == 12) { // the show: extra 1 the globe, 2 beams, 3 the person, 10 and up a phone light
    if (e > .5 && e < 1.5) { float a = uTime * .12, ca = cos(a), sa = sin(a); p = vec3(p.x * ca + p.z * sa, p.y, p.z * ca - p.x * sa); vec3 n = (M * vec4(p - vec3(0., -.5244, 0.), 0.)).xyz; if (n.z < -.06) s = 0.; col *= .62 + .55 * smoothstep(-.2, .5, n.y); s *= 1.06; }
    else if (e > 1.5 && e < 2.5) { float a = atan(p.z, p.x), w = .5 + .5 * sin(a * 3. - uTime * .9); col = mix(uBg, col, .45 + .75 * w); s = .8; }
    else if (e > 9.) { float w = fract(e * .137 + uTime * .11); s = 1.25 * (.35 + .65 * smoothstep(0., .12, w) * smoothstep(1., .8, w)); }
  }
  else if (id == 14) { if (e < 250.) { // the voices: extra is where in the clip the dot is. Not yet played is dim, the moment playing is bright
    float w = uCyc * 255. - e; if (w < 0.) { col = mix(uBg, col, .4); s = .8; } else { float f = exp(-w * .22); col = mix(col, vec3(1.), f * .75); s = 1. + f; } } }
  else if (id == 13) { if (e < 250.) { // the city: extra is when a floor went up (orange while it is new) or when a window was lit
    float w = uCyc * 255. - e; if (w < 0.) s = 0.; else if (col.r > .8) { float f = exp(-w * .3); col = mix(col, vec3(1.), f); s = 1.12 + f * .9; } else { float f = exp(-w * .16); col = mix(col, vec3(1., .52, .14), f); s = 1. + f * .35; } } }
  return p;
}
void main() {
  vec3 a, b; float sa, sb, k = float(gl_VertexID), t = 0.; vec4 F = uFA;
  vec3 va = (uMA * vec4(pose(uA, pA, cA, uMA, a, sa), 1.)).xyz, vb = va; b = a; sb = sa;
  if (uT > 0.) {
    vb = (uMB * vec4(pose(uB, pB, cB, uMB, b, sb), 1.)).xyz;
    float q = clamp(uT * 1.55 - .55 * (H(k) * .45 + .55 * clamp(pA.x / 40000. + .5, 0., 1.)), 0., 1.); t = q * q * (3. - 2. * q); F = mix(uFA, uFB, t);
  }
  vec3 v = mix(va, vb, t); float lift = sin(3.14159 * t);
  v += lift * vec3(.16 * sin(v.y * 5. + k * .0003), .20 * sin(v.x * 4. + 1.), .5 * (H(k + 11.) - .5)); v.z = 5. - v.z;
  vec4 P = vec4(v.xy * uProj * F.z + F.xy * v.z, v.z * 1.01005 - .20101, v.z);
  // dragged dots: uField holds how far each patch of the screen has been pulled, see app.js. Every dot follows it a little differently.
  vec2 g = P.xy / P.w; vec2 pull = textureLod(uField, g * .5 + .5, 0.).xy; float pl = length(pull);
  pull = pull * (.55 + .75 * H(k + 23.)) + vec2(H(k + 31.) - .5, H(k + 37.) - .5) * pl * .55; P.xy += pull * vec2(uProj.x / uProj.y, 1.) * P.w;
  gl_Position = P; vC = mix(mix(a, b, t), uBg, clamp((v.z - 4.1) / 2.6, 0., 1.) * .55); gl_PointSize = mix(sa, sb, t) * F.w * uDot * 5. / v.z;
  if (gl_PointSize < .35) gl_Position = vec4(9., 9., 9., 1.);
}`.replace('WIND', '-1.9');
export const FS = `#version 300 es
precision mediump float; in vec3 vC; out vec4 o; void main() { vec2 d = gl_PointCoord - .5; if (dot(d, d) > .25) discard; o = vec4(vC, 1.); }`;
