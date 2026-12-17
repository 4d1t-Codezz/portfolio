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
    g.click('#cave-swarm .links a'); time.sleep(2.5); print('video plays', g.evaluate("(()=>{const v=box.querySelector('video');return [box.open, !v.hidden, v.videoWidth, v.currentTime>.5, v.muted, v.error?.message]})()")); shot(g, 'video'); g.keyboard.press('Escape'); time.sleep(.3); print('video stops', g.evaluate("box.querySelector('video').paused"))
    # text must never show through the bottom bar: hide the bar's own words and look for anything left
    for i in g.evaluate("[...document.querySelectorAll('.stage')].map(s=>s.id)"):
        go(g, i); g.evaluate("scrollBy({top:90,behavior:'instant'})"); time.sleep(.4); covered = g.evaluate("(()=>{const r=document.querySelector('#strip').getBoundingClientRect();return [100,300,700,1300].every(x=>document.elementFromPoint(x,r.top+r.height/2).closest('#strip'))&&getComputedStyle(document.querySelector('#strip')).backgroundColor})()"); covered in (False, 'rgba(0, 0, 0, 0)') and print('BAR SEE-THROUGH', i, covered)
    g.evaluate("document.getElementById('opto-haptic').scrollIntoView({behavior:'instant'})"); g.evaluate("scrollBy({top:200,behavior:'instant'})"); time.sleep(1.5); shot(g, 'bar')
    # dragging moves dots, and they settle back
    go(g, 'citizenx'); g.mouse.move(950, 250); g.mouse.down(); g.mouse.move(1250, 600, steps=20); shot(g, 'pull'); g.mouse.up(); time.sleep(2.5); shot(g, 'settled')
    go(g, 'opto-haptic'); g.mouse.move(1180, 400); time.sleep(.7); shot(g, 'opto')
    go(g, 'all'); g.hover('#rows li:nth-child(6)'); time.sleep(2.5); shot(g, 'row'); g.click('.filters button:nth-child(3)'); print('simulators shown', g.evaluate("[...document.querySelectorAll('#rows li')].filter(l=>l.offsetHeight).length"))
    g.evaluate("scrollTo({top:1e6,behavior:'instant'})"); time.sleep(.6); g.click('.filters button:nth-child(1)'); g.evaluate("scrollTo({top:1e6,behavior:'instant'})"); time.sleep(.6); shot(g, 'end')
    g = page(1280, 620)
    for i in ('harvey', 'opto-haptic'): go(g, i); shot(g, 'short-'+i)
    g = page(1440, 860, reduced_motion='reduce'); go(g, 'karting'); shot(g, 'still')
    g = page(390, 844, device_scale_factor=2, has_touch=True, is_mobile=True); go(g, 'race-replay'); g.evaluate("scrollBy({top:160,behavior:'instant'})"); time.sleep(.6); shot(g, 'phone')
    none = g.evaluate("[...document.querySelectorAll('.stage'), ...document.querySelectorAll('#rows li')].filter(s=>!s.querySelector('.links a, .go a')).map(s=>s.id||s.textContent.slice(0,40))"); print('projects without a link:', none)
    links = g.evaluate("[...new Set([...document.links].map(a=>a.href.split('#')[0]).filter(h=>h!==location.href.split('#')[0]))]"); bad = []
    for l in links:
        r = g.request.get(l); r.status >= 400 and bad.append((r.status, l))
    print(len(links), 'links, broken:', bad); b.close()
