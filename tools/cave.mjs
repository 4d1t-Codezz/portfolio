// Runs Cave Swarm's own simulation and keeps the laser hits: x, y, z, drone, time first seen.
import { Sim } from '../../cave-swarm/src/sim/sim.js'; import fs from 'node:fs';
const s = new Sim({ seed: 44 }), seen = new Map(), V = 0.55;
s.onScan = (d, t) => { const S = d.scan; for (let i = 0; i < S.n; i += 3) { const r = S.range[i]; if (!(r > 0) || r > 39) continue;
  const x = d.pos[0] + S.dir[i*3]*r, y = d.pos[1] + S.dir[i*3+1]*r, z = d.pos[2] + S.dir[i*3+2]*r, k = (x/V|0)*4e6 + (y/V|0)*2000 + (z/V|0);
  if (!seen.has(k)) seen.set(k, [x, y, z, d.id, t]); } };
while (s.t < 200 && !s.done()) s.step();
console.log('t', s.t, 'hits', seen.size, 'coverage', s.coverage());
fs.writeFileSync(process.argv[2], Buffer.from(Float32Array.from([...seen.values()].flat()).buffer));
