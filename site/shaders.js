// Each dot belongs to two shapes at once, A and B. uT slides it from one to the other.
// pose() brings a shape to life: cA.a / cB.a is the `extra` byte written by tools/bake.py.
export const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec3 pA; layout(location=1) in vec4 cA; layout(location=2) in vec3 pB; layout(location=3) in vec4 cB;
uniform int uA, uB; uniform mat4 uMA, uMB; uniform vec4 uFA, uFB; uniform vec2 uProj, uGaze, uPtr; uniform float uT, uTime, uDot, uBlink, uCyc; uniform vec4 uAux[24]; uniform vec3 uBg;
out vec3 vC;
float H(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
vec3 pose(int id, vec3 q, vec4 c, out vec3 col, out float s) {
  vec3 p = q / 16384.; col = c.rgb; s = 1.; float e = c.a * 255., k = float(gl_VertexID);
  if (id == 0) p.z += .02 * sin(uTime * 1.3 + p.x * 5. + p.y * 3.);
  else if (id == 1) { // eye: extra < 250 is the iris, the rest are the lids
    float open = 1. - uBlink, u = min(abs(p.x) / 1.22, 1.);
    if (e < 250.) {
      float n = clamp((length(p.xy) / .62 - .36) / .64, 0., 1.); p.xy *= 1. + .16 * sin(uTime * .7) * (1. - n); p.xy += uGaze * vec2(.30, .17); p.z -= dot(uGaze, uGaze) * .06; u = min(abs(p.x) / 1.22, 1.);
      float top = mix(.78 * (1. - pow(u, 2.2)), -.42 * (1. - u * u), uBlink); if (p.y > top - .02 || p.y < -.60 * (1. - u * u) + .02) s = 0.;
    } else if (p.y > -.1 * (1. - u)) { float lid = .78 * (1. - pow(u, 2.2)); p.y = mix(p.y, -.42 * (1. - u * u) + (p.y - lid), uBlink); }
  }
  else if (id == 2) { if (e > .5) { // headset: extra is the motor number
    float a = uAux[int(e + .5) - 1].x; vec3 n = normalize(vec3(p.x, 0., p.z)); p += n * (.05 * a + .022 * a * sin(uTime * 70. + e)) + (vec3(H(k), H(k + 7.), H(k + 3.)) - .5) * .02 * a; col = mix(col, vec3(1., .93, .42), a * .9); s = 1. + a * .35; } }
  else if (id == 3) { float w = (uCyc * 255. - e) / 6.; if (e < 252. && w > 0.) { // flood: extra is when this spot first went under
    p.y += .012 + .006 * sin(uTime * 2. + p.x * 22. + p.z * 17.); col = mix(col, mix(vec3(.75, .95, 1.), vec3(.13, .56, .93), clamp(w * .3, 0., 1.)), clamp(w, 0., 1.)); s = 1.22; } }
  else if (id == 4) { float w = uCyc * 255. - e; if (w < 0.) s = 0.; else { float f = exp(-w * .35); col = mix(col, vec3(1.), f * .8); s = 1. + f * 1.1; } } // cave: when the laser hit it
  else if (id == 5) { if (e > 250.) { p.x = mod(p.x + uTime * WIND + 1.6, 3.2) - 1.6; s = .9 * smoothstep(1.6, 1.1, abs(p.x)); } } // car: road streaks
  else if (id == 6) { if (e > .5) { p += uAux[int(e + .5) - 1].xyz; s = 1.1; } } // race: extra is the car number
  else if (id == 7) { // karts: extra is how far round the lap
    float lane = floor((p.x + 1.224) / .272) + 9. * floor((p.y + .9) / .2), d = fract(uTime * (.07 + .03 * H(lane)) + H(lane + 3.) - c.a);
    if (d < .05) { float f = 1. - d / .05; col = mix(col, vec3(.80, .05, .10), smoothstep(0., .3, f)); s = 1. + 1.7 * f; p.z += .01 * f; } }
  return p;
}
void main() {
  vec3 a, b; float sa, sb, k = float(gl_VertexID), t = 0.; vec4 F = uFA;
  vec3 va = (uMA * vec4(pose(uA, pA, cA, a, sa), 1.)).xyz, vb = va; b = a; sb = sa;
  if (uT > 0.) {
    vb = (uMB * vec4(pose(uB, pB, cB, b, sb), 1.)).xyz;
    float q = clamp(uT * 1.55 - .55 * (H(k) * .45 + .55 * clamp(pA.x / 40000. + .5, 0., 1.)), 0., 1.); t = q * q * (3. - 2. * q); F = mix(uFA, uFB, t);
  }
  vec3 v = mix(va, vb, t); float lift = sin(3.14159 * t);
  v += lift * vec3(.16 * sin(v.y * 5. + k * .0003), .20 * sin(v.x * 4. + 1.), .5 * (H(k + 11.) - .5)); v.z = 5. - v.z;
  vec4 P = vec4(v.xy * uProj * F.z + F.xy * v.z, v.z * 1.01005 - .20101, v.z);
  // the name opens up around the cursor
  float nm = uA == 0 && uB == 0 ? 1. : uA == 0 ? 1. - t : uB == 0 ? t : 0.;
  if (nm > 0.) { vec2 d = P.xy / P.w - uPtr; d.x *= uProj.y / uProj.x; float l = length(d); P.xy += d / (l + 1e-4) * vec2(uProj.x / uProj.y, 1.) * exp(-l * l * 60.) * .09 * nm * P.w; }
  gl_Position = P; vC = mix(mix(a, b, t), uBg, clamp((v.z - 4.1) / 2.6, 0., 1.) * .55); gl_PointSize = mix(sa, sb, t) * F.w * uDot * 5. / v.z;
  if (gl_PointSize < .35) gl_Position = vec4(9., 9., 9., 1.);
}`.replace('WIND', '-1.9');
export const FS = `#version 300 es
precision mediump float; in vec3 vC; out vec4 o; void main() { vec2 d = gl_PointCoord - .5; if (dot(d, d) > .25) discard; o = vec4(vC, 1.); }`;
