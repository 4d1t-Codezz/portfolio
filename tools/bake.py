"""Turns each project's own data into a cloud of dots, for the page's dark background.
Dot = int16 x,y,z (divide by 16384) + uint8 r,g,b,extra. `extra` means something different per shape, see site/shaders.js.
Files are gzipped, one column after another (x low bytes, x high bytes, y low ... r, g, b, extra), because that packs twice as small.
python tools/bake.py <folder with the inputs: fnt/Archivo.ttf, cave.bin, car.json, car.bin, rocket.json, world.json, stories.json, goldfire.glb, city.json> [shape names]
Remake `name` last: it is built from the other shapes."""
import numpy as np, json, sys, io, gzip, colorsys
from PIL import Image, ImageDraw, ImageFont
T = sys.argv[1]; only = sys.argv[2:]; DEV = 'C:/Users/adity/Developer/'; OUT = 'site/data/'; N = 120000; Q = 2.5; BG = '#141A2B'   # N: dots per shape unless save() is told otherwise (240,000 at most). BG: the page colour
rg = np.random.default_rng(7)
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
def rot(p, yaw, pitch):
    y, q = np.radians(yaw), np.radians(pitch); x = p[:, 0]*np.cos(y)+p[:, 2]*np.sin(y); z = -p[:, 0]*np.sin(y)+p[:, 2]*np.cos(y); return x, p[:, 1]*np.cos(q)-z*np.sin(q)
DOT = [('p', '<i2', 3), ('c', 'u1', 3), ('e', 'u1')]
def write(name, b):
    v = b['p'].astype('<i2') >> 3 << 3; c = b['c'] >> 2 << 2; cols = [x for k in range(3) for x in ((v[:, k] & 255).astype('u1'), (v[:, k] >> 8).astype('i1'))]+[c[:, k] for k in range(3)]+[b['e']]
    raw = b''.join(np.ascontiguousarray(x).tobytes() for x in cols); z = gzip.compress(raw, 9, mtime=0); open(OUT+name+'.bin', 'wb').write(z); print(name, len(b), 'dots', len(z)//1024, 'KB')
def read(name):
    a = np.frombuffer(gzip.decompress(open(OUT+name+'.bin', 'rb').read()), 'u1').reshape(10, -1); b = np.zeros(a.shape[1], DOT)
    for k in range(3): b['p'][:, k] = a[2*k].astype('i2') | (a[2*k+1].astype('i1').astype('i2') << 8); b['c'][:, k] = a[6+k]
    b['e'] = a[9]; return b
def save(name, p, c, e, yaw=0, pitch=0, N=N):
    n = len(p); i = rg.permutation(n)[:N] if n >= N else np.concatenate([np.arange(n), rg.integers(0, n, N-n)])
    p, c, e = p[i], c[i], np.asarray(e)[i]; x, y = rot(p, yaw, pitch)
    # sorted left to right as seen on screen, so neighbours stay neighbours when one shape turns into the next
    o = np.argsort(x + rg.normal(0, .05, N)); p, c, e = p[o], c[o], e[o]
    b = np.zeros(N, DOT); b['p'] = np.clip(p*16384, -32767, 32767); b['c'] = np.clip(c, 0, 255); b['e'] = np.clip(e, 0, 255); write(name, b); print('  from', n, p.min(0).round(2), p.max(0).round(2))

def iris():
    n = 90000; a = rg.random(n)*2*np.pi; fib = np.round(a/(2*np.pi)*150)/150*2*np.pi; a = np.where(rg.random(n) < .75, fib+rg.normal(0, .008, n), a)
    r = .36+.64*rg.random(n)**.8; a = a+.05*np.sin(r*14+a*9); wav = .5+.5*np.sin(a*23)*np.sin(a*7+1); col = np.where(r < .56+.07*wav, 0, 1); R = .62
    g1, g2, g3 = hx('#F2B441'), hx('#8FB98B'), hx('#4E8F7A'); m = rg.random(n)
    c = np.where((col == 0)[:, None], g1*(.7+.5*m[:, None]), g2*(1-m[:, None])+g3*m[:, None]); c = np.where((r > .95)[:, None], hx('#CFE3C4'), c)
    z = .30*np.sqrt(np.clip(1.5-(r*R)**2*1.6, 0, 9)); p = np.stack([np.cos(a)*r*R, np.sin(a)*r*R, z+.03*np.sin(a*75)*(r < .9)], 1); e = r*200
    # lids: two curves meeting at the corners, with lashes of dots
    m2 = 30000; u = rg.uniform(-1, 1, m2); up = rg.random(m2) < .58; t = rg.exponential(.035, m2); lid = np.where(up, .78*(1-np.abs(u)**2.2), -.60*(1-np.abs(u)**2.0))
    q = np.stack([u*1.22, lid+np.where(up, t, -t), .30-.28*u*u], 1); cl = hx('#F3EFD9')*(1-np.clip(t*5, 0, .75))[:, None]+hx(BG)*np.clip(t*5, 0, .75)[:, None]
    save('iris', np.vstack([p, q]), np.vstack([c, cl]), np.concatenate([e, np.full(m2, 255)]))

def opto():
    P, C, E = [], [], []
    for r in range(3):
        for k in range(8):
            th = np.radians((k-3.5)*15.5); n = 3750; a = rg.random(n)*2*np.pi; face = rg.random(n) < .72; rad = np.where(face, np.sqrt(rg.random(n)), 1)*.098; dep = np.where(face, .04, rg.uniform(-.04, .04, n))
            lx, ly = np.cos(a)*rad, np.sin(a)*rad; R = 1+dep; x = np.sin(th)*R+np.cos(th)*lx; z = np.cos(th)*R-np.sin(th)*lx; y = (1-r)*.27+ly
            P.append(np.stack([x, y, z], 1)); ring = face & (rad > .078); C.append(np.where(ring[:, None], hx('#FF7A45'), np.where(face[:, None], hx('#FFF3E6'), hx('#8E3A1C')))); E.append(np.full(n, r*8+k+1))
    n = 30000; th = rg.uniform(-np.pi, np.pi, n); fr = np.abs(th) < 1.22; hh = np.where(fr, .43, .13+.30*np.clip(1-(np.abs(th)-1.22)/.35, 0, 1)); edge = rg.random(n) < .55; y = np.where(edge, np.sign(rg.random(n)-.5)*hh, rg.uniform(-1, 1, n)*hh)
    keep = ~(fr & ~edge); P.append(np.stack([np.sin(th)*.97, y+rg.normal(0, .006, n), np.where(np.cos(th) < 0, np.cos(th)*1.22, np.cos(th))*.97], 1)[keep]); C.append(np.tile(hx('#E2592B'), (keep.sum(), 1))); E.append(np.zeros(keep.sum()))
    save('opto', np.vstack(P)*1.0, np.vstack(C), np.concatenate(E), 25, 10)

def inside(px, py, poly):
    """which points lie inside a polygon"""
    x, y = poly[:, 0], poly[:, 1]; X, Y = np.roll(x, -1), np.roll(y, -1); px, py = px[:, None], py[:, None]; return (((y > py) != (Y > py)) & (px < (X-x)*(py-y)/np.where(Y == y, 1e-9, Y-y)+x)).sum(1) % 2 == 1

def flood(X0=None, Y0=None, WW=480, HH=360):
    """A block of Meyerland in metres: real ground, houses with their roofs, trees, and the water at its highest. extra: 255 stays put, below 252 water, by when it got there."""
    import struct, re, cv2; from scipy.ndimage import gaussian_filter, map_coordinates
    H = DEV+'harvey-flood/public/data/'; src = open(DEV+'harvey-flood/src/sim.js').read(); NX, NY = [int(re.search(k+r'\s*=\s*(\d+)', src)[1]) for k in ('NX', 'NY')]; z = np.fromfile(H+'sim_z.bin', '<u2').reshape(NY, NX)*.0005+4
    ix = json.load(open(H+'replay/index.json')); raw = open(H+'replay/frames.bin', 'rb').read(); n = NX*NY; wet = np.full(n, 255); nf = len(ix['offs'])-1; top = np.zeros(n)
    for i in range(nf):
        b = np.frombuffer(gzip.decompress(raw[ix['offs'][i]:ix['offs'][i+1]]), 'u1').astype(int); e = b[:n] | b[n:2*n] << 8; rr = e-1; dv = np.where(e == 0, 0, np.where(rr & 1, -(rr+1)//2, rr//2)); lvl = 800+np.cumsum(dv); d = np.where(e > 0, lvl*.02-z.ravel(), 0)
        wet = np.where((wet == 255) & (d > .1), int(i/(nf-1)*250), wet); top = np.maximum(top, np.where(d > .05, z.ravel()+d, 0))
    wet, top = wet.reshape(NY, NX), top.reshape(NY, NX); m = gaussian_filter((top > 0)*1., 1.2); level = np.where(m > .02, gaussian_filter(top, 1.2)/np.maximum(m, 1e-6), 0)
    v = gzip.decompress(open(H+'houses.dat', 'rb').read()); o = 4; homes = []
    for _ in range(struct.unpack_from('<I', v, 0)[0]):
        cx, cy, fl, lo, h, flag, k = struct.unpack_from('<5H2B', v, o); o += 12; R = np.frombuffer(v, '<i2', 2*k, o).reshape(-1, 2)/50+[cx/5, cy/5]; o += 4*k; F = []
        if flag & 1:
            q = v[o]; o += 1; sv = []
            for _ in range(q): a, b, t = struct.unpack_from('<2hB', v, o); o += 5; sv.append((cx/5+a/50, cy/5+b/50, min(t/40, 5.5)))
            q = v[o]; o += 1
            for _ in range(q): c = v[o]; F.append([sv[i] for i in v[o+1:o+1+c]]); o += 1+c
        homes.append((cx/5, cy/5, fl/500, h/100, R, F))
    at = np.array([h[:2] for h in homes])
    if X0 is None: # the block with the bayou in it, plenty of homes, and about half of them flooded
        best = None
        for y in range(0, NY*8-HH, 40):
            for x in range(0, NX*8-WW, 40):
                w = wet[y//8:(y+HH)//8, x//8:(x+WW)//8]; f = (w < 255).mean(); ch = (w < 4).mean(); k = ((at[:, 0] > x) & (at[:, 0] < x+WW) & (at[:, 1] > y) & (at[:, 1] < y+HH)).sum(); sc = k*(1-abs(f-.55))*min(ch/.05, 1)
                if best is None or sc > best[0]: best = (sc, x, y, k, f, ch)
        print('block', best); X0, Y0 = best[1:3]
    S = WW/2.5; UP = 1.7; base = np.percentile(z[Y0//8:(Y0+HH)//8, X0//8:(X0+WW)//8], 60); g = lambda f, x, y, o=1: map_coordinates(f, [np.asarray(y)/8-.5, np.asarray(x)/8-.5], order=o, mode='nearest'); W = lambda x, h, y: np.stack([(x-X0-WW/2)/S, (h-base)*UP/S, (y-Y0-HH/2)/S], 1)
    P, C, E = [], [], []; add = lambda p, c, e=255: (P.append(p), C.append(np.broadcast_to(c, (len(p), 3)).astype(float)), E.append(np.broadcast_to(e, len(p)))); sun = np.array([-.45, .8, .4]); sun /= np.linalg.norm(sun)
    near = [h for h in homes if X0+4 < h[4][:, 0].min() and h[4][:, 0].max() < X0+WW-4 and Y0+4 < h[4][:, 1].min() and h[4][:, 1].max() < Y0+HH-4]; print('houses', len(near))
    mask = np.zeros((HH*2, WW*2), 'u1'); [cv2.fillPoly(mask, [((h[4]-[X0, Y0])*2).round().astype(np.int32)], 1) for h in near]; free = lambda x, y: mask[((y-Y0)*2).astype(int).clip(0, HH*2-1), ((x-X0)*2).astype(int).clip(0, WW*2-1)] == 0
    def grid(n): a = (WW*HH/n)**.5; x, y = np.meshgrid(np.arange(a/2, WW, a), np.arange(a/2, HH, a)); k = x.size; return X0+x.ravel()+rg.uniform(-.3, .3, k)*a, Y0+y.ravel()+rg.uniform(-.3, .3, k)*a
    # ground, coloured from the aerial photo
    photo = np.zeros((HH, WW, 3)); gy, gx = np.mgrid[Y0:Y0+HH, X0:X0+WW]
    for i in range(X0//3072, (X0+WW-1)//3072+1):
        for j in range(Y0//3072, (Y0+HH-1)//3072+1): im = np.array(Image.open(H+f'img/t{i}{j}.webp').convert('RGB').resize((3072, 3072), Image.LANCZOS), float); k = (gx//3072 == i) & (gy//3072 == j); photo[k] = im[gy[k] % 3072, gx[k] % 3072]
    photo = gaussian_filter(photo, (1, 1, 0)); grey = photo.mean(2, keepdims=True); photo = np.clip(grey+(photo-grey)*1.7, 0, 255); photo = (photo/255)**.72*235
    x, y = grid(80000); k = free(x, y); x, y = x[k], y[k]; add(W(x, g(z, x, y), y), photo[(y-Y0).astype(int).clip(0, HH-1), (x-X0).astype(int).clip(0, WW-1)])
    # houses: walls, and every slope of the roof lit from the same side
    tiles = [hx(h) for h in ('#E08A5F', '#C9BEB0', '#A9A4AE', '#E3CB9C', '#C4694C', '#93A7C4', '#D8A27A')]; area = np.array([cv2.contourArea(h[4].astype(np.float32)) for h in near])+60; share = area/area.sum()*84000
    for (hx_, hy_, fl, ht, R, F), m in zip(near, share):
        m = int(m); top_ = fl+ht; tc = tiles[rg.integers(len(tiles))]; lo_, hi_ = R.min(0), R.max(0); q = rg.uniform(lo_, hi_, (m*3, 2)); q = q[inside(q[:, 0], q[:, 1], R)][:m]
        if len(q):
            hh, li = np.full(len(q), top_), np.full(len(q), sun[1])
            for f in F:
                f = np.array(f); 
                if len(f) < 3: continue
                A = np.c_[f[:, 0]-hx_, f[:, 1]-hy_, np.ones(len(f))]; co = np.linalg.lstsq(A, f[:, 2], rcond=None)[0]; k = inside(q[:, 0], q[:, 1], f[:, :2]); hh[k] = top_+co[0]*(q[k, 0]-hx_)+co[1]*(q[k, 1]-hy_)+co[2]; nn = np.array([-co[0], 1, -co[1]]); li[k] = max(0, nn@sun/np.linalg.norm(nn))
            add(W(q[:, 0], hh, q[:, 1]), tc*(.42+.68*li)[:, None])
        r2 = np.roll(R, -1, 0); L = np.hypot(*(r2-R).T); k = int(m*.42); i = rg.choice(len(R), k, p=L/L.sum()); u = rg.random(k); w = R[i]+(r2[i]-R[i])*u[:, None]; nn = np.stack([(r2-R)[i, 1], np.zeros(k), -(r2-R)[i, 0]], 1)/np.maximum(L[i], 1e-6)[:, None]; add(W(w[:, 0], fl+ht*rg.random(k), w[:, 1]), hx('#FFF1DC')*(.5+.5*np.abs(nn@sun))[:, None])
    # trees: round tops, lighter where the sun hits
    T = np.fromfile(H+'trees.bin', np.dtype([('x', '<u2'), ('y', '<u2'), ('r', 'u1'), ('c', 'u1', 3)])); tx, ty, tr = T['x']/4*.75, T['y']/4*.75, T['r']/20; k = (tx > X0+6) & (tx < X0+WW-6) & (ty > Y0+6) & (ty < Y0+HH-6) & (tr > 1.6); tx, ty, tr = tx[k], ty[k], tr[k]; print('trees', k.sum()); n = 46000; i = rg.choice(len(tx), n, p=tr**2/(tr**2).sum()); v = rg.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 1] = np.abs(v[:, 1])*1.1-.1
    li = np.clip(v@sun, 0, 1); hue = rg.random(len(tx))[i][:, None]; add(W(tx[i]+v[:, 0]*tr[i], g(z, tx[i], ty[i])+tr[i]*.75+v[:, 1]*tr[i]*.85, ty[i]+v[:, 2]*tr[i]), (hx('#4FA05A')*hue+hx('#7DB653')*(1-hue))*(.4+.75*li)[:, None])
    # water at its highest, each dot marked with when the water first reached it
    x, y = grid(78000); lv = g(level, x, y); k = (lv > g(z, x, y)+.06) & free(x, y); x, y, lv = x[k], y[k], lv[k]; w = wet[(y/8).astype(int), (x/8).astype(int)]; k = w < 255; add(W(x[k], lv[k]+.1, y[k]), hx('#2E8BE6')*(.8+.35*rg.random(k.sum()))[:, None], w[k].clip(0, 250)); print('water', k.sum())
    # the cut sides of the block
    n = 14000; u, q, side = rg.random(n), rg.random(n)**1.3, rg.random(n)*(WW+HH)*2; x = np.where(side < WW*2, X0+u*WW, np.where(side < WW*2+HH, X0, X0+WW-.5)); y = np.where(side < WW, Y0, np.where(side < WW*2, Y0+HH-.5, Y0+u*HH)); h = g(z, x, y); add(W(x, h-q*(h-base+15), y), hx('#B08A62')*(1-.75*q)[:, None])
    save('flood', np.vstack(P), np.vstack(C), np.concatenate(E), -24, 36, 240000)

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
    tot = sum(s[2].sum() for s in S); P, C, G = [], [], []
    paint = lambda n: None if 'decal' in n or 'glass' in n else hx('#FF2F47') if n.endswith('paint') or 'color' in n else hx('#FFF6F2') if 'number' in n or 'hub' in n or 'mirror' in n else hx('#8C96B8') if 'sidewall' in n else hx('#4D5674')
    for V, F, A, nn, uv, pb, m in S:
        k = int(1800000*A.sum()/tot); tone = paint(m.get('name', ''))
        if not k or tone is None: continue
        f = rg.choice(len(F), k, p=A/A.sum()); u, v = rg.random(k), rg.random(k); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; W = np.stack([1-u-v, u, v], 1); p = np.einsum('ij,ijk->ik', W, V[F[f]]); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])**(1/2.2)*255; c = np.tile(base, (k, 1)); bt = pb.get('baseColorTexture')
        if bt and uv is not None:
            t = bt.get('extensions', {}).get('KHR_texture_transform', {}); q = np.einsum('ij,ijk->ik', W, uv[F[f]])*np.array(t.get('scale', [1, 1]))+np.array(t.get('offset', [0, 0])); I = img(bt['index']); hh, ww = I.shape[:2]; c = I[(q[:, 1]%1*(hh-1)).astype(int), (q[:, 0]%1*(ww-1)).astype(int)]*base/255
        P.append(p); C.append(np.tile(tone, (k, 1))*(.86+.14*(c.mean(1) > 90))[:, None] if not m['name'].endswith('paint') else np.where((c@[.3, .59, .11] > 150)[:, None], tone, tone*.8)); G.append(nn[f]/np.maximum(np.linalg.norm(nn[f], axis=1), 1e-12)[:, None])
    p, c, gn = np.vstack(P), np.vstack(C), np.vstack(G); lo, hi = p.min(0), p.max(0); print('car box', lo, hi); p = p-(lo+hi)/2; 
    if hi[2]-lo[2] > hi[0]-lo[0]: p = p[:, [2, 1, 0]]*[1, 1, -1]; gn = gn[:, [2, 1, 0]]*[1, 1, -1]
    p = p/np.abs(p[:, 0]).max()*1.2
    # drop dots buried inside the car: keep what can be seen from at least one of 20 directions
    seen = np.zeros(len(p), bool)
    for yw in range(0, 360, 36):
        for pt in (8, 40):
            X, Y = rot(p, yw, pt); y_, q_ = np.radians(yw), np.radians(pt); Z = p[:, 1]*np.sin(q_)+(-p[:, 0]*np.sin(y_)+p[:, 2]*np.cos(y_))*np.cos(q_)
            key = ((X+1.5)/.006).astype(int)*1000+((Y+1.5)/.006).astype(int); front = np.full(key.max()+1, -9.); np.maximum.at(front, key, Z); seen |= Z > front[key]-.012
    print('car visible', seen.mean()); p, c, gn = p[seen], c[seen], gn[seen]
    c = c*(.36+.52*np.abs(gn[:, 1])+.3*np.abs(gn[:, 2]))[:, None]*1.08 # lit from above and one side
    i = rg.permutation(len(p))[:109000]; n = 11000; s = np.stack([rg.uniform(-1.6, 1.6, n), np.full(n, p[:, 1].min())+rg.normal(0, .004, n), np.sign(rg.random(n)-.5)*(rg.random(n)**.7*.75+.0)], 1)
    save('car', np.vstack([p[i], s]), np.vstack([c[i], np.tile(hx('#5C6B96'), (n, 1))]), np.concatenate([np.zeros(len(i)), np.full(n, 255)]), 35, 15)

def race():
    R = DEV+'race-replay-3d-web/public/data/'; d = json.load(open(R+'race.json')); w = json.load(open(R+'world.json')); t = d['track']; x, y = np.array(t['x']), np.array(t['y']); hw = np.array(t['halfWidth']); m = len(x)
    cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2; sc = 2.5/max(np.ptp(x), np.ptp(y)); tx = np.roll(x, -1)-np.roll(x, 1); ty = np.roll(y, -1)-np.roll(y, 1); l = np.hypot(tx, ty); nxx, nyy = -ty/l, tx/l
    turn = np.ptp(y) > np.ptp(x); W = lambda a, b, h: np.stack([(b-cy)*sc, h*sc, (a-cx)*sc], 1) if turn else np.stack([(a-cx)*sc, h*sc, -(b-cy)*sc], 1)
    import cv2; from shapely.geometry import LineString, Polygon, Point; from shapely import contains_xy
    P, C, E = [], [], []; add = lambda p, c: (P.append(p), C.append(np.broadcast_to(c, (len(p), 3)).astype(float)), E.append(np.zeros(len(p))))
    # the land: everything within 120 m of the track, holes filled, so the map has one clean edge
    ring = LineString(np.c_[np.append(x, x[0]), np.append(y, y[0])]); land = Polygon(ring.buffer(170).exterior).buffer(-110).buffer(60); bx0, by0, bx1, by1 = land.bounds
    cs = np.array(w['sat']['near']['corners']); M = np.linalg.inv(np.c_[cs[1]-cs[0], cs[3]-cs[0]]); sea = cv2.GaussianBlur(np.array(Image.open(DEV+'race-replay-3d-web/public/geo/water-near.png').convert('L')), (0, 0), 2); SH, SW = sea.shape
    def is_sea(a, b): q = (np.c_[a, b]-cs[0])@M.T; return sea[(q[:, 1]*SH).astype(int).clip(0, SH-1), (q[:, 0]*SW).astype(int).clip(0, SW-1)] > 127
    st = 3.6; gx, gy = np.meshgrid(np.arange(bx0, bx1, st), np.arange(by0, by1, st)); gx, gy = gx.ravel(), gy.ravel(); k = contains_xy(land, gx, gy); gx, gy = gx[k], gy[k]; wt = is_sea(gx, gy); bank = np.zeros(len(gx), bool)
    for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5)): bank |= is_sea(gx+a, gy+b) != wt
    add(W(gx, gy, np.where(wt, -3., 0.)), np.where(bank[:, None], hx('#8FD0FF'), np.where(wt[:, None], hx('#2B6FC0'), hx('#3B3570')))); print('ground dots', len(gx), 'water', wt.mean().round(2))
    ex = land.exterior; n = 9000; q = np.array([ex.interpolate(t).coords[0] for t in rg.random(n)*ex.length]); add(W(q[:, 0], q[:, 1], np.full(n, 1.)), hx('#C9BBFF')); n = 15000; q = np.array([ex.interpolate(t).coords[0] for t in rg.random(n)*ex.length]); d_ = rg.random(n)**1.2; add(W(q[:, 0], q[:, 1], -d_*42), hx('#7C68D8')*(1-.8*d_)[:, None])
    # buildings that stand wholly on the land, with solid roofs and walls
    B = []
    for kind, L in (('b', w['buildings']), ('g', w['grandstands'])):
        for b in L:
            q = np.array(b['p'], float).reshape(-1, 2)
            if len(q) < 3: continue
            g = Polygon(q).buffer(0)
            if g.is_empty or g.geom_type != 'Polygon' or g.area < (150 if kind == 'b' else 60) or not land.buffer(-8).contains(g) or ring.distance(g) < 9 and kind == 'b': continue
            B.append((q, g, float(b.get('h', 12) or 12), kind))
    ar = np.array([g.area+g.length*h*.8 for _, g, h, _ in B]); print('buildings', len(B))
    for (q, g, h, kind), m in zip(B, ar/ar.sum()*64000):
        m = int(m)+12; h = min(h, 60)*1.5; a0, b0, a1, b1 = g.bounds; u = rg.uniform((a0, b0), (a1, b1), (int(m*.5*max(1, (a1-a0)*(b1-b0)/g.area))+4, 2)); u = u[contains_xy(g, u[:, 0], u[:, 1])]; roof = hx('#FFC76B') if kind == 'g' else hx('#A897F2'); add(W(u[:, 0], u[:, 1], np.full(len(u), h)), roof)
        k = int(m*.5)+4; t = rg.random(k)*g.length; u = np.array([g.exterior.interpolate(v).coords[0] for v in t]); f = np.where(rg.random(k) < .3, 1, rg.random(k)); add(W(u[:, 0], u[:, 1], f*h), roof*(.34+.3*f)[:, None])
    # the track, solid, with the pit lane beside it
    n = 34000; i = rg.integers(0, len(x), n); j = (i+1) % len(x); u = rg.random(n); off = rg.uniform(-1, 1, n)*np.maximum(hw[i]*1.25, 8); add(W(x[i]+(x[j]-x[i])*u+nxx[i]*off, y[i]+(y[j]-y[i])*u+nyy[i]*off, np.full(n, 3.)), hx('#FFFFFF')); pl = d['pitLane']; a, b = np.array(pl['x']), np.array(pl['y']); n = 4000; i = rg.integers(0, len(a), n); add(W(a[i]+rg.normal(0, 1.6, n), b[i]+rg.normal(0, 1.6, n), np.full(n, 3.)), hx('#9AA6D8'))
    # 22 cars, each a small clump that the page moves along the real recorded positions
    for k, dr in enumerate(d['drivers']): v = rg.normal(size=(900, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; P.append(v*.026+[0, .02, 0]); C.append(np.tile(hx(dr['color'])*.8+51, (900, 1))); E.append(np.full(900, k+1))
    save('race', np.vstack(P), np.vstack(C), np.concatenate(E), 15, 45, 240000)
    raw = open(R+'race.bin', 'rb').read(); S = np.frombuffer(raw, '<i4', d['frames']*22, 0).reshape(22, -1)*.001; f0 = int(d['raceStart']/d['dt']) if d['raceStart'] < 5000 and d['raceStart']*4 < d['frames'] else d['raceStart']; fr = f0+np.arange(0, 270*4, 2)
    cum = np.concatenate([[0], np.cumsum(np.hypot(np.roll(x, -1)-x, np.roll(y, -1)-y))]); s = S[:, fr] % cum[-1]; px = np.interp(s, cum, np.append(x, x[0])); py = np.interp(s, cum, np.append(y, y[0])); q = np.stack([W(px[c], py[c], np.full(len(fr), 4.)) for c in range(22)], 1); (q*16384).astype('<i2').tofile(OUT+'cars.bin'); print('cars', q.shape, 'lap distance covered', (S[0, fr[-1]]-S[0, fr[0]])/cum[-1])

def kart():
    D = json.load(open('C:/Users/adity/Projects/full-send-karting/src/tracks.json')); print(len(D)); P, C, E = [], [], []; n = N//81+1
    for k, t in enumerate(D):
        o = np.array(t['o'], float).reshape(-1, 2); q = np.vstack([o, o[:1]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); u = rg.random(n); s = u*L[-1]; x, y = np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1]); lo, hi = o.min(0), o.max(0)
        if hi[1]-lo[1] > hi[0]-lo[0]: x, y = y, x; lo, hi = lo[::-1], hi[::-1]
        sc = min(.235/(hi[0]-lo[0]), .165/(hi[1]-lo[1])); x, y = (x-(lo[0]+hi[0])/2)*sc, (y-(lo[1]+hi[1])/2)*sc; j = rg.normal(0, .0011, (n, 2)); P.append(np.stack([(k%9-4)*.272+x+j[:, 0], -(k//9-4)*.2+y+j[:, 1], rg.normal(0, .001, n)], 1)); C.append(np.tile(hx('#FFD034'), (n, 1))); E.append(u*255)
    save('kart', np.vstack(P), np.vstack(C), np.concatenate(E))

def tube(a, b, r, n):
    """about n*Q dots on a round bar from a to b"""
    n = int(n*Q)
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); t, k = rg.random(n), rg.random(n)*2*np.pi; return a+np.outer(t, b-a)+r*(np.outer(np.cos(k), u)+np.outer(np.sin(k), w))
def box(lo, hi, n, edge=.35):
    """about n*Q dots on the faces of a box, some of them on its edges"""
    n = int(n*Q)
    lo, hi = np.array(lo, float), np.array(hi, float); d = np.maximum(hi-lo, 1e-6); ar = np.array([d[1]*d[2], d[0]*d[2], d[0]*d[1]]); ax = rg.choice(3, n, p=ar/ar.sum()); u = rg.random((n, 3)); u[np.arange(n), ax] = rg.random(n) < .5
    e = rg.random(n) < edge; o = (ax+1+(rg.random(n) < .5)) % 3; u[e, o[e]] = rg.random(e.sum()) < .5; return lo+u*d

def rocket():
    """One Hoverslam landing. extra: 1 rocket, 2 flame, 3 ship, 4 sea, 10 to 250 a planned path (by when it was worked out)."""
    d = json.load(open(T+'/rocket.json')); R = np.array(d['rows']); sx, sz = d['ship']; K = 60.; t0, t1 = R[0, 0], R[-1, 0]; P, C, E = [], [], []; W = lambda q: (q-[sx, 62, sz])/K
    def add(p, c, e): P.append(p); C.append(np.broadcast_to(c, (len(p), 3)).copy()); E.append(np.full(len(p), e))
    n = 22000; a = rg.random(n)*2*np.pi; y = rg.uniform(-13.8, 26.8, n); L = 1-np.clip((6-y)/22, 0, 1)*.62; p = np.stack([np.cos(a)*1.9, y, np.sin(a)*1.9], 1); c = np.where((y > 22)[:, None], hx('#8FA6AD'), hx('#FFFDF6')*L[:, None]*(.86+.14*np.cos(a-.8))[:, None]); P.append(p/K); C.append(c); E.append(np.full(n, 1))
    for i in range(4):
        q = i*np.pi/2; cs, sn = np.cos(q), np.sin(q); add(tube([cs*1.9, -12.6, sn*1.9], [cs*11, -16, sn*11], .42, 420)/K, hx('#8FA6AD'), 1); add(tube([cs*1.9, -5, sn*1.9], [cs*10, -15.6, sn*10], .2, 200)/K, hx('#8FA6AD'), 1)
        q += np.pi/4; cs, sn = np.cos(q), np.sin(q); m = 650; u, v = rg.uniform(2, 4.4, m), rg.uniform(-1.2, 1.2, m); k = rg.random(m) < .5; u[k] = 2+np.round((u[k]-2)/.4)*.4; v[~k] = np.round(v[~k]/.4)*.4; add(np.stack([cs*u-sn*v, 24+rg.uniform(-.3, .3, m), sn*u+cs*v], 1)/K, hx('#5B4B40'), 1)
    n = 12500; a, r, k = rg.random(n)*2*np.pi, np.sqrt(rg.random(n)), rg.random(n); p = np.stack([np.cos(a)*r*1.5, -14.5-k*26, np.sin(a)*r*1.5], 1); P.append(p/K); C.append(np.where((r < .45)[:, None], hx('#FFF6D8'), hx('#FFC247')*(1-k[:, None])+hx('#FF6A2B')*k[:, None])); E.append(np.full(n, 2))
    # the ship: deck with its landing rings, hull below
    n = 19000; x, z = rg.uniform(-40, 40, n), rg.uniform(-23, 23, n); r = np.hypot(x, z); ring = (np.abs(r-18) < .9) | (np.abs(r-9) < .7) | (r < 1.4); edge = (np.abs(np.abs(x)-38.4) < .7) | (np.abs(np.abs(z)-21.4) < .7); P.append(W(np.stack([x+sx, np.full(n, 6.), z+sz], 1))); C.append(np.where(ring[:, None], hx('#FFFDF6'), np.where(edge[:, None], hx('#FFC247'), hx('#33505C')))); E.append(np.full(n, 3))
    add(W(box([sx-39, 0, sz-22], [sx+39, 5.6, sz+22], 2200)), hx('#26414D'), 3)
    for i in (-1, 1):
        for j in (-1, 1): add(W(box([sx+i*35-3, 6, sz+j*19-2.5], [sx+i*35+3, 11, sz+j*19+2.5], 260)), hx('#E9EFEA'), 3)
    n = 26000; q = rg.random(n)**.6*1.5; a = rg.random(n)*2*np.pi; x, z = np.cos(a)*q, np.sin(a)*q*.8; k = ~((np.abs(x) < .67) & (np.abs(z) < .39)); h = rg.random(n); P.append(np.stack([x, np.full(n, -62/K+.02), z], 1)[k]); C.append((hx('#7FD0CB')*h[:, None]+hx('#0E6F76')*(1-h[:, None]))[k]); E.append(np.full(k.sum(), 4))
    for t, r in d['plans']:
        r = np.array(r).T; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]); u = rg.random(150)*L[-1]; q = W(np.stack([np.interp(u, L, r[:, i]) for i in range(3)], 1)); q = q[q[:, 1] < 1.45]; add(q, hx('#BFEDE4'), 10+np.clip((t-t0)/(t1-t0), 0, 1)*240)
    save('rocket', np.vstack(P), np.vstack(C), np.concatenate(E), 20, 8)
    f = np.zeros((len(R), 8), '<f4'); f[:, :3] = W(R[:, 1:4]); f[:, 3:6] = R[:, 4:7]; f[:, 6] = R[:, 7]; f.tofile(OUT+'flight.bin'); print('flight', len(R), 'steps', t1-t0, 's')

def globe():
    """Land from the map CitizenX uses (Natural Earth). extra: 1 to 250 a story pin, by its place in the list; 0 the rest."""
    w = json.load(open(T+'/world.json')); sc, tr = np.array(w['transform']['scale']), np.array(w['transform']['translate']); A = [np.cumsum(np.array(a), 0)*sc+tr for a in w['arcs']]; HH = 1536; im = Image.new('L', (HH*2, HH)); d = ImageDraw.Draw(im); B = []
    for g in w['objects']['countries']['geometries']:
        for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']] if g['type'] == 'Polygon' else []):
            for j, ring in enumerate(poly): r = np.vstack([A[i] if i >= 0 else A[~i][::-1] for i in ring]); d.polygon([((x+180)/360*HH*2, (90-y)/180*HH) for x, y in r], fill=0 if j else 255)
    m = np.array(im) > 0; S3 = lambda lo, la, r=1.: np.stack([np.cos(la)*np.sin(lo)*r, np.sin(la)*r, np.cos(la)*np.cos(lo)*r], 1)
    n = 260000; k = np.arange(n)+.5; la = np.arcsin(1-2*k/n); lo = (k*2.399963) % (2*np.pi)-np.pi; land = m[np.clip(((np.pi/2-la)/np.pi*HH).astype(int), 0, HH-1), np.clip(((lo+np.pi)/(2*np.pi)*HH*2).astype(int), 0, HH*2-1)]
    P, C, E = [S3(lo[land], la[land])], [hx('#F5F2EA')*(.72+.28*rg.random(land.sum()))[:, None]], [np.zeros(land.sum())]; q = ~land & (np.arange(n) % 10 == 0); P.append(S3(lo[q], la[q])); C.append(np.tile(hx('#3C5480'), (q.sum(), 1))); E.append(np.zeros(q.sum()))
    i = rg.permutation(len(P[0]))[:78000]; P[0], C[0], E[0] = P[0][i], C[0][i], E[0][i]; st = np.radians(np.array(json.load(open(T+'/stories.json')), float)); print('stories', len(st))
    for j, (x, y) in enumerate(st):
        n = 750; v = S3(np.array([x]), np.array([y]))[0]; h = np.where(rg.random(n) < .45, rg.random(n)*.16, .16); s = rg.normal(size=(n, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; P.append(v*(1+h)[:, None]+s*np.where(h > .159, .02, .003)[:, None]); C.append(np.tile(hx('#FFC44D'), (n, 1))); E.append(np.full(n, j+1))
    n = 6500; a = rg.random(n)*2*np.pi; P.append(np.stack([np.cos(a)*1.3, rg.normal(0, .003, n), np.sin(a)*1.3], 1)); C.append(np.tile(hx('#D1A03A'), (n, 1))); E.append(np.full(n, 255))
    save('globe', np.vstack(P), np.vstack(C), np.concatenate(E), 0, 15)

def ftc():
    """The 2024-25 field, in inches as in the team's code. extra: 1 robot, 2 its lift, 3 the lift's carriage; 0 the field."""
    K = 62.; P, C, E = [], [], []; F = lambda x, y, h: np.stack([-(np.asarray(x, float)-72)/K, np.asarray(h, float)/K, (np.asarray(y, float)-72)/K], 1)
    def add(p, c, e=0): P.append(p); C.append(np.broadcast_to(c, (len(p), 3)).copy()); E.append(np.full(len(p), e))
    ink, cream, yel, red, blu = [hx(h) for h in ('#7C89AB', '#FFF4E4', '#FFD84A', '#FF4A4A', '#4F86FF')]; fb = lambda lo, hi, n, e=.35: (lambda b: F(b[:, 0], b[:, 1], b[:, 2]))(box(lo, hi, n, e))
    n = 24000; s = rg.random(n) < .5; g = rg.integers(0, 7, n)*24.; u = rg.random(n)*144; j = rg.normal(0, .16, n); add(F(np.where(s, g+j, u), np.where(s, u, g+j), np.zeros(n)), ink); n = 12000; add(F(rg.random(n)*144, rg.random(n)*144, np.zeros(n)), hx('#2E3856'))
    for x0, y0, x1, y1 in ((0, 0, 144, 0), (0, 144, 144, 144), (0, 0, 0, 144), (144, 0, 144, 144)): n = 2500; u = rg.random(n); add(F(x0+(x1-x0)*u, y0+(y1-y0)*u, np.where(rg.random(n) < .75, 12, rg.random(n)*12)), cream)
    # the submersible in the middle, the two corner baskets, and the coloured samples
    for z in (1, 13, 20, 26):
        for a, b in (((58, 50), (58, 94)), ((86, 50), (86, 94)), ((58, 50), (86, 50)), ((58, 94), (86, 94))): q = tube([*a, z], [*b, z], .5, 240); add(F(q[:, 0], q[:, 1], q[:, 2]), ink if z in (1, 13) else red if a[0] > 72 else blu)
    for x in (58, 86):
        for y in (50, 94): q = tube([x, y, 0], [x, y, 26], .7, 200); add(F(q[:, 0], q[:, 1], q[:, 2]), ink)
    for cx, cy, sx, sy, c in ((3, 141, 1, -1, blu), (141, 3, -1, 1, red)):
        for h in (25.75, 43): add(fb([min(cx, cx+sx*12), min(cy, cy+sy*12), h-5], [max(cx, cx+sx*12), max(cy, cy+sy*12), h], 700, .7), c)
        q = tube([cx, cy, 0], [cx, cy, 43], .6, 260); add(F(q[:, 0], q[:, 1], q[:, 2]), ink); n = 1000; u = rg.random(n)*30; add(F(cx+sx*u, cy+sy*(30-u), np.zeros(n)), c)
    for i in range(3):
        for x, y, c in ((48, 121+i*10, yel), (96, 23-i*10, yel), (48, 23-i*10, blu), (96, 121+i*10, red)): add(fb([x-1.75, y-.75, 0], [x+1.75, y+.75, 1.5], 160), c)
    for i in range(34): x, y = rg.uniform(62, 82), rg.uniform(54, 90); add(fb([x-1.75, y-.75, 1], [x+1.75, y+.75, 2.5], 60), [yel, red, blu][i % 3])
    # the route from the team's regional autonomous program
    path = np.array(PATH); 
    for a, b in zip(path[:-1], path[1:]): l = np.hypot(*(b[:2]-a[:2])); n = int(l*34)+50; u = rg.random(n); add(F(a[0]+(b[0]-a[0])*u+rg.normal(0, .25, n), a[1]+(b[1]-a[1])*u+rg.normal(0, .25, n), np.full(n, .6)), cream)
    # an 18 inch robot: four mecanum wheels, channel frame, a two-stage lift and a claw. x is forward.
    def bot(p, c, e=1): add(np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)/K, c, e)
    for x in (-6.2, 6.2):
        for y in (-7.6, 7.6):
            n = 1550; a = rg.random(n)*2*np.pi; v = rg.uniform(-1.1, 1.1, n); rim = rg.random(n) < .75; r = np.where(rim, 2.05, np.sqrt(rg.random(n))*1.7); ro = np.sin(a*8+v*2.6*np.sign(x*y)) > 0; bot(np.stack([x+np.cos(a)*r, y+np.where(rim, v, np.sign(v)*1.1), 2.05+np.sin(a)*r], 1), np.where((rim & ro)[:, None], yel, ink))
    for y in (-5.6, 5.6): bot(box([-9, y-.9, 2], [9, y+.9, 4], 900), cream)
    for x in (-8, 0, 7.5): bot(box([x-.8, -5, 2.2], [x+.8, 5, 4], 420), cream)
    bot(box([-5.5, -3, 4], [.5, 3, 6.4], 520), hx('#5A6484')); bot(box([2, -2.6, 4], [6, 2.6, 5.6], 260), blu)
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
        k = int(3200000*A.sum()/tot*(.10 if c[3] < .5 else 1))
        if not k: continue
        f = rg.choice(len(F), k, p=A/A.sum()); u, v = rg.random(k), rg.random(k); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; P.append(V[F[f, 0]]*(1-u-v)[:, None]+V[F[f, 1]]*u[:, None]+V[F[f, 2]]*v[:, None]); C.append(np.tile((c[:3]**(1/2.2)*255) if c[3] >= .5 else hx('#BFE3D2'), (k, 1)))
    p, c = np.vstack(P), np.vstack(C); K = .445; p = np.stack([p[:, 0], -p[:, 2]-.254, p[:, 1]], 1); red = (c[:, 0] > 150) & (c[:, 1] < 60); red &= p[:, 1] < .16; c[red] = hx('#3D66F0'); dark = c.max(1) < 70; c[dark] = hx('#3E4A63')+c[dark]*.7
    # keep what can be seen from outside, then add the team number, and balls in the hopper, on the floor and in the air
    seen = np.zeros(len(p), bool)
    for yw in range(0, 360, 30):
        for pt in (6, 30, 60): X, Y = rot(p, yw, pt); y_, q_ = np.radians(yw), np.radians(pt); Z = p[:, 1]*np.sin(q_)+(-p[:, 0]*np.sin(y_)+p[:, 2]*np.cos(y_))*np.cos(q_); key = ((X+1)/.0055).astype(int)*2000+((Y+1)/.0055).astype(int); fr = np.full(key.max()+1, -9.); np.maximum.at(fr, key, Z); seen |= Z > fr[key]-.006
    print('gold visible', seen.mean(), len(p)); i = rg.permutation(np.nonzero(seen)[0])[:94000]; P, C, E = [p[i]], [c[i]], [np.zeros(len(i))]
    f = ImageFont.truetype(T+'/fnt/Archivo.ttf', 200); f.set_variation_by_axes([850 if 'eight' in str(a['name']) else 112 for a in f.get_variation_axes()]); im = Image.new('L', (800, 260)); ImageDraw.Draw(im).text((20, 10), '5829', 255, f); ys, xs = np.nonzero(np.array(im) > 128); sc = .078/np.ptp(ys); up = np.array([0, 1., 0])
    for nn, off in (((0, 0, -1), 0), ((1, 0, 0), .12), ((-1, 0, 0), -.12), ((0, 0, 1), 0)):
        nn = np.array(nn, float); r = np.cross(up, nn); k = rg.integers(0, len(xs), 2700); P.append(nn*.447+r*((xs[k]-xs.mean())*sc+off)[:, None]+up*(.084-(ys[k]-(ys.min()+ys.max())/2)*sc)[:, None]); C.append(np.tile(hx('#FFFFFF'), (2700, 1))); E.append(np.zeros(2700))
    def ball(at, n, e): v = rg.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; P.append(np.array(at)+v*.075); C.append(hx('#FFDE21')*(.72+.28*np.clip(v@[.3, .8, .5], 0, 1))[:, None]); E.append(np.full(n, e))
    for k in range(14): ball([(k % 4-1.5)*.16+rg.uniform(-.02, .02), .27+.12*(k//8)+rg.uniform(-.01, .02), .07+.15*(k % 8//4)+rg.uniform(-.02, .02)], 650, 0)
    for at in ([.6, .075, -.5], [.12, .075, -.7], [-.66, .075, .2]): ball(at, 1000, 0)
    for k in range(7): ball([0, 0, 0], 1050, k+1)
    p = np.vstack(P)/K; e = np.concatenate(E); p[e == 0, 1] -= .62; save('gold', p, np.vstack(C), e, -130, 14)

def show():
    """The stage of One Night: the Earth dome with one person on top, the lights over it, and the far side of the stadium, seat by seat.
    Stands at 1:44 and the dome at 1:30, so the dome is bigger than it should be. extra: 1 dome, 2 light beams, 3 person, 10 to 250 a phone light, 0 the rest."""
    tex = np.array(Image.open(DEV+'ye-live/public/tex/earthc.jpg').convert('RGB').resize((720, 360), Image.LANCZOS)).astype(float); P, C, E = [], [], []
    def add(p, c, e): P.append(p); C.append(np.tile(c, (len(p), 1)) if np.ndim(c) == 1 else c); E.append(np.full(len(p), e) if np.ndim(e) == 0 else e)
    # the dome: a cap of a ball, radius 16.5 m and 11.6 m high
    n = 74000; r0, h0, k = 16.5, 11.6, 1/30; R = (r0*r0+h0*h0)/2/h0; th1 = np.arcsin(r0/R) if h0 < R else np.pi-np.arcsin(r0/R); ct = rg.uniform(np.cos(th1), 1, n); th = np.arccos(ct); ph = rg.random(n)*2*np.pi
    q = np.stack([np.sin(th)*np.cos(ph), ct, np.sin(th)*np.sin(ph)], 1); a, b = np.radians(52), 0; w = np.stack([q[:, 0], q[:, 1]*np.cos(a)+q[:, 2]*np.sin(a), -q[:, 1]*np.sin(a)+q[:, 2]*np.cos(a)], 1)   # tipped over, so land shows as well as ice
    lat, lon = np.arcsin(np.clip(w[:, 1], -1, 1)), np.arctan2(w[:, 0], w[:, 2]); c = tex[((.5-lat/np.pi)*359).astype(int).clip(0, 359), (((lon/np.pi/2+.22) % 1)*719).astype(int)]
    dome = q*R*k; dome[:, 1] += (h0-R)*k; add(dome, np.clip(c*1.05+[10, 26, 62], 0, 255), 1); t = rg.random(5000)*2*np.pi; add(np.stack([np.cos(t)*r0*k, rg.normal(0, .004, 5000), np.sin(t)*r0*k], 1), hx('#9FC4FF'), 0)
    # the person on top, with no face
    top = h0*k
    for a, b, r, m in (((-.011, 0, 0), (-.009, .05, 0), .008, 200), ((.011, 0, 0), (.009, .05, 0), .008, 200), ((0, .05, 0), (0, .098, 0), .017, 500), ((.018, .09, 0), (.04, .118, .012), .006, 160), ((-.018, .09, 0), (-.026, .05, 0), .006, 160)): add(tube(a, b, r, m)+[0, top, 0], hx('#FFF6E4'), 3)
    v = rg.normal(size=(700, 3)); add(v/np.linalg.norm(v, axis=1)[:, None]*.013+[0, top+.118, 0], hx('#FFF6E4'), 3)
    # beams from a small ring high in the roof down to a wide ring on the stage
    for j in range(22):
        a = (j+.5)/22*2*np.pi; m = 900; t = rg.random(m)**.8; s = .004+.012*t; u = np.array([np.cos(a), 0, np.sin(a)]); p = np.outer(1-t, u*2.6*k+[0, 1.36, 0])+np.outer(t, u*23.5*k)+rg.normal(size=(m, 3))*s[:, None]; g = (.62-.36*t)[:, None]; add(p, hx('#DDE8FF')*g+hx(BG)*(1-g), 2)
    # the seats, row by row, from the game's own numbers (src/show/venue.js, 'reliant'). Only the far side and a little of both ends
    K = 1/44
    def ring(hx_, hz, r, step):
        sx, sz = hx_-r, hz-r; L = np.array([2*sx, np.pi*r/2, 2*sz, np.pi*r/2]*2); n = int(L.sum()/step); s = np.arange(n)/n*L.sum(); e = np.concatenate([[0], np.cumsum(L)]); i = np.searchsorted(e, s, 'right')-1; i = i.clip(0, 7); s = s-e[i]; a = s/r; S_, C_ = np.sin(a), np.cos(a)
        return np.stack([np.choose(i, [-sx+s, sx+r*S_, 0*s+hx_, sx+r*C_, sx-s, -sx-r*S_, 0*s-hx_, -sx-r*C_]), np.choose(i, [0*s-hz, -sz-r*C_, -sz+s, sz+r*S_, 0*s+hz, sz+r*C_, sz-s, -sz-r*S_])], 1)
    seat = []
    for HX, HZ, r, y, rows, rise, deep, gap in ((42, 60, 27, 1.8, 30, .42, .84, .86), (63, 81, 46, 17.5, 9, .5, .84, .95), (68, 86, 51, 25.5, 27, .62, .8, 1.02)):
        for j in range(rows):
            o = j*deep+.45; q = ring(HX+o, HZ+o, r+o, gap); ai = np.abs((np.arctan2(q[:, 0], q[:, 1])/(np.pi/14)) % 1-.5); q = q[ai < .465]; seat.append(np.stack([q[:, 1], np.full(len(q), y+j*rise), q[:, 0]], 1))
    s = np.vstack(seat)*K; g = np.abs(s[:, 0])*5/(5-s[:, 2]); s = s[(rg.random(len(s)) < np.clip((.75-s[:, 2])/.5, 0, 1)) & (rg.random(len(s)) < np.clip((1.66-g)/.45, 0, 1))]; print('seats', len(s)); lit = rg.random(len(s)) < .2
    d = s[~lit]; i = rg.integers(0, len(d), 46000); shade = rg.random((len(d), 1)); cc = hx('#35415F')*(1-shade)+hx('#5C6A90')*shade; add(d[i]+rg.normal(0, .004, (46000, 3))+[0, .008, 0], cc[i], 0)
    d = s[lit]; i = np.repeat(np.arange(len(d)), 5); add(d[i]+rg.normal(0, .0022, (len(i), 3))+[0, .022, 0], hx('#F4F6FF'), 10+(i*37) % 240)
    # the gold line of light round the middle, and the crowd on the floor
    q = ring(67.8, 85.8, 50.8, .05); q = np.repeat(q, 4, 0); p = np.stack([q[:, 1]*K, (22.4+rg.random(len(q))*1.3)*K, q[:, 0]*K], 1); p = p[(rg.random(len(p)) < np.clip((.75-p[:, 2])/.5, 0, 1)) & (rg.random(len(p)) < np.clip((1.66-np.abs(p[:, 0])*5/(5-p[:, 2]))/.45, 0, 1))]; p = p[rg.permutation(len(p))[:9000]]; add(p, hx('#FFC163'), 0)
    n = 60000; p = np.stack([rg.uniform(-1.36, 1.36, n), rg.random(n)*.03, rg.uniform(-.95, .72, n)], 1); rr = np.hypot(p[:, 0], p[:, 2]); p = p[(rr > .9) & (rg.random(n) < np.clip((1.5-np.abs(p[:, 0]))/.5, 0, 1)) & (rg.random(n) < np.clip((.72-p[:, 2])/.4, 0, 1))][:12000]; sh = rg.random((len(p), 1)); add(p, hx('#35415F')*(1-sh)+hx('#5C6A90')*sh, 0); i = rg.permutation(len(p))[:700]; i = np.repeat(i, 5); add(p[i]+rg.normal(0, .0022, (len(i), 3))+[0, .02, 0], hx('#F4F6FF'), 10+(i*37) % 240)
    p = np.vstack(P); p[:, 1] -= .52; e = np.concatenate(E); print('dots', len(p)); save('show', p, np.vstack(C), e, 0, 13, N=len(p))

def city():
    """Night Shift's city from its public Hoverslam replay (tools/city.mjs writes city.json): one building per file, as tall as the file is long.
    extra: below 250 is when that floor went up, or for a lit window when the work was saved. 255 is the ground, which is always there."""
    d = json.load(open(T+'/city.json')); K = 1/132; P, C, E = [], [], []; when = lambda i: 3+np.asarray(i)/240*236
    def add(p, c, e): P.append(p); C.append(np.tile(c, (len(p), 1)) if np.ndim(c) == 1 else c); E.append(np.full(len(p), e) if np.ndim(e) == 0 else e)
    WALL = ['#56627F', '#8A6152', '#7C8396', '#7A7466', '#5F7C80', '#6E7890']; BAY = [4.6, 3.1, 3.3, 4.6, 3.6, 6.2]; FL = 3.6; saves = np.array(d['commits'])*240+2
    for b in d['buildings']:
        h = np.array(b['h']); H = h[-1]; st = int(b['style'])
        first = lambda y: np.array([0 if (q := np.flatnonzero(h < v)).size == 0 else q[-1]+1 for v in np.linspace(0, H, 121)])[np.clip(y/max(H, .1)*120, 0, 120).astype(int)]   # the last time it was still lower than y
        ts = b['tiers']+[[1e9, 0]]
        for (y0, s), (y1, _) in zip(ts, ts[1:]):
            y1 = min(y1, H)
            if y1 <= y0: break
            w, l = b['w']*s, b['d']*s; n = int((y1-y0)*(w+l)*2*2.0); side = rg.random(n) < w/(w+l); u = rg.random(n); y = y0+rg.random(n)*(y1-y0); sg = np.where(rg.random(n) < .5, 1, -1); L = np.where(side, w, l)
            x = np.where(side, (u-.5)*w, sg*w/2); z = np.where(side, sg*l/2, (u-.5)*l); bay = BAY[st]; nb = np.maximum(1, np.floor(L/bay)); a = u*nb; ib = np.floor(a); fx = a-ib; fl = np.floor(y/FL); fy = y/FL-fl; face = np.where(side, sg, sg*3)
            win = (np.abs(fx-.5) < .36) & (np.abs(fy-.52) < .3) & (y < H-1.4); r = np.abs(np.sin(ib*12.9+fl*78.2+face*37.7+b['seed']*913.1)*43758.5) % 1; on = win & (r < np.where(fl < 1, .85, .42)); t = first(y)
            shade = np.where(side, np.where(sg > 0, 1.0, .62), np.where(sg > 0, .8, .7))*(.86+.28*rg.random(n)); c = hx(WALL[st])*shade[:, None]+hx('#FFB866')*(.34*np.exp(-y/7))[:, None]; c = np.clip(c, 0, 180)
            c[win & ~on] = hx('#26304A'); warm = np.where((r*977 % 1)[:, None] < .16, hx('#DCE9FF'), np.where((r*331 % 1)[:, None] < .5, hx('#FFC56B'), hx('#FFDB9C'))); c = np.where(on[:, None], warm, c)
            lit = saves[np.minimum(np.searchsorted(saves, t), len(saves)-1)]; e = np.where(on, np.maximum(lit, t)+y/H*3, t); p = np.stack([x, y, z], 1)
            m = int((w+l)*2*5); q = rg.random(m); ss = rg.random(m) < w/(w+l); g = np.where(rg.random(m) < .5, 1, -1); ex, ez = np.where(ss, (q-.5)*w, g*w/2), np.where(ss, g*l/2, (q-.5)*l); top = np.stack([ex, np.full(m, y1), ez], 1)   # a bright line round each roof
            m2 = int((y1-y0)*4*2.2); gy = y0+rg.random(m2)*(y1-y0); post = np.stack([np.where(rg.random(m2) < .5, 1, -1)*w/2, gy, np.where(rg.random(m2) < .5, 1, -1)*l/2], 1); rf = int(w*l*1.2); roof = np.stack([(rg.random(rf)-.5)*w, np.full(rf, y1-.1), (rg.random(rf)-.5)*l], 1); o = np.array([b['x'], 0, b['z']])
            edge = np.clip(hx(WALL[st])*1.35+12, 0, 185); add(p+o, c, when(e)); add(top+o, edge, when(first(top[:, 1]))); add(post+o, edge*.9, when(first(gy))); add(roof+o, hx('#39445F')*(.8+.4*rg.random((rf, 1))), when(first(roof[:, 1])))
    # streets: pavement round every block, dashes down the middle, a lamp every 14 m and small trees
    for c in d['cells']:
        o = np.array([c['i']*72, 0, c['j']*72.]); n = 2100; u, v = rg.uniform(-29, 29, n), rg.uniform(26.5, 29, n); s = np.where(rg.random(n) < .5, 1, -1); f = rg.random(n) < .5; add(np.stack([np.where(f, u, v*s), 0*u+.1, np.where(f, v*s, u)], 1)+o, hx('#7D7768')*(.65+.5*rg.random((n, 1))), 255)
        n = 1100; add(np.stack([rg.uniform(-26, 26, n), 0*rg.random(n), rg.uniform(-26, 26, n)], 1)+o, hx('#3A4157')*(.8+.5*rg.random((n, 1))), 255)
        n = 260; u = rg.uniform(-30, 30, n); u = u[(u % 6) < 3]; add(np.vstack([np.stack([u, 0*u, 0*u+36], 1), np.stack([0*u+36, 0*u, u], 1)])+o, hx('#8C93A6'), 255)
        for a in (-21, -7, 7, 21):
            for q in ((a, 27.5), (a, -27.5), (27.5, a), (-27.5, a)): m = 12; add(np.stack([rg.normal(q[0], .3, m), rg.normal(6, .3, m), rg.normal(q[1], .3, m)], 1)+o, hx('#FFE2A6'), 255)
            for q in ((a+7, 25), (a+7, -25), (25, a+7), (-25, a+7)):
                if rg.random() < .6: m = 34; g = rg.normal(size=(m, 3)); g /= np.linalg.norm(g, axis=1)[:, None]; add(g*[1.9, 2.2, 1.9]+[q[0], 3.6, q[1]]+o, hx('#4E7F56')*(.6+.6*rg.random((m, 1))), 255)
        if c['yard']:   # the crews' yard: a shed with a lit front, and their vans
            for lo, hi, m, col in (((-20, 0, -18), (6, 7, -6), 2600, '#7C8396'), ((-20, 1, -5.9), (6, 5.5, -5.8), 900, '#FFDB9C')): add(box(lo, hi, m)+o, hx(col), 255)
            for i in range(7): add(box((-19+i*5.6, .5, 8), (-16.4+i*5.6, 3, 13.5), 260)+o, hx('#E9ECF2' if i % 3 else '#F2A23C'), 255)
    p = np.vstack(P)*K; c = np.vstack(C); e = np.concatenate(E); print('dots', len(p), 'height', p[:, 1].max()); p[:, 1] -= .3; save('city', p, c, e, 32, 30, N=min(len(p), 220000))

def voice():
    """Voice Guard: two of its own sample clips as sound, time left to right, pitch front to back, loudness up. A real person in front (clip a),
    an AI-made voice behind (clip b, a system Voice Guard never heard while learning). Silence is cut off first, as Voice Guard does.
    extra: below 250 is where in the clip that dot is, so the page can play it through; 255 is the floor."""
    import wave
    def spec(f):
        w = wave.open(DEV+'voice-guard/app/static/samples/'+f); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float); sr = w.getframerate()
        a = np.abs(x); env = np.convolve(a, np.ones(400)/400, 'same'); keep = np.flatnonzero(env > env.max()*10**(-40/20)); x = x[keep[0]:keep[-1]]   # cut silence 40 dB under the peak
        hop, nw = 160, 512; fr = np.lib.stride_tricks.sliding_window_view(x, nw)[::hop]*np.hanning(nw); S = np.abs(np.fft.rfft(fr, axis=1))**2; hz = np.fft.rfftfreq(nw, 1/sr)
        L = 10*np.log10(S+1e-9); cf = np.geomspace(90, 7600, 96); db = np.stack([np.interp(cf, hz, r) for r in L]); db = np.stack([np.convolve(r, np.ones(3)/3, 'same') for r in db]); db -= np.percentile(db, 99.7)   # pitch on a log scale, like the ear
        return np.clip((db+62)/62, 0, 1)   # 0 = 62 dB under the loudest point, 1 = the loudest
    P, C, E = [], [], []
    def add(p, c, e): P.append(p); C.append(c); E.append(e)
    for f, z0, lo_c, hi_c in (('clip_a.wav', .1, '#5B7FC0', '#EAF2FF'), ('clip_b.wav', -.72, '#9A3F7A', '#FFB3DD')):
        h = spec(f); nt, nf = h.shape; Z = .58; X = 1.32
        def at(t, f_):   # loudness between grid points
            ti, fi = np.clip(t*(nt-1), 0, nt-1.001), np.clip(f_*(nf-1), 0, nf-1.001); i, j = ti.astype(int), fi.astype(int); a, b = ti-i, fi-j
            return (h[i, j]*(1-a)*(1-b)+h[i+1, j]*a*(1-b)+h[i, j+1]*(1-a)*b+h[i+1, j+1]*a*b)
        # one line along time for every 3rd pitch band, dots packed where it is loud, and a thin haze over the surface between the lines
        fs = np.arange(1, nf, 3)/(nf-1); m = 110000; on = rg.random(m) < .85; t = rg.random(m); f_ = np.where(on, rg.choice(fs, m), rg.random(m)); y = at(t, f_); q = rg.random(m) < np.where(on, .3+.7*y, .25*y); t, f_, y, on = t[q], f_[q], y[q], on[q]
        y = y**1.5*.46; p = np.stack([(t*2-1)*X, y, z0+f_*Z], 1); g = np.clip(y/.38, 0, 1)[:, None]**.8; c = hx(lo_c)*(1-g)+hx(hi_c)*g; k = (np.where(on, .4, .2)+.6*np.clip(y/.06, 0, 1))[:, None]; c = c*k+hx(BG)*(1-k)
        add(p+rg.normal(0, .0025, (len(p), 3)), c, 3+t*236)
        # a faint floor under each clip
        n = 6000; add(np.stack([rg.uniform(-X, X, n), np.zeros(n), z0+rg.random(n)*Z], 1), np.tile(hx('#2C3550'), (n, 1))*(.8+.4*rg.random((n, 1))), np.full(n, 255.))
    p = np.vstack(P); p[:, 1] -= .12; e = np.concatenate(E); print('dots', len(p)); save('voice', p, np.vstack(C), e, 0, 34, N=min(len(p), 120000))

# every project with a dot picture, numbered like the ids in site/app.js, and its colour
ACC = dict(iris='#7FD6B4', opto='#FF7A45', flood='#4FA3FF', cave='#B79BFF', car='#FF4A62', race='#A48BFF', kart='#FFD034', rocket='#5FD3DC', globe='#F5C35A', ftc='#FF9142', gold='#4FD08A', show='#DCE6FF', city='#7086BD', voice='#F28CC8'); ITEMS = list(ACC)
PAGE = ['iris', 'opto', 'voice', 'rocket', 'city', 'flood', 'cave', 'car', 'race', 'kart', 'show', 'globe', 'ftc', 'gold']   # the order in site/projects.js
def name():
    """The opening: a small copy of every project. extra: 1 to 14, the number of the project."""
    N = 200000; tilt = dict(opto=(0, 12), rocket=(10, 4), flood=(-14, 42), cave=(20, 38), car=(0, 14), race=(12, 46), globe=(0, 15), ftc=(0, 10), gold=(-150, 14), show=(0, 14), city=(34, 22), voice=(-18, 34))
    P, C, E = [], [], []; per = N//len(ITEMS)+1
    for k, n in enumerate(ITEMS):
        b = read(n); e = b['e']; q = dict(iris=e >= 0, rocket=e == 1, globe=e != 255, ftc=(e > 0) & (e < 4), race=e == 0, car=e < 250, gold=e == 0, city=e >= 0, show=(e == 1) | (e == 3) | (e == 2) & (b['p'][:, 2] < 0)).get(n, e >= 0); p, c = b['p'][q]/16384., b['c'][q].astype(float)
        if n == 'kart': q = (np.abs(p[:, 0]+.272*1) < .13) & (np.abs(p[:, 1]-0) < .095); p, c = p[q], c[q]
        if n == 'gold': q = (np.abs(p[:, 0]) < 1.01) & (np.abs(p[:, 2]) < 1.01); p, c = p[q], c[q]
        if n == 'city': q = (p[:, 0] > -.82) & (p[:, 0] < .28) & (np.abs(p[:, 2]) < .83) & ((e < 250) | (rg.random(len(p)) < .5)); p, c = p[q], c[q]   # the middle blocks, or the towers are too small to make out
        if n == 'race': q = c.sum(1) > 660; p, c = p[q], c[q]
        if n == 'voice': q = (np.abs(p[:, 0]+.1) < .62) & (e < 250); p, c = p[q], c[q]   # the middle of the clips, or the copy is a thin strip
        if n == 'iris': q = (np.abs(p[:, 1]) < .78*(1-np.minimum(np.abs(p[:, 0])/1.22, 1)**2.2)+.12); p, c = p[q], c[q]
        yw, pt = tilt.get(n, (0, 0)); y, r = np.radians(yw), np.radians(pt); x, v = rot(p, yw, pt); z = p[:, 1]*np.sin(r)+(-p[:, 0]*np.sin(y)+p[:, 2]*np.cos(y))*np.cos(r); p = np.stack([x, v, z], 1); lo, hi = np.percentile(p, .3, 0), np.percentile(p, 99.7, 0); p = (p-(lo+hi)/2)/max((hi-lo)[0]/2, (hi-lo)[1]/1.5)
        # dark dots would vanish on the dark page, so they take the project's own colour
        l = (c@[.3, .59, .11]/255)[:, None]; w = np.clip((l-.12)/.3, 0, 1); c = c*w+hx(ACC[n])*(.55+.45*rg.random((len(c), 1)))*(1-w)
        i = rg.integers(0, len(p), per) if len(p) < per else rg.permutation(len(p))[:per]; P.append(np.clip(p[i], -1.6, 1.6)); C.append(c[i]); E.append(np.full(per, k+1))
    pp, cc, ee = (np.concatenate(a)[:N] for a in (P, C, E))
    # sorted by where each dot ends up on the page: the copies stand in two rows of eight
    k = np.array([0]+[PAGE.index(n) for n in ITEMS])[ee.astype(int)]; o = np.argsort((k % 8-3.5)/3.5*.87+pp[:, 0]*.15+rg.normal(0, .05, N)); b = np.zeros(N, DOT); b['p'] = np.clip(pp[o]*16384, -32767, 32767); b['c'] = np.clip(cc[o], 0, 255); b['e'] = ee[o]; write('name', b)

for f in (iris, opto, flood, cave, car, race, kart, rocket, globe, ftc, gold, show, city, voice, name):
    if not only or f.__name__ in only: f()
