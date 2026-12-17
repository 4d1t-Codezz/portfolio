"""Screenshots of every section. python tools/shots.py <out folder> <width> <height> [ids,comma,separated]"""
import sys, time
from PIL import Image
from playwright.sync_api import sync_playwright
out, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); want = sys.argv[4].split(',') if len(sys.argv) > 4 else None
phone = w < 500; names = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2 if phone else 1, has_touch=phone)
    g.on('console', lambda m: m.type in ('error', 'warning') and print(m.type, m.text[:600])); g.on('pageerror', lambda e: print('ERR', e))
    g.goto('http://localhost:5195/'); time.sleep(2.5)
    def snap(n): names.append(f'{out}/{w}-{n}.jpg'); g.screenshot(path=names[-1], quality=85, type='jpeg')
    ids = ['top'] + g.evaluate("[...document.querySelectorAll('.stage')].map(s=>s.id)") + ['all']
    for i in ids:
        if want and i not in want: continue
        g.evaluate("i=>document.getElementById(i).scrollIntoView({behavior:'instant'})", i); time.sleep(3); snap(i)
        tall = g.evaluate("i=>{const r=document.getElementById(i).getBoundingClientRect();return [Math.round(r.height),innerHeight]}", i); print(i, tall) if i != 'top' else None
    if not want or 'mid' in want:
        g.evaluate("document.getElementById('cave-swarm').scrollIntoView({behavior:'instant'})"); time.sleep(1.5)
        if g.evaluate("document.documentElement.classList.contains('paged')"): g.mouse.move(w*.6, h*.5); g.mouse.wheel(0, -100); time.sleep(.45)
        else: g.evaluate("scrollBy({top:-innerHeight*.5,behavior:'instant'})"); time.sleep(.3)
        snap('mid')
    print('paged', g.evaluate("document.documentElement.classList.contains('paged')"))
    print('overflow', g.evaluate("document.documentElement.scrollWidth-innerWidth"), 'fps', g.evaluate("new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t>2000?r(n/2):requestAnimationFrame(f)};f()})")); b.close()
cols = 5 if phone else 2; cw = 390 if phone else 960; ch = int(cw*h/w); per = cols*(1 if phone else 2)
for k in range(0, len(names), per):
    s = Image.new('RGB', (cols*(cw+4), (1 if phone else 2)*(ch+4)), '#888')
    for j, n in enumerate(names[k:k+per]): s.paste(Image.open(n).resize((cw, ch), Image.LANCZOS), (j % cols*(cw+4), j//cols*(ch+4)))
    s.save(f'{out}/sheet-{w}-{k//per}.jpg', quality=88)
