// Undoes the meshopt compression of a .glb so Python can read it.
import { MeshoptDecoder as M } from '../../lights-out/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js'; import fs from 'node:fs';
await M.ready; const [,, src, out] = process.argv, b = fs.readFileSync(src), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20+n)), bin = b.subarray(28+n);
let off = 0; const parts = [];
for (const v of g.bufferViews) { const e = v.extensions?.EXT_meshopt_compression; let d;
  if (e) { d = new Uint8Array(e.count*e.byteStride); M.decodeGltfBuffer(d, e.count, e.byteStride, bin.subarray(e.byteOffset||0, (e.byteOffset||0)+e.byteLength), e.mode, e.filter); v.byteStride = e.byteStride; }
  else d = bin.subarray(v.byteOffset||0, (v.byteOffset||0)+v.byteLength);
  v.at = off; v.len = d.length; off += d.length; parts.push(Buffer.from(d)); }
fs.writeFileSync(out+'.json', JSON.stringify(g)); fs.writeFileSync(out+'.bin', Buffer.concat(parts)); console.log(g.accessors.length, off);
