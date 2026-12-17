// A stand-in for IRIS: rest the pointer (or a finger) on a reply for one second and it is spoken.
const TALK = [
  ['Do you want to eat at home or go out tonight?', 'Let’s go out', 'I’d rather stay home', 'You pick', 'I’m not hungry yet'],
  ['Great. What kind of food sounds good?', 'Something spicy', 'Pizza', 'Somewhere quiet', 'The usual place'],
  ['Should I ask your sister to come too?', 'Yes, call her', 'Not tonight', 'Ask her for Sunday', 'Is she in town?'],
  ['How are you feeling today?', 'Pretty good', 'A bit tired', 'My back hurts', 'Better than yesterday'],
];
const HOLD = 1000, $ = q => document.querySelector(q), grid = $('#grid'), touch = matchMedia('(hover: none)').matches;
$('#how').textContent = touch ? 'For people who know what they want to say but can’t get the words out. Keep your finger on a reply for one second to say it.' : 'For people who know what they want to say but can’t get the words out. Don’t click. Rest the pointer on a reply for one second to say it.';
let at = 0, voice = false, on = null, since = 0, locked = false, timer = 0;

const show = () => { const [q, ...r] = TALK[at]; $('#heard').textContent = q; grid.replaceChildren(...r.map(t => { const b = document.createElement('button'); b.append(t, document.createElement('i')); return b; })); on = null; locked = false; };
const next = () => { clearTimeout(timer); at = (at + 1) % TALK.length; show(); };
const speak = t => { if (!voice || !window.speechSynthesis) return; speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'en-US'; u.rate = .95; speechSynthesis.speak(u); };
const say = b => { if (locked) return; locked = true; let t = b.textContent; b.classList.add('said'); b.style.setProperty('--p', 0); $('#said').textContent = `You said: “${t}”`; speak(t); timer = setTimeout(next, 2400); };
const look = b => { if (b === on) return; on?.style.setProperty('--p', 0); on = b; since = performance.now(); };

grid.addEventListener('pointerover', e => e.pointerType !== 'touch' && look(e.target.closest('button')));
grid.addEventListener('pointerleave', () => look(null));
grid.addEventListener('pointerdown', e => e.pointerType === 'touch' && look(e.target.closest('button')));
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => e.pointerType === 'touch' && look(null));
grid.addEventListener('contextmenu', e => e.preventDefault());
grid.addEventListener('click', e => { if (!e.detail) { const b = e.target.closest('button'); b && say(b); } }); // Enter or Space on the keyboard
$('#next').onclick = () => { next(); $('#said').textContent = ''; };
$('#sound').onclick = e => { voice = !voice; e.target.textContent = voice ? 'Turn the voice off' : 'Turn the voice on'; e.target.setAttribute('aria-pressed', voice); voice ? speak('The voice is on.') : window.speechSynthesis?.cancel(); };
if (!window.speechSynthesis) $('#sound').hidden = true;

const tick = now => { requestAnimationFrame(tick); if (!on || locked || !on.isConnected) return; const p = Math.min(1, (now - since) / HOLD); on.style.setProperty('--p', p); if (p === 1) { const b = on; on = null; say(b); } };
show(); requestAnimationFrame(tick);
