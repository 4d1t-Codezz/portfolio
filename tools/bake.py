"""Turns each project's own data into a cloud of N dots.
Dot = int16 x,y,z (divide by 16384) + uint8 r,g,b,extra. `extra` means something different per shape, see site/app.js."""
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
COL = [hx(h) for h in ('#16382F', '#E2592B', '#1667A8', '#7A4FC0', '#C4122B', '#2B1C55', '#12161A')]

def name():
    f = ImageFont.truetype(T+'/fnt/Archivo.ttf', 400); ax = f.get_variation_axes(); f.set_variation_by_axes([850 if 'eight' in str(a['name']) else 112 for a in ax])
    im = Image.new('L', (2400, 900)); d = ImageDraw.Draw(im); d.text((40, 20), 'Aditya', 255, f); d.text((40, 390), 'Tandon', 255, f); a = np.array(im) > 128
    ys, xs = np.nonzero(a); k = rg.integers(0, len(xs), N); x = xs[k]+rg.random(N); y = ys[k]+rg.random(N); w = xs.max()-xs.min()
    p = np.stack([(x-xs.min()-w/2)/w*2, -(y-(ys.min()+ys.max())/2)/w*2, rg.uniform(-.06, .06, N)], 1)
    # colour drifts across the name in soft patches, one colour per project
    v = np.sin(p[:, 0]*3.1+p[:, 1]*4)+np.sin(p[:, 0]*5.3-p[:, 1]*3+2)+rg.normal(0, .22, N); q = np.clip(((v+2.2)/4.4*7).astype(int), 0, 6)
    save('name', p, np.array(COL)[q], rg.integers(0, 255, N))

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

for f in (name, iris, opto, flood, cave, car, race, kart):
    if not only or f.__name__ in only: f()
