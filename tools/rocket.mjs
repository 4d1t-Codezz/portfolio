// Flies one real Hoverslam landing on a moving ship and keeps the last stretch: where the rocket was, and every path the planner drew.
// node tools/rocket.mjs <out.json>
import { Flight } from '../../hoverslam/src/flight.js'; import { R } from '../../hoverslam/src/physics.js'; import fs from 'node:fs';
const F = new Flight({ wind: 8, seed: 20007 }), rows = [], plans = []; let sent = false, last = null;
F.run(f => { const b = f.b; if (!sent && b.p[1] < 1500) { f.ship.want = [f.ship.p[0] + 100, f.ship.p[1]]; sent = true; }
  if (f.n % 8 === 0 && b.p[1] < 150) { const d = f.ship.pose(b.t); rows.push([b.t, ...b.p, ...b.up, b.thr, f.ship.p[0], d.y, f.ship.p[1]]); }
  if (f.pilot.fan && f.pilot.fan !== last && b.p[1] < 420) { last = f.pilot.fan; for (const P of last) plans.push([b.t, [0, 1, 2].map(i => Array.from(P.r[i]))]); } });
console.log(F.b.state, F.b.hit, 'rows', rows.length, 'plans', plans.length, 'ship', F.ship.p, R.feet); fs.writeFileSync(process.argv[2], JSON.stringify({ rows, plans, ship: F.ship.p, state: F.b.state }));
