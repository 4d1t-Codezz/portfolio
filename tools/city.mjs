// The finished city of Night Shift's public Hoverslam replay: every building, and when each of its floors went up. node tools/city.mjs <folder> writes city.json there for tools/bake.py
import fs from 'node:fs'; import { pathToFileURL, fileURLToPath } from 'node:url';
const D = fileURLToPath(new URL('../../night-shift', import.meta.url)), at = f => import(pathToFileURL(`${D}/${f}`));
const { District } = await at('src/layout.js'), { compile, stateAt } = await at('src/timeline.js'), story = JSON.parse(fs.readFileSync(D + '/public/replays/hoverslam.json', 'utf8'));
const tl = compile(story), town = new District(), STEPS = 240, out = [];
for (const f of [...tl.files].filter(f => f.born < Infinity).sort((a, b) => a.born - b.born)) {
  const l = town.add(f.i, f.name, f.kind); if (!l || f.gone < Infinity) continue;
  out.push({ x: l.x, z: l.z, w: l.w, d: l.d, style: l.style, seed: l.seed, tiers: l.tiers, lit: Math.min(STEPS, Math.ceil((f.first + .6) / tl.T * STEPS)), h: Array.from({ length: STEPS + 1 }, (_, k) => +stateAt(f, k / STEPS * tl.T).h.toFixed(2)) });
}
fs.writeFileSync(process.argv[2] + '/city.json', JSON.stringify({ cells: [...town.cells.values()].map(c => ({ i: c.i, j: c.j, yard: !!c.yard })), buildings: out, commits: tl.commits.map(m => m / tl.T) }));
const hs = out.map(b => b.h.at(-1)); console.log(out.length, 'buildings', tl.T.toFixed(0), 's, commits', tl.commits.map(m => (m / tl.T).toFixed(2)), 'tallest', Math.max(...hs), 'cells', town.cells.size, [...town.cells.keys()].join(' '), 'first lit', out.filter(b => b.lit <= STEPS).length);
