"""Shrinks the project pictures to webp. Run: python tools/images.py <folder holding the opto-haptic-ai clone>"""
import sys
from PIL import Image
S = sys.argv[1]; D = 'C:/Users/adity/Developer/'; K = 'C:/Users/adity/Projects/full-send-karting/docs/'
J = {'opto-1': S+'/opto-haptic-ai/img/hero.jpg', 'opto-2': S+'/opto-haptic-ai/img/three-quarter.jpg', 'opto-3': S+'/opto-haptic-ai/img/prototypes.jpg',
 'flood-1': D+'harvey-flood/docs/loop.jpg', 'flood-2': D+'harvey-flood/docs/sandbox.jpg', 'flood-3': D+'harvey-flood/docs/how.jpg',
 'cave-1': D+'cave-swarm/shots/build-overview.png', 'cave-2': D+'cave-swarm/shots/build-ride.png',
 'car-1': D+'lights-out/docs/img/spa.jpg', 'car-2': D+'lights-out/docs/img/race.jpg', 'car-3': D+'lights-out/docs/img/pit.jpg',
 'race-1': D+'race-replay-3d-web/docs/turn5-night.jpg', 'race-2': D+'race-replay-3d-web/docs/onboard.jpg', 'race-3': D+'race-replay-3d-web/docs/grid.jpg',
 'kart-1': K+'screenshot.jpg', 'kart-2': K+'garage.jpg', 'kart-3': K+'editor.jpg'}
for n, f in J.items():
    im = Image.open(f).convert('RGB'); a = im.copy(); a.thumbnail((1600, 1600)); a.save(f'site/img/{n}.webp', quality=80)
    w, h = im.size; r = 3/2; cw, ch = (int(h*r), h) if w/h > r else (w, int(w/r)); im.crop(((w-cw)//2, (h-ch)//2, (w+cw)//2, (h+ch)//2)).resize((360, 240), Image.LANCZOS).save(f'site/img/{n}-s.webp', quality=78)
sh = Image.new('RGB', (6*366, 3*246))
for i, n in enumerate(J): sh.paste(Image.open(f'site/img/{n}-s.webp'), (i%6*366, i//6*246))
sh.save(S+'/sheet.jpg')
