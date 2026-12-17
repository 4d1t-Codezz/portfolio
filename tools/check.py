"""Clicks through the page like a visitor. python tools/check.py <out folder>"""
import sys, time
from playwright.sync_api import sync_playwright
out = sys.argv[1]; URL = sys.argv[2] if len(sys.argv) > 2 else 'http://localhost:5195/'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def page(w, h, **k):
        g = b.new_page(viewport={'width': w, 'height': h}, **k); g.on('console', lambda m: m.type in ('error', 'warning') and print(m.type, m.text[:300])); g.on('pageerror', lambda e: print('ERR', e)); g.on('response', lambda r: r.status >= 400 and print(r.status, r.url)); g.goto(URL); time.sleep(2); return g
    go = lambda g, i: (g.evaluate("i=>document.getElementById(i).scrollIntoView({behavior:'instant'})", i), time.sleep(1.5))
    shot = lambda g, n: g.screenshot(path=f'{out}/c-{n}.jpg', type='jpeg', quality=80)
    g = page(1440, 860); g.mouse.move(520, 260, steps=5); time.sleep(.6); shot(g, 'name-hover')
    g.evaluate("document.getElementById('iris').scrollIntoView({behavior:'instant'})"); time.sleep(1); g.click('#strip a:nth-child(6)'); time.sleep(3); print('strip click lands on', g.evaluate("document.querySelector('#strip [aria-current]').textContent"))
    g.mouse.move(1000, 400); g.mouse.down(); g.mouse.move(1300, 430, steps=8); shot(g, 'drag'); g.mouse.up()
    g.click('#lights-out [data-pic]'); time.sleep(.8); g.click('[data-go="1"]'); time.sleep(.6); print('viewer', g.evaluate("[box.open, box.querySelector('p').textContent, box.querySelector('img').naturalWidth]")); shot(g, 'viewer'); g.keyboard.press('Escape'); print('viewer closed', not g.evaluate('box.open'))
    g.click('#cave-swarm .links [data-video]'); time.sleep(2.5); print('video plays', g.evaluate("(()=>{const v=box.querySelector('video');return [box.open, !v.hidden, v.videoWidth, v.currentTime>.5, v.muted, v.error?.message]})()")); shot(g, 'video'); g.keyboard.press('Escape'); time.sleep(.3); print('video stops', g.evaluate("box.querySelector('video').paused"))
    # nothing may sit under the bar on the right, and no two blocks of a page may overlap
    for W, H in ((1440, 860), (1920, 1000), (1280, 620), (1024, 700)):
        g.set_viewport_size({'width': W, 'height': H}); time.sleep(.6)
        hit = g.evaluate('''()=>{const R=e=>e.getBoundingClientRect(),O=(a,b)=>a.width&&b.width&&a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1,out=[];for(const s of document.querySelectorAll('.stage')){const t=R(s).top,b=R(document.querySelector('#strip')),bar={left:b.left,right:b.right,width:b.width,top:b.top+t,bottom:b.bottom+t},k=[...s.querySelectorAll('h2,.line,.awards,.text,.links,.role,.facts,.pics,.dotnote,.how')];k.forEach((e,i)=>{const r=R(e);O(r,bar)&&out.push([s.id,e.className,'bar']);r.height&&(r.bottom>t+innerHeight||r.top<t+50)&&out.push([s.id,e.className||e.tagName,'off screen']);k.slice(i+1).forEach(f=>O(r,R(f))&&out.push([s.id,e.className||e.tagName,f.className]));const w=document.createRange();w.selectNodeContents(e);w.getBoundingClientRect().right>R(s.querySelector('.more')).left+1&&s.querySelector('.copy').contains(e)&&out.push([s.id,e.tagName,'into the picture'])})}return out}'''); print(f'{W}x{H} overlaps:', hit)
    g.set_viewport_size({'width': 1440, 'height': 860}); time.sleep(.6)
    # dragging moves dots, and they settle back
    go(g, 'citizenx'); g.mouse.move(950, 250); g.mouse.down(); g.mouse.move(1250, 600, steps=20); shot(g, 'pull'); g.mouse.up(); time.sleep(2.5); shot(g, 'settled')
    go(g, 'opto-haptic'); g.mouse.move(1180, 400); time.sleep(.7); shot(g, 'opto')
    go(g, 'all'); g.hover('#rows li:nth-child(6)'); time.sleep(2.5); shot(g, 'row'); g.click('.filters button:nth-child(3)'); print('simulators shown', g.evaluate("[...document.querySelectorAll('#rows li')].filter(l=>l.offsetHeight).length"))
    g.evaluate("document.getElementById('all').scrollTo({top:1e6,behavior:'instant'})"); time.sleep(.6); g.click('.filters button:nth-child(1)'); g.evaluate("document.getElementById('all').scrollTo({top:1e6,behavior:'instant'})"); time.sleep(.6); shot(g, 'end')
    g = page(1280, 620)
    for i in ('harvey', 'opto-haptic'): go(g, i); shot(g, 'short-'+i)
    g = page(1440, 860, reduced_motion='reduce'); go(g, 'karting'); shot(g, 'still')
    g = page(390, 844, device_scale_factor=2, has_touch=True, is_mobile=True); go(g, 'race-replay'); g.evaluate("scrollBy({top:160,behavior:'instant'})"); time.sleep(.6); shot(g, 'phone')
    none = g.evaluate("[...document.querySelectorAll('.stage'), ...document.querySelectorAll('#rows li')].filter(s=>!s.querySelector('.links a, .go a')).map(s=>s.id||s.textContent.slice(0,40))"); print('projects without a link:', none)
    links = g.evaluate("[...new Set([...document.links].map(a=>a.href.split('#')[0]).filter(h=>h!==location.href.split('#')[0]))]"); bad = []
    for l in links:
        r = g.request.get(l); r.status >= 400 and bad.append((r.status, l))
    print(len(links), 'links, broken:', bad); b.close()
