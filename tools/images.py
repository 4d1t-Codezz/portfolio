"""Shrinks the project pictures to webp. Run: python tools/images.py <folder> [shape names]
The folder holds clones of opto-haptic-ai and awtybots-site, and screenshots of thecitizenx.org named globe-1 to globe-3.png, and one of Cave Swarm named cave-overview.png."""
import sys
from PIL import Image
S = sys.argv[1]; only = sys.argv[2:]; D = 'C:/Users/adity/Developer/'; K = 'C:/Users/adity/Projects/full-send-karting/docs/'
J = {'opto-1': S+'/opto-haptic-ai/img/hero.jpg', 'opto-2': S+'/opto-haptic-ai/img/three-quarter.jpg', 'opto-3': S+'/opto-haptic-ai/img/prototypes.jpg',
 'flood-1': D+'harvey-flood/docs/loop.jpg', 'flood-2': D+'harvey-flood/docs/sandbox.jpg', 'flood-3': D+'harvey-flood/docs/how.jpg',
 'cave-1': S+'/cave-overview.png', 'cave-2': D+'cave-swarm/docs/ride.jpg', 'cave-3': D+'cave-swarm/docs/compare.jpg',
 'voice-1': D+'voice-guard/docs/app-result.png', 'voice-2': D+'voice-guard/docs/eer.png', 'voice-3': D+'voice-guard/docs/phone.png',
 'city-1': D+'night-shift/docs/lights.jpg', 'city-2': D+'night-shift/docs/work.jpg',
 'car-1': D+'lights-out/docs/img/spa.jpg', 'car-2': D+'lights-out/docs/img/race.jpg', 'car-3': D+'lights-out/docs/img/pit.jpg',
 'race-1': D+'race-replay-3d-web/docs/turn5-night.jpg', 'race-2': D+'race-replay-3d-web/docs/onboard.jpg', 'race-3': D+'race-replay-3d-web/docs/grid.jpg',
 'kart-1': K+'screenshot.jpg', 'kart-2': K+'garage.jpg', 'kart-3': K+'editor.jpg',
 'rocket-1': D+'hoverslam/docs/plan.jpg', 'rocket-2': D+'hoverslam/docs/hundred.jpg', 'gold-1': S+'/awtybots-site/assets/images/web/feature.jpg',
 'show-1': D+'ye-live/docs/eyes.jpg', 'show-2': D+'ye-live/docs/drive.jpg', 'show-3': D+'ye-live/docs/club.jpg',
 **{f'globe-{i}': S+f'/globe-{i}.png' for i in (1, 2, 3)}}
for n, f in J.items():
    if only and n.split('-')[0] not in only: continue
    im = Image.open(f).convert('RGB'); a = im.copy(); a.thumbnail((1600, 1600)); a.save(f'site/img/{n}.webp', quality=80)
    w, h = im.size; r = 3/2; cw, ch = (int(h*r), h) if w/h > r else (w, int(w/r)); im.crop(((w-cw)//2, (h-ch)//2, (w+cw)//2, (h+ch)//2)).resize((360, 240), Image.LANCZOS).save(f'site/img/{n}-s.webp', quality=78)
sh = Image.new('RGB', (6*366, (len(J)+5)//6*246))
for i, n in enumerate(J): sh.paste(Image.open(f'site/img/{n}-s.webp'), (i%6*366, i//6*246))
sh.save(S+'/sheet.jpg')
