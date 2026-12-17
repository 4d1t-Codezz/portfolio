"""Uses the page the way a thumb does: real touch swipes on a phone-sized screen. python tools/phone.py <out folder> [url]"""
import sys, time
from playwright.sync_api import sync_playwright
out = sys.argv[1]; URL = sys.argv[2] if len(sys.argv) > 2 else 'http://localhost:5195/'
bad = []
def need(ok, what): print('ok  ' if ok else 'FAIL', what); ok or bad.append(what)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for w, h in ((390, 664), (390, 844), (360, 640), (820, 1180)):
        c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, has_touch=True, is_mobile=True); g = c.new_page(); cdp = c.new_cdp_session(g); tag = f'{w}x{h}'
        g.on('pageerror', lambda e: bad.append(str(e)) or print('ERR', e)); g.goto(URL); time.sleep(2)
        touch = lambda kind, x=0, y=0: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if kind == 'touchEnd' else [{'x': x, 'y': y}]})
        def swipe(x0, y0, x1, y1, n=14, look=None):
            touch('touchStart', x0, y0); r = None
            for k in range(1, n+1): touch('touchMove', x0+(x1-x0)*k/n, y0+(y1-y0)*k/n); time.sleep(.016)
            if look: r = look()
            touch('touchEnd'); return r
        Y = lambda: g.evaluate('scrollY'); drag = lambda: g.evaluate("document.body.classList.contains('dragging')")
        view = g.evaluate("document.querySelector('#view').offsetHeight"); need(g.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{tag} nothing wider than the screen')
        y = Y(); d = swipe(w/2, h*.8, w/2, h*.3, look=drag); time.sleep(.5); need(Y() > y+50 and not d, f'{tag} swiping up on the text scrolls, {Y()-y:.0f}px')
        y = Y(); d = swipe(w/2, view*.85, w/2+6, view*.25, look=drag); time.sleep(.5); need(Y() > y+30 and not d, f'{tag} swiping up on the picture scrolls too, {Y()-y:.0f}px')
        g.evaluate("document.getElementById('citizenx').scrollIntoView()"); time.sleep(1.5); y = Y(); d = swipe(w*.35, view*.55, w*.85, view*.6, look=lambda: (drag(), g.screenshot(path=f'{out}/p-{tag}-drag.jpg', type='jpeg', quality=80))[0]); need(d and abs(Y()-y) < 3, f'{tag} swiping sideways on the picture drags the dots and the page stays put')
        # every section: the picture stays on top, the text starts right under it, no screen is left empty
        for i in g.evaluate("[...document.querySelectorAll('.stage')].map(s=>s.id)"):
            g.evaluate("i=>document.getElementById(i).scrollIntoView()", i); time.sleep(.15)
            r = g.evaluate("i=>[document.querySelector('#view').getBoundingClientRect().top, document.querySelector('#'+i+' .dotnote').getBoundingClientRect().top, document.querySelector('#'+i+' h2').getBoundingClientRect().bottom, document.querySelector('#'+i+' .links a')?.offsetHeight]", i)
            if not (abs(r[0]) < 1 and view <= r[1] < view+40 and r[2] < h and (r[3] or 0) >= 40): need(False, f'{tag} {i} {r}')
        g.evaluate("scrollTo(0, 0)"); time.sleep(.6); g.tap('.minis a[href="#karting"]'); time.sleep(1.2); need(abs(g.evaluate("document.getElementById('karting').getBoundingClientRect().top")-view) < 4, f'{tag} tapping a small picture opens its project')
        g.evaluate("document.getElementById('lights-out').scrollIntoView()"); time.sleep(.3)
        for k in range(4): swipe(w/2, h*.85, w/2, h*.35, n=8); g.screenshot(path=f'{out}/p-{tag}-roll{k}.jpg', type='jpeg', quality=70)
        g.evaluate("scrollTo(0, document.querySelector('#all').offsetTop - innerHeight*.55)"); time.sleep(1); g.screenshot(path=f'{out}/p-{tag}-end.jpg', type='jpeg', quality=80); c.close()
    b.close()
print('failed:', bad) if bad else print('all good'); sys.exit(bool(bad))
