# Portfolio

One cloud of 48,000 dots that rearranges into each project, drawn from that project's own data. Plain HTML, CSS and JS in `site/`, no build step.

- **Change text, links or order:** `site/projects.js`. `hide: true` takes a project off the site.
- **Run it:** `python -m http.server 5195 -d site`, then open http://localhost:5195
- **Remake the dots:** `tools/bake.py` (the header says how). It reads the other project folders, plus `tools/cave.mjs` and `tools/unpack-car.mjs` output for the cave and the F1 car.
- **Check it:** `tools/shots.py` takes screenshots, `tools/check.py` clicks through it and tests every link.

F1 car model by Tyler_Dave (Sketchfab, CC BY 4.0). Race data from OpenF1. Map data © OpenStreetMap contributors. Font: Archivo (OFL).
