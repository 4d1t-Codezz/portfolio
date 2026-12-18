"""Makes the link-preview picture and the README pictures (site running on port 5195)."""
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport={'width': 1200, 'height': 630}); g.goto('http://localhost:5195/'); time.sleep(2.5); g.add_style_tag(content='header,#strip,.who p,.who ul{display:none!important}.hero{padding:44px 48px 10px!important}.minis a{color:transparent!important}.new,.rest{visibility:hidden}'); time.sleep(.3); g.screenshot(path='site/share.jpg', type='jpeg', quality=88)
    g = b.new_page(viewport={'width': 1440, 'height': 860}); g.goto('http://localhost:5195/'); time.sleep(2)
    for i in ('top', 'voice-guard', 'hoverslam', 'night-shift', 'awtybots'): g.evaluate("i=>document.getElementById(i).scrollIntoView({behavior:'instant'})", i); time.sleep(2); i in ('night-shift', 'voice-guard') and g.wait_for_function('performance.now()/1000 % 20 > 17'); g.screenshot(path=f'docs/{i}.jpg', type='jpeg', quality=82)
    b.close()
