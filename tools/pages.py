"""Checks that scrolling always lands on a whole page: mouse wheel, trackpad, keys, links, resizing. python tools/pages.py [url]"""
import sys, time
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:5195/'; bad = []
NOW = "(()=>{const s=[...document.querySelectorAll('section[data-shape]')],i=s.findIndex(e=>Math.abs(e.getBoundingClientRect().top)<2);return i})()"
def ok(what, got, want): print(('ok  ' if got == want else 'BAD ')+what, got, '' if got == want else f'(wanted {want})'); got == want or bad.append(what)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    c = b.new_context(viewport={'width': 1440, 'height': 860}); g = c.new_page(); g.on('pageerror', lambda e: bad.append(str(e)) or print('ERR', e)); g.goto(url); time.sleep(2.5); g.mouse.move(900, 400)
    now = lambda: g.evaluate(NOW); rest = lambda t=1.4: time.sleep(t); n = g.evaluate("document.querySelectorAll('section[data-shape]').length"); wheel = lambda d: g.mouse.wheel(0, d)
    for k in range(1, 4): wheel(100); rest(); ok(f'one mouse notch, page {k}', now(), k)
    wheel(-100); rest(); ok('one notch back', now(), 2)
    for _ in range(4): wheel(100); time.sleep(.05)
    rest(); ok('four quick notches are one page', now(), 3)
    wheel(100); time.sleep(.95); wheel(100); rest(); ok('two notches a second apart', now(), 5)
    def swipe(peak, step=.016): # a trackpad flick: builds up, then coasts for about a second
        for d in [peak*.2, peak*.6, peak]+[peak*.93**i for i in range(1, 60)]: wheel(max(1, round(d))); time.sleep(step)
    swipe(60); rest(.6); ok('trackpad flick, hard', now(), 6)
    swipe(14); rest(.6); ok('trackpad flick, soft', now(), 7)
    for d in [-60*.93**i for i in range(25)]: wheel(round(d)); time.sleep(.016)
    time.sleep(.5); swipe(-50) if False else None; rest(); ok('trackpad flick up', now(), 6)
    for key, want in (('PageDown', 7), ('ArrowDown', 8), ('Space', 9), ('Shift+Space', 8), ('ArrowUp', 7), ('PageUp', 6), ('Home', 0), ('End', n-1)): g.keyboard.press(key); rest(); ok('key '+key, now(), want)
    wheel(300); rest(.5); t = g.evaluate("document.getElementById('all').scrollTop"); ok('the list scrolls inside its page', t > 100, True)
    wheel(-300); rest(.6); ok('back at the top of the list, still on it', [now(), g.evaluate("document.getElementById('all').scrollTop")], [n-1, 0]); wheel(-100); rest(); ok('one more notch leaves the list', now(), n-2)
    g.click('#strip a:nth-child(2)'); rest(); ok('bar on the right', now(), 2); g.click('.home, header a:first-child'); rest(); ok('name goes to the top', now(), 0)
    g.click('.minis a:nth-child(6)'); rest(); ok('a picture on the first page', now(), 6)
    g.set_viewport_size({'width': 1280, 'height': 720}); rest(1); ok('resizing stays on the page', now(), 6)
    g.click('header a[href="#all"], header a:nth-child(2)') if False else None
    for i in range(40): wheel([100, -100, 240, -30][i % 4]); time.sleep(.11)
    rest(2); ok('messy scrolling still ends on a whole page', now() >= 0, True)
    g.goto(url+'#race-replay'); g.reload(); rest(3); ok('a link to one project opens on it', now(), 1+g.evaluate("[...document.querySelectorAll('.stage')].findIndex(s=>s.id==='race-replay')"))
    c = b.new_context(viewport={'width': 1440, 'height': 860}, reduced_motion='reduce'); g = c.new_page(); g.goto(url); rest(2); g.mouse.move(900, 400); g.mouse.wheel(0, 100); rest(.4); ok('with reduced motion', g.evaluate(NOW), 1); b.close()
print('ALL GOOD' if not bad else f'{len(bad)} PROBLEMS: {bad}')
