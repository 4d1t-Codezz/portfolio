"""Turns each project's own data into a cloud of N dots.
Dot = int16 x,y,z (divide by 16384) + uint8 r,g,b,extra. `extra` means something different per shape, see site/shaders.js.
python tools/bake.py <folder with the inputs: fnt/Archivo.ttf, cave.bin, car.json, car.bin, rocket.json, world.json, stories.json, goldfire.glb> [shape names]
Remake `name` last: it is built from the other shapes."""
import numpy as np, json, sys, io, gzip, colorsys
from PIL import Image, ImageDraw, ImageFont
T = sys.argv[1]; only = sys.argv[2:]; DEV = 'C:/Users/adity/Developer/'; OUT = 'site/data/'; N = 48000
rg = np.random.default_rng(7)
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
def rot(p, yaw, pitch):
    y, q = np.radians(yaw), np.radians(pitch); x = p[:, 0]*np.cos(y)+p[:, 2]*np.sin(y); z = -p[:, 0]*np.sin(y)+p[:, 2]*np.cos(y); return x, p[:, 1]*np.cos(q)-z*np.sin(q)
def save(name, p, c, e, yaw=0, pitch=0):
    n = len(p); i = rg.permutation(n)[:N] if n >= N else np.concatenate([np.arange(n), rg.integers(0, n, N-n)])
    p, c, e = p[i], c[i], np.asarray(e)[i]; x, y = rot(p, yaw, pitch)
    # sorted left to right as seen on screen, so neighbours stay neighbours when one shape turns into the next
    o = np.argsort(x + rg.normal(0, .05, N)); p, c, e = p[o], c[o], e[o]
    b = np.zeros(N, dtype=[('p', '<i2', 3), ('c', 'u1', 3), ('e', 'u1')])
    b['p'] = np.clip(p*16384, -32767, 32767); b['c'] = np.clip(c, 0, 255); b['e'] = np.clip(e, 0, 255); b.tofile(OUT+name+'.bin'); print(name, n, p.min(0).round(2), p.max(0).round(2))

def iris():
    n = 36000; a = rg.random(n)*2*np.pi; fib = np.round(a/(2*np.pi)*150)/150*2*np.pi; a = np.where(rg.random(n) < .75, fib+rg.normal(0, .008, n), a)
    r = .36+.64*rg.random(n)**.8; a = a+.05*np.sin(r*14+a*9); wav = .5+.5*np.sin(a*23)*np.sin(a*7+1); col = np.where(r < .56+.07*wav, 0, 1); R = .62
    g1, g2, g3 = hx('#F2B441'), hx('#8FB98B'), hx('#4E8F7A'); m = rg.random(n)
    c = np.where((col == 0)[:, None], g1*(.7+.5*m[:, None]), g2*(1-m[:, None])+g3*m[:, None]); c = np.where((r > .95)[:, None], hx('#CFE3C4'), c)
    z = .30*np.sqrt(np.clip(1.5-(r*R)**2*1.6, 0, 9)); p = np.stack([np.cos(a)*r*R, np.sin(a)*r*R, z+.03*np.sin(a*75)*(r < .9)], 1); e = r*200
    # lids: two curves meeting at the corners, with lashes of dots
    m2 = 12000; u = rg.uniform(-1, 1, m2); up = rg.random(m2) < .58; t = rg.exponential(.035, m2); lid = np.where(up, .78*(1-np.abs(u)**2.2), -.60*(1-np.abs(u)**2.0))
    q = np.stack([u*1.22, lid+np.where(up, t, -t), .30-.28*u*u], 1); cl = hx('#F3EFD9')*(1-np.clip(t*5, 0, .75))[:, None]+hx('#16382F')*np.clip(t*5, 0, .75)[:, None]
    save('iris', np.vstack([p, q]), np.vstack([c, cl]), np.concatenate([e, np.full(m2, 255)]))

def opto():
    P, C, E = [], [], []
    for r in range(3):
        for k in range(8):
            th = np.radians((k-3.5)*15.5); n = 1500; a = rg.random(n)*2*np.pi; face = rg.random(n) < .72; rad = np.where(face, np.sqrt(rg.random(n)), 1)*.098; dep = np.where(face, .04, rg.uniform(-.04, .04, n))
            lx, ly = np.cos(a)*rad, np.sin(a)*rad; R = 1+dep; x = np.sin(th)*R+np.cos(th)*lx; z = np.cos(th)*R-np.sin(th)*lx; y = (1-r)*.27+ly
            P.append(np.stack([x, y, z], 1)); ring = face & (rad > .078); C.append(np.where(ring[:, None], hx('#2A1208'), np.where(face[:, None], hx('#FFF3E6'), hx('#7A2A10')))); E.append(np.full(n, r*8+k+1))
    n = 12000; th = rg.uniform(-np.pi, np.pi, n); fr = np.abs(th) < 1.22; hh = np.where(fr, .43, .13+.30*np.clip(1-(np.abs(th)-1.22)/.35, 0, 1)); edge = rg.random(n) < .55; y = np.where(edge, np.sign(rg.random(n)-.5)*hh, rg.uniform(-1, 1, n)*hh)
    keep = ~(fr & ~edge); P.append(np.stack([np.sin(th)*.97, y+rg.normal(0, .006, n), np.where(np.cos(th) < 0, np.cos(th)*1.22, np.cos(th))*.97], 1)[keep]); C.append(np.tile(hx('#2A1208'), (keep.sum(), 1))); E.append(np.zeros(keep.sum()))
    save('opto', np.vstack(P)*1.0, np.vstack(C), np.concatenate(E), 25, 10)

def flood():
    H = DEV+'harvey-flood/public/data/'; nx = 1536 if 1179648 % 1536 == 0 else 1024; src = open(DEV+'harvey-flood/src/sim.js').read(); import re
    NX, NY = [int(re.search(k+r'\s*=\s*(\d+)', src)[1]) for k in ('NX', 'NY')]; z = np.fromfile(H+'sim_z.bin', '<u2').reshape(NY, NX)*.0005+4
    ix = json.load(open(H+'replay/index.json')); raw = open(H+'replay/frames.bin', 'rb').read(); n = NX*NY; wet = np.full(n, 255); nf = len(ix['offs'])-1; top = np.zeros(n)
    for i in range(nf):
        b = np.frombuffer(gzip.decompress(raw[ix['offs'][i]:ix['offs'][i+1]]), 'u1').astype(int); e = b[:n] | b[n:2*n] << 8; rr = e-1; dv = np.where(e == 0, 0, np.where(rr & 1, -(rr+1)//2, rr//2)); lvl = 800+np.cumsum(dv); d = np.where(e > 0, lvl*.02-z.ravel(), 0)
        wet = np.where((wet == 255) & (d > .25), int(i/(nf-1)*250), wet); top = np.maximum(top, np.where(d > .05, z.ravel()+d, 0))
    print('grid', NX, NY, 'frames', nf, 'ever wet', (wet < 255).mean().round(3), 'dry z', np.percentile(z, [1, 50, 99])); wet = wet.reshape(NY, NX)
    cov = np.fromfile(H+'sim_cover.bin', 'u1').reshape(NY, NX); x0, w = NX//2-NY//2-60, int(NY*1.25); x0 = max(0, min(NX-w, x0)); g = int((N*1.25)**.5); gx, gy = np.meshgrid(np.arange(g), np.arange(N//g)); k = gx.size
    X = (x0+(gx.ravel()+rg.uniform(.3, .7, k))*w/g).astype(int); Y = ((gy.ravel()+rg.uniform(.3, .7, k))*NY/(N//g)).astype(int); zz = z[Y, X]; lo, hi = np.percentile(zz, [1, 99]); h = np.clip((zz-lo)/(hi-lo), 0, 1.1); b = (cov[Y, X] > 128) & (rg.random(k) < .9)
    p = np.stack([(X-x0-w/2)/w*2.5, h*.26-.12+b*.028, (Y-NY/2)/w*2.5], 1); land = hx('#8A6F4E')*(1-h[:, None])+hx('#E9D9B0')*h[:, None]; c = np.where(b[:, None], hx('#FFF6E0'), land)
    save('flood', p, c, wet[Y, X], 0, 38)

def cave():
    a = np.fromfile(T+'/cave.bin', '<f4').reshape(-1, 5); p = a[:, [0, 2, 1]].astype(float); lo, hi = p.min(0), p.max(0); p = (p-(lo+hi)/2)/(hi-lo)[[0, 2]].max()*2.5
    D = np.array([hx(h) for h in ('#FF7A5C', '#FFC24D', '#7BE08F', '#5CC4FF', '#B79BFF', '#FF8FC7')]); c = D[a[:, 3].astype(int)]*(.65+.35*rg.random(len(a)))[:, None]
    save('cave', p, c, a[:, 4]/a[:, 4].max()*250, 20, 40)

def car():
    g = json.load(open(T+'/car.json')); B = open(T+'/car.bin', 'rb').read(); DT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; MX = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; dt = np.dtype(DT[a['componentType']]); nc = NC[a['type']]; st = v.get('byteStride') or dt.itemsize*nc; o = v['at']+a.get('byteOffset', 0)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(B, dt, offset=o), (a['count'], nc), (st, dt.itemsize)).astype(float); return np.maximum(r/MX[a['componentType']], -1) if a.get('normalized') else r
    tex = {}
    def img(i):
        if i not in tex:
            t = g['textures'][i]; s = t.get('extensions', {}).get('EXT_texture_webp', t).get('source'); v = g['bufferViews'][g['images'][s]['bufferView']]; tex[i] = np.array(Image.open(io.BytesIO(B[v['at']:v['at']+v['len']])).convert('RGB'), float)
        return tex[i]
    S = []
    for nd in g['nodes']:
        if 'mesh' not in nd: continue
        x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); M = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*np.array(nd.get('scale', [1, 1, 1]))
        for pr in g['meshes'][nd['mesh']]['primitives']:
            at = pr['attributes']; V = acc(at['POSITION'])@M.T+np.array(nd.get('translation', [0, 0, 0])); F = acc(pr['indices']).astype(int).reshape(-1, 3); m = g['materials'][pr['material']]; pb = m.get('pbrMetallicRoughness', {}); e1, e2 = V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]; nn = np.cross(e1, e2); A = np.linalg.norm(nn, axis=1)
            S.append((V, F, A, nn, acc(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None, pb, m))
    tot = sum(s[2].sum() for s in S); P, C = [], []
    for V, F, A, nn, uv, pb, m in S:
        k = int(700000*A.sum()/tot); 
        if not k: continue
        f = rg.choice(len(F), k, p=A/A.sum()); u, v = rg.random(k), rg.random(k); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; W = np.stack([1-u-v, u, v], 1); p = np.einsum('ij,ijk->ik', W, V[F[f]]); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])**(1/2.2)*255; c = np.tile(base, (k, 1)); bt = pb.get('baseColorTexture')
        if bt and uv is not None:
            t = bt.get('extensions', {}).get('KHR_texture_transform', {}); q = np.einsum('ij,ijk->ik', W, uv[F[f]])*np.array(t.get('scale', [1, 1]))+np.array(t.get('offset', [0, 0])); I = img(bt['index']); hh, ww = I.shape[:2]; c = I[(q[:, 1]%1*(hh-1)).astype(int), (q[:, 0]%1*(ww-1)).astype(int)]*base/255
        P.append(p); C.append(c*(.8+.2*np.abs(nn[f][:, 1]/np.maximum(A[f], 1e-9)))[:, None])
    p, c = np.vstack(P), np.vstack(C); lo, hi = p.min(0), p.max(0); print('car box', lo, hi); p = p-(lo+hi)/2; 
    if hi[2]-lo[2] > hi[0]-lo[0]: p = p[:, [2, 1, 0]]*[1, 1, -1]
    p = p/np.abs(p[:, 0]).max()*1.2
    # drop dots buried inside the car: keep what can be seen from at least one of 20 directions
    seen = np.zeros(len(p), bool)
    for yw in range(0, 360, 36):
        for pt in (8, 40):
            X, Y = rot(p, yw, pt); y_, q_ = np.radians(yw), np.radians(pt); Z = p[:, 1]*np.sin(q_)+(-p[:, 0]*np.sin(y_)+p[:, 2]*np.cos(y_))*np.cos(q_)
            key = ((X+1.5)/.009).astype(int)*1000+((Y+1.5)/.009).astype(int); front = np.full(key.max()+1, -9.); np.maximum.at(front, key, Z); seen |= Z > front[key]-.012
    print('car visible', seen.mean()); p, c = p[seen], c[seen]; L = c@[.3, .59, .11]/255; L = np.clip((L-.05)/.55, 0, 1)[:, None]; c = hx('#1C0408')*(1-L)+hx('#FFFFFF')*L
    i = rg.permutation(len(p))[:43000]; n = 5000; s = np.stack([rg.uniform(-1.6, 1.6, n), np.full(n, p[:, 1].min())+rg.normal(0, .004, n), np.sign(rg.random(n)-.5)*(rg.random(n)**.7*1.1+.0)], 1)
    save('car', np.vstack([p[i], s]), np.vstack([c[i], np.tile(hx('#FFB3A8'), (n, 1))]), np.concatenate([np.zeros(len(i)), np.full(n, 255)]), 35, 15)

def race():
    R = DEV+'race-replay-3d-web/public/data/'; d = json.load(open(R+'race.json')); w = json.load(open(R+'world.json')); t = d['track']; x, y = np.array(t['x']), np.array(t['y']); hw = np.array(t['halfWidth']); m = len(x)
    cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2; sc = 2.5/max(np.ptp(x), np.ptp(y)); tx = np.roll(x, -1)-np.roll(x, 1); ty = np.roll(y, -1)-np.roll(y, 1); l = np.hypot(tx, ty); nxx, nyy = -ty/l, tx/l
    turn = np.ptp(y) > np.ptp(x); W = lambda a, b, h: np.stack([(b-cy)*sc, h*sc, (a-cx)*sc], 1) if turn else np.stack([(a-cx)*sc, h*sc, -(b-cy)*sc], 1)
    n = 15000; i = rg.integers(0, m, n); edge = rg.random(n) < .5; off = np.where(edge, np.sign(rg.random(n)-.5), rg.uniform(-1, 1, n))*(hw[i]*1.3); P = [W(x[i]+nxx[i]*off, y[i]+nyy[i]*off, np.zeros(n))]; C = [np.where(edge[:, None], hx('#FFFFFF'), hx('#8E7CC9'))]; E = [np.zeros(n)]
    # buildings near the track, walls only, weighted by wall area
    seg = []
    for b in w['buildings']:
        q = np.array(b['p'], float).reshape(-1, 2); h = float(b.get('h', 8) or 8); r = np.roll(q, -1, 0)
        if abs(q[0, 0]-cx) < np.ptp(x)*.53 and abs(q[0, 1]-cy) < np.ptp(y)*.56: seg += [(*a, *c, h) for a, c in zip(q, r)]
    g = np.array(seg); ar = np.hypot(g[:, 2]-g[:, 0], g[:, 3]-g[:, 1])*(g[:, 4]+4); n = 22000; i = rg.choice(len(g), n, p=ar/ar.sum()); u = rg.random(n); hh = np.where(rg.random(n) < .4, 1, rg.random(n))*g[i, 4]; P.append(W(g[i, 0]+(g[i, 2]-g[i, 0])*u, g[i, 1]+(g[i, 3]-g[i, 1])*u, hh*1.6)); lit = rg.random(n) < .16; C.append(np.where(lit[:, None], hx('#FFD58A'), hx('#6A55AE'))); E.append(np.zeros(n))
    # 22 cars, each a small clump that the page moves along the real recorded positions
    for k, dr in enumerate(d['drivers']): v = rg.normal(size=(500, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; P.append(v*.021); C.append(np.tile(hx(dr['color'])*.8+51, (500, 1))); E.append(np.full(500, k+1))
    save('race', np.vstack(P), np.vstack(C), np.concatenate(E), 15, 45)
    raw = open(R+'race.bin', 'rb').read(); S = np.frombuffer(raw, '<i4', d['frames']*22, 0).reshape(22, -1)*.001; f0 = int(d['raceStart']/d['dt']) if d['raceStart'] < 5000 and d['raceStart']*4 < d['frames'] else d['raceStart']; fr = f0+np.arange(0, 270*4, 2)
    cum = np.concatenate([[0], np.cumsum(np.hypot(np.roll(x, -1)-x, np.roll(y, -1)-y))]); s = S[:, fr] % cum[-1]; px = np.interp(s, cum, np.append(x, x[0])); py = np.interp(s, cum, np.append(y, y[0])); q = np.stack([W(px[c], py[c], np.full(len(fr), 4.)) for c in range(22)], 1); (q*16384).astype('<i2').tofile(OUT+'cars.bin'); print('cars', q.shape, 'lap distance covered', (S[0, fr[-1]]-S[0, fr[0]])/cum[-1])

def kart():
    D = json.load(open('C:/Users/adity/Projects/full-send-karting/src/tracks.json')); print(len(D)); P, C, E = [], [], []; n = N//81+1
    for k, t in enumerate(D):
        o = np.array(t['o'], float).reshape(-1, 2); q = np.vstack([o, o[:1]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); u = rg.random(n); s = u*L[-1]; x, y = np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1]); lo, hi = o.min(0), o.max(0)
        if hi[1]-lo[1] > hi[0]-lo[0]: x, y = y, x; lo, hi = lo[::-1], hi[::-1]
        sc = min(.235/(hi[0]-lo[0]), .165/(hi[1]-lo[1])); x, y = (x-(lo[0]+hi[0])/2)*sc, (y-(lo[1]+hi[1])/2)*sc; j = rg.normal(0, .0016, (n, 2)); P.append(np.stack([(k%9-4)*.272+x+j[:, 0], -(k//9-4)*.2+y+j[:, 1], rg.normal(0, .001, n)], 1)); C.append(np.tile(hx('#16130A'), (n, 1))); E.append(u*255)
    save('kart', np.vstack(P), np.vstack(C), np.concatenate(E))

def tube(a, b, r, n):
    """n dots on a round bar from a to b"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); t, k = rg.random(n), rg.random(n)*2*np.pi; return a+np.outer(t, b-a)+r*(np.outer(np.cos(k), u)+np.outer(np.sin(k), w))
def box(lo, hi, n, edge=.35):
    """n dots on the faces of a box, some of them on its edges"""
    lo, hi = np.array(lo, float), np.array(hi, float); d = np.maximum(hi-lo, 1e-6); ar = np.array([d[1]*d[2], d[0]*d[2], d[0]*d[1]]); ax = rg.choice(3, n, p=ar/ar.sum()); u = rg.random((n, 3)); u[np.arange(n), ax] = rg.random(n) < .5
    e = rg.random(n) < edge; o = (ax+1+(rg.random(n) < .5)) % 3; u[e, o[e]] = rg.random(e.sum()) < .5; return lo+u*d

def rocket():
    """One Hoverslam landing. extra: 1 rocket, 2 flame, 3 ship, 4 sea, 10 to 250 a planned path (by when it was worked out)."""
    d = json.load(open(T+'/rocket.json')); R = np.array(d['rows']); sx, sz = d['ship']; K = 60.; t0, t1 = R[0, 0], R[-1, 0]; P, C, E = [], [], []; W = lambda q: (q-[sx, 62, sz])/K
    def add(p, c, e): P.append(p); C.append(np.broadcast_to(c, (len(p), 3)).copy()); E.append(np.full(len(p), e))
    n = 9000; a = rg.random(n)*2*np.pi; y = rg.uniform(-13.8, 26.8, n); L = 1-np.clip((6-y)/22, 0, 1)*.62; p = np.stack([np.cos(a)*1.9, y, np.sin(a)*1.9], 1); c = np.where((y > 22)[:, None], hx('#16262B'), hx('#FFFDF6')*L[:, None]*(.86+.14*np.cos(a-.8))[:, None]); P.append(p/K); C.append(c); E.append(np.full(n, 1))
    for i in range(4):
        q = i*np.pi/2; cs, sn = np.cos(q), np.sin(q); add(tube([cs*1.9, -12.6, sn*1.9], [cs*11, -16, sn*11], .42, 420)/K, hx('#16262B'), 1); add(tube([cs*1.9, -5, sn*1.9], [cs*10, -15.6, sn*10], .2, 200)/K, hx('#16262B'), 1)
        q += np.pi/4; cs, sn = np.cos(q), np.sin(q); m = 260; u, v = rg.uniform(2, 4.4, m), rg.uniform(-1.2, 1.2, m); k = rg.random(m) < .5; u[k] = 2+np.round((u[k]-2)/.4)*.4; v[~k] = np.round(v[~k]/.4)*.4; add(np.stack([cs*u-sn*v, 24+rg.uniform(-.3, .3, m), sn*u+cs*v], 1)/K, hx('#5B4B40'), 1)
    n = 5000; a, r, k = rg.random(n)*2*np.pi, np.sqrt(rg.random(n)), rg.random(n); p = np.stack([np.cos(a)*r*1.5, -14.5-k*26, np.sin(a)*r*1.5], 1); P.append(p/K); C.append(np.where((r < .45)[:, None], hx('#FFF6D8'), hx('#FFC247')*(1-k[:, None])+hx('#FF6A2B')*k[:, None])); E.append(np.full(n, 2))
    # the ship: deck with its landing rings, hull below
    n = 7500; x, z = rg.uniform(-40, 40, n), rg.uniform(-23, 23, n); r = np.hypot(x, z); ring = (np.abs(r-18) < .9) | (np.abs(r-9) < .7) | (r < 1.4); edge = (np.abs(np.abs(x)-38.4) < .7) | (np.abs(np.abs(z)-21.4) < .7); P.append(W(np.stack([x+sx, np.full(n, 6.), z+sz], 1))); C.append(np.where(ring[:, None], hx('#FFFDF6'), np.where(edge[:, None], hx('#FFC247'), hx('#20383D')))); E.append(np.full(n, 3))
    add(W(box([sx-39, 0, sz-22], [sx+39, 5.6, sz+22], 2200)), hx('#12262A'), 3)
    for i in (-1, 1):
        for j in (-1, 1): add(W(box([sx+i*35-3, 6, sz+j*19-2.5], [sx+i*35+3, 11, sz+j*19+2.5], 260)), hx('#E9EFEA'), 3)
    n = 9500; q = rg.random(n)**.6*1.5; a = rg.random(n)*2*np.pi; x, z = np.cos(a)*q, np.sin(a)*q*.8; k = ~((np.abs(x) < .67) & (np.abs(z) < .39)); h = rg.random(n); P.append(np.stack([x, np.full(n, -62/K+.02), z], 1)[k]); C.append((hx('#7FD0CB')*h[:, None]+hx('#0E6F76')*(1-h[:, None]))[k]); E.append(np.full(k.sum(), 4))
    for t, r in d['plans']:
        r = np.array(r).T; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]); u = rg.random(60)*L[-1]; q = W(np.stack([np.interp(u, L, r[:, i]) for i in range(3)], 1)); q = q[q[:, 1] < 1.45]; add(q, hx('#BFEDE4'), 10+np.clip((t-t0)/(t1-t0), 0, 1)*240)
    save('rocket', np.vstack(P), np.vstack(C), np.concatenate(E), 20, 8)
    f = np.zeros((len(R), 8), '<f4'); f[:, :3] = W(R[:, 1:4]); f[:, 3:6] = R[:, 4:7]; f[:, 6] = R[:, 7]; f.tofile(OUT+'flight.bin'); print('flight', len(R), 'steps', t1-t0, 's')

def globe():
    """Land from the map CitizenX uses (Natural Earth). extra: 1 to 250 a story pin, by its place in the list; 0 the rest."""
    w = json.load(open(T+'/world.json')); sc, tr = np.array(w['transform']['scale']), np.array(w['transform']['translate']); A = [np.cumsum(np.array(a), 0)*sc+tr for a in w['arcs']]; HH = 1536; im = Image.new('L', (HH*2, HH)); d = ImageDraw.Draw(im); B = []
    for g in w['objects']['countries']['geometries']:
        for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']] if g['type'] == 'Polygon' else []):
            for j, ring in enumerate(poly): r = np.vstack([A[i] if i >= 0 else A[~i][::-1] for i in ring]); d.polygon([((x+180)/360*HH*2, (90-y)/180*HH) for x, y in r], fill=0 if j else 255)
    m = np.array(im) > 0; S3 = lambda lo, la, r=1.: np.stack([np.cos(la)*np.sin(lo)*r, np.sin(la)*r, np.cos(la)*np.cos(lo)*r], 1)
    n = 100000; k = np.arange(n)+.5; la = np.arcsin(1-2*k/n); lo = (k*2.399963) % (2*np.pi)-np.pi; land = m[np.clip(((np.pi/2-la)/np.pi*HH).astype(int), 0, HH-1), np.clip(((lo+np.pi)/(2*np.pi)*HH*2).astype(int), 0, HH*2-1)]
    P, C, E = [S3(lo[land], la[land])], [hx('#F5F2EA')*(.72+.28*rg.random(land.sum()))[:, None]], [np.zeros(land.sum())]; q = ~land & (np.arange(n) % 10 == 0); P.append(S3(lo[q], la[q])); C.append(np.tile(hx('#3C5480'), (q.sum(), 1))); E.append(np.zeros(q.sum()))
    i = rg.permutation(len(P[0]))[:27500]; P[0], C[0], E[0] = P[0][i], C[0][i], E[0][i]; st = np.radians(np.array(json.load(open(T+'/stories.json')), float)); print('stories', len(st))
    for j, (x, y) in enumerate(st):
        n = 300; v = S3(np.array([x]), np.array([y]))[0]; h = np.where(rg.random(n) < .45, rg.random(n)*.16, .16); s = rg.normal(size=(n, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; P.append(v*(1+h)[:, None]+s*np.where(h > .159, .02, .003)[:, None]); C.append(np.tile(hx('#FFC44D'), (n, 1))); E.append(np.full(n, j+1))
    n = 2600; a = rg.random(n)*2*np.pi; P.append(np.stack([np.cos(a)*1.3, rg.normal(0, .003, n), np.sin(a)*1.3], 1)); C.append(np.tile(hx('#D1A03A'), (n, 1))); E.append(np.full(n, 255))
    save('globe', np.vstack(P), np.vstack(C), np.concatenate(E), 0, 15)

def ftc():
    """The 2024-25 field, in inches as in the team's code. extra: 1 robot, 2 its lift, 3 the lift's carriage; 0 the field."""
    K = 62.; P, C, E = [], [], []; F = lambda x, y, h: np.stack([-(np.asarray(x, float)-72)/K, np.asarray(h, float)/K, (np.asarray(y, float)-72)/K], 1)
    def add(p, c, e=0): P.append(p); C.append(np.broadcast_to(c, (len(p), 3)).copy()); E.append(np.full(len(p), e))
    ink, cream, yel, red, blu = [hx(h) for h in ('#2A1206', '#FFF4E4', '#FFE24A', '#A8071A', '#1A3FB8')]; fb = lambda lo, hi, n, e=.35: (lambda b: F(b[:, 0], b[:, 1], b[:, 2]))(box(lo, hi, n, e))
    n = 9000; s = rg.random(n) < .5; g = rg.integers(0, 7, n)*24.; u = rg.random(n)*144; j = rg.normal(0, .16, n); add(F(np.where(s, g+j, u), np.where(s, u, g+j), np.zeros(n)), ink); n = 5500; add(F(rg.random(n)*144, rg.random(n)*144, np.zeros(n)), hx('#C4530F'))
    for x0, y0, x1, y1 in ((0, 0, 144, 0), (0, 144, 144, 144), (0, 0, 0, 144), (144, 0, 144, 144)): n = 1000; u = rg.random(n); add(F(x0+(x1-x0)*u, y0+(y1-y0)*u, np.where(rg.random(n) < .75, 12, rg.random(n)*12)), cream)
    # the submersible in the middle, the two corner baskets, and the coloured samples
    for z in (1, 13, 20, 26):
        for a, b in (((58, 50), (58, 94)), ((86, 50), (86, 94)), ((58, 50), (86, 50)), ((58, 94), (86, 94))): q = tube([*a, z], [*b, z], .5, 240); add(F(q[:, 0], q[:, 1], q[:, 2]), ink if z in (1, 13) else red if a[0] > 72 else blu)
    for x in (58, 86):
        for y in (50, 94): q = tube([x, y, 0], [x, y, 26], .7, 200); add(F(q[:, 0], q[:, 1], q[:, 2]), ink)
    for cx, cy, sx, sy, c in ((3, 141, 1, -1, blu), (141, 3, -1, 1, red)):
        for h in (25.75, 43): add(fb([min(cx, cx+sx*12), min(cy, cy+sy*12), h-5], [max(cx, cx+sx*12), max(cy, cy+sy*12), h], 700, .7), c)
        q = tube([cx, cy, 0], [cx, cy, 43], .6, 260); add(F(q[:, 0], q[:, 1], q[:, 2]), ink); n = 420; u = rg.random(n)*30; add(F(cx+sx*u, cy+sy*(30-u), np.zeros(n)), c)
    for i in range(3):
        for x, y, c in ((48, 121+i*10, yel), (96, 23-i*10, yel), (48, 23-i*10, blu), (96, 121+i*10, red)): add(fb([x-1.75, y-.75, 0], [x+1.75, y+.75, 1.5], 160), c)
    for i in range(34): x, y = rg.uniform(62, 82), rg.uniform(54, 90); add(fb([x-1.75, y-.75, 1], [x+1.75, y+.75, 2.5], 60), [yel, red, blu][i % 3])
    # the route from the team's regional autonomous program
    path = np.array(PATH); 
    for a, b in zip(path[:-1], path[1:]): l = np.hypot(*(b[:2]-a[:2])); n = int(l*14)+20; u = rg.random(n); add(F(a[0]+(b[0]-a[0])*u+rg.normal(0, .25, n), a[1]+(b[1]-a[1])*u+rg.normal(0, .25, n), np.full(n, .6)), cream)
    # an 18 inch robot: four mecanum wheels, channel frame, a two-stage lift and a claw. x is forward.
    def bot(p, c, e=1): add(np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)/K, c, e)
    for x in (-6.2, 6.2):
        for y in (-7.6, 7.6):
            n = 620; a = rg.random(n)*2*np.pi; v = rg.uniform(-1.1, 1.1, n); rim = rg.random(n) < .75; r = np.where(rim, 2.05, np.sqrt(rg.random(n))*1.7); ro = np.sin(a*8+v*2.6*np.sign(x*y)) > 0; bot(np.stack([x+np.cos(a)*r, y+np.where(rim, v, np.sign(v)*1.1), 2.05+np.sin(a)*r], 1), np.where((rim & ro)[:, None], yel, ink))
    for y in (-5.6, 5.6): bot(box([-9, y-.9, 2], [9, y+.9, 4], 900), cream)
    for x in (-8, 0, 7.5): bot(box([x-.8, -5, 2.2], [x+.8, 5, 4], 420), cream)
    bot(box([-5.5, -3, 4], [.5, 3, 6.4], 520), hx('#3B3B44')); bot(box([2, -2.6, 4], [6, 2.6, 5.6], 260), hx('#1A3FB8'))
    for y in (-4, 4): bot(tube([-7.4, y, 4], [-7.4, y, 18], .55, 420), hx('#FFFFFF')); bot(tube([-7.4, y*.86, 4.5], [-7.4, y*.86, 18.5], .4, 380), ink, 2)
    bot(tube([-7.4, -4, 18], [-7.4, 4, 18], .5, 160), cream); bot(tube([-7.4, -3.5, 18.5], [-7.4, 3.5, 18.5], .45, 160), ink, 2); bot(box([-8.6, -2.4, 15], [-6.4, 2.4, 18], 420), red, 3)
    for y in (-1.5, 1.5): bot(tube([-8.5, y, 17], [-13.5, y*.7, 18.4], .35, 200), ink, 3)
    bot(box([-13.8, -1.75, 17.2], [-12.2, 1.75, 18.8], 220), yel, 3)
    save('ftc', np.vstack(P), np.vstack(C), np.concatenate(E), 20, 35)
PATH = [(9, 111, 0), (9, 130, -45), (9, 131, -35), (12, 135, -55), (14, 135, 0), (14, 135, -65), (16, 135, 50), (12, 135, -65), (50, 90, -90), (55, 80, 90)]

def gold():
    """Goldfire, AwtyBots' 2026 robot, from the team's CAD, with bumpers added. extra: 1 to 7 a ball in the air; 0 the rest."""
    b = open(T+'/goldfire.glb', 'rb').read(); n = int.from_bytes(b[12:16], 'little'); g = json.loads(b[20:20+n]); B = b[28+n:]; NC = {'SCALAR': 1, 'VEC3': 3}; DT = {5123: '<u2', 5125: '<u4', 5126: '<f4'}; S = []
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; dt = np.dtype(DT[a['componentType']]); nc = NC[a['type']]; st = v.get('byteStride') or dt.itemsize*nc; return np.lib.stride_tricks.as_strided(np.frombuffer(B, dt, offset=v.get('byteOffset', 0)+a.get('byteOffset', 0)), (a['count'], nc), (st, dt.itemsize))
    def walk(i, M):
        nd = g['nodes'][i]; x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); L = np.eye(4); L[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*np.array(nd.get('scale', [1, 1, 1])); L[:3, 3] = nd.get('translation', [0, 0, 0])
        if 'matrix' in nd: L = np.array(nd['matrix']).reshape(4, 4).T
        M = M@L
        if 'mesh' in nd:
            for pr in g['meshes'][nd['mesh']]['primitives']:
                V = acc(pr['attributes']['POSITION'])@M[:3, :3].T+M[:3, 3]; F = acc(pr['indices']).astype(int).reshape(-1, 3); A = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1); c = np.array(g['materials'][pr['material']]['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]) if 'material' in pr else [.6, .6, .6, 1]); S.append((V, F, A, c))
        for k in nd.get('children', []): walk(k, M)
    for r in g['scenes'][0]['nodes']: walk(r, np.eye(4))
    tot = sum(s[2].sum() for s in S); P, C = [], []
    for V, F, A, c in S:
        k = int(1500000*A.sum()/tot*(.10 if c[3] < .5 else 1))
        if not k: continue
        f = rg.choice(len(F), k, p=A/A.sum()); u, v = rg.random(k), rg.random(k); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; P.append(V[F[f, 0]]*(1-u-v)[:, None]+V[F[f, 1]]*u[:, None]+V[F[f, 2]]*v[:, None]); C.append(np.tile((c[:3]**(1/2.2)*255) if c[3] >= .5 else hx('#BFE3D2'), (k, 1)))
    p, c = np.vstack(P), np.vstack(C); K = .445; p = np.stack([p[:, 0], -p[:, 2]-.254, p[:, 1]], 1); red = (c[:, 0] > 150) & (c[:, 1] < 60); red &= p[:, 1] < .16; c[red] = hx('#2347D6'); dark = c.max(1) < 70; c[dark] = hx('#10201A')+c[dark]*.35
    # keep what can be seen from outside, then add the team number, and balls in the hopper, on the floor and in the air
    seen = np.zeros(len(p), bool)
    for yw in range(0, 360, 30):
        for pt in (6, 30, 60): X, Y = rot(p, yw, pt); y_, q_ = np.radians(yw), np.radians(pt); Z = p[:, 1]*np.sin(q_)+(-p[:, 0]*np.sin(y_)+p[:, 2]*np.cos(y_))*np.cos(q_); key = ((X+1)/.008).astype(int)*1000+((Y+1)/.008).astype(int); fr = np.full(key.max()+1, -9.); np.maximum.at(fr, key, Z); seen |= Z > fr[key]-.006
    print('gold visible', seen.mean(), len(p)); i = rg.permutation(np.nonzero(seen)[0])[:37500]; P, C, E = [p[i]], [c[i]], [np.zeros(len(i))]
    f = ImageFont.truetype(T+'/fnt/Archivo.ttf', 200); f.set_variation_by_axes([850 if 'eight' in str(a['name']) else 112 for a in f.get_variation_axes()]); im = Image.new('L', (800, 260)); ImageDraw.Draw(im).text((20, 10), '5829', 255, f); ys, xs = np.nonzero(np.array(im) > 128); sc = .078/np.ptp(ys); up = np.array([0, 1., 0])
    for nn, off in (((0, 0, -1), 0), ((1, 0, 0), .12), ((-1, 0, 0), -.12), ((0, 0, 1), 0)):
        nn = np.array(nn, float); r = np.cross(up, nn); k = rg.integers(0, len(xs), 1100); P.append(nn*.447+r*((xs[k]-xs.mean())*sc+off)[:, None]+up*(.084-(ys[k]-(ys.min()+ys.max())/2)*sc)[:, None]); C.append(np.tile(hx('#FFFFFF'), (1100, 1))); E.append(np.zeros(1100))
    def ball(at, n, e): v = rg.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; P.append(np.array(at)+v*.075); C.append(hx('#FFDE21')*(.72+.28*np.clip(v@[.3, .8, .5], 0, 1))[:, None]); E.append(np.full(n, e))
    for k in range(14): ball([(k % 4-1.5)*.16+rg.uniform(-.02, .02), .27+.12*(k//8)+rg.uniform(-.01, .02), .07+.15*(k % 8//4)+rg.uniform(-.02, .02)], 260, 0)
    for at in ([.6, .075, -.5], [.12, .075, -.7], [-.66, .075, .2]): ball(at, 400, 0)
    for k in range(7): ball([0, 0, 0], 420, k+1)
    p = np.vstack(P)/K; e = np.concatenate(E); p[e == 0, 1] -= .62; save('gold', p, np.vstack(C), e, -130, 14)

ITEMS = ['iris', 'opto', 'rocket', 'flood', 'cave', 'car', 'race', 'kart', 'globe', 'ftc', 'gold']   # same order as site/projects.js
ACC = ['#7FD6B4', '#FF7A45', '#5FD3DC', '#4FA3FF', '#B79BFF', '#FF4A62', '#A48BFF', '#FFD034', '#F5C35A', '#FF9142', '#4FD08A']
def name():
    """The opening: the name, plus a small copy of every project. extra: 0 the name, 1 to 11 the project."""
    tilt = dict(opto=(0, 12), rocket=(10, 4), flood=(-14, 42), cave=(20, 38), car=(0, 14), race=(12, 46), globe=(0, 15), ftc=(0, 10), gold=(-150, 14))
    P, C, E = [], [], []; per = 2500
    for k, n in enumerate(ITEMS):
        b = np.fromfile(OUT+n+'.bin', dtype=[('p', '<i2', 3), ('c', 'u1', 3), ('e', 'u1')]); e = b['e']; q = dict(iris=e >= 0, rocket=e == 1, globe=e != 255, ftc=(e > 0) & (e < 4), race=(e == 0) & (b['p'][:, 1] < 80), car=e < 250, gold=e == 0).get(n, e >= 0); p, c = b['p'][q]/16384., b['c'][q].astype(float)
        if n == 'kart': q = (np.abs(p[:, 0]+.272*1) < .13) & (np.abs(p[:, 1]-0) < .095); p, c = p[q], c[q]
        if n == 'gold': q = (np.abs(p[:, 0]) < 1.01) & (np.abs(p[:, 2]) < 1.01); p, c = p[q], c[q]
        if n == 'race': q = c.sum(1) > 420; p, c = p[q], c[q]
        if n == 'iris': q = (np.abs(p[:, 1]) < .78*(1-np.minimum(np.abs(p[:, 0])/1.22, 1)**2.2)+.12); p, c = p[q], c[q]
        yw, pt = tilt.get(n, (0, 0)); y, r = np.radians(yw), np.radians(pt); x, v = rot(p, yw, pt); z = p[:, 1]*np.sin(r)+(-p[:, 0]*np.sin(y)+p[:, 2]*np.cos(y))*np.cos(r); p = np.stack([x, v, z], 1); lo, hi = np.percentile(p, .3, 0), np.percentile(p, 99.7, 0); p = (p-(lo+hi)/2)/max((hi-lo)[0]/2, (hi-lo)[1]/1.5)
        # dark dots would vanish on the dark page, so they take the project's own colour
        l = (c@[.3, .59, .11]/255)[:, None]; w = np.clip((l-.12)/.3, 0, 1); c = c*w+hx(ACC[k])*(.55+.45*rg.random((len(c), 1)))*(1-w)
        m = 700 if n == 'kart' else per; i = rg.integers(0, len(p), per) if len(p) < per else rg.permutation(len(p))[:per]; P.append(np.clip(p[i], -1.6, 1.6)); C.append(c[i]); E.append(np.full(per, k+1))
    f = ImageFont.truetype(T+'/fnt/Archivo.ttf', 400); f.set_variation_by_axes([850 if 'eight' in str(a['name']) else 112 for a in f.get_variation_axes()])
    for out, lines in (('name', [('Aditya Tandon', 20)]), ('name2', [('Aditya', 20), ('Tandon', 390)])):
        im = Image.new('L', (3600, 900)); d = ImageDraw.Draw(im); [d.text((40, y), t, 255, f) for t, y in lines]; ys, xs = np.nonzero(np.array(im) > 128); n = N-per*len(ITEMS); k = rg.integers(0, len(xs), n); w = np.ptp(xs); p = np.stack([(xs[k]+rg.random(n)-xs.min()-w/2)/w*2, -(ys[k]+rg.random(n)-(ys.min()+ys.max())/2)/w*2, rg.uniform(-.03, .03, n)], 1); print(out, 'half height', np.ptp(p[:, 1])/2)
        v = np.sin(p[:, 0]*3.1+p[:, 1]*4)+np.sin(p[:, 0]*5.3-p[:, 1]*3+2)+rg.normal(0, .22, n); q = np.clip(((v+2.2)/4.4*7).astype(int), 0, 6); c = np.array([hx(h) for h in ('#FF7A45', '#FFD034', '#F3EFE6', '#4FA3FF', '#FF4A62', '#7FD6B4', '#A48BFF')])[q]
        pp, cc, ee = np.vstack([p]+P), np.vstack([c]+C), np.concatenate([np.zeros(n)]+E)
        # sorted by where each dot ends up on the page: the small copies stand in two rows under the name
        x = pp[:, 0].copy(); k = ee.astype(int); m = k > 0; x[m] = ((k[m]-1) % 6-2.5)/2.5*.85+pp[m, 0]*.15; o = np.argsort(x+rg.normal(0, .05, N)); b = np.zeros(N, dtype=[('p', '<i2', 3), ('c', 'u1', 3), ('e', 'u1')]); b['p'] = np.clip(pp[o]*16384, -32767, 32767); b['c'] = np.clip(cc[o], 0, 255); b['e'] = ee[o]; b.tofile(OUT+out+'.bin')

for f in (iris, opto, flood, cave, car, race, kart, rocket, globe, ftc, gold, name):
    if not only or f.__name__ in only: f()
