# Portfolio

**[See it live](https://4d1t-codezz.github.io/portfolio/)**

![The opening screen: a name and eleven small projects made of dots](docs/top.jpg)

One cloud of 48,000 dots that rearranges into each project, drawn from that project's own data. Drag the dots and they spring back. Plain HTML, CSS and JS in `site/`, no build step. Every push to `main` updates the live page.

| Hoverslam | The CitizenX | AwtyBots |
|---|---|---|
| ![A rocket landing on a ship](docs/hoverslam.jpg) | ![A globe with story pins](docs/citizenx.jpg) | ![Goldfire, a 2026 robot](docs/awtybots.jpg) |

- **Change text, links or order:** `site/projects.js`. `hide: true` takes a project off the site.
- **Links:** every project needs at least one. An `.mp4` opens in the viewer. `site/try/` holds two small demos made for this site: choosing a reply like IRIS does, and a car that follows the tape you draw.
- **Run it:** `python -m http.server 5195 -d site`, then open http://localhost:5195
- **Remake the dots:** `tools/bake.py` (the header says how). It reads the other project folders, plus `tools/cave.mjs` and `tools/unpack-car.mjs` output for the cave and the F1 car, and `tools/rocket.mjs` for the landing. Bake `name` last, since the opening screen is made of small copies of the others.
- **Check it:** `tools/shots.py` takes screenshots, `tools/check.py` clicks through it and tests every link, and `tools/phone.py` swipes through it like a thumb would. On phones the picture is pinned to the top and the text slides under it.

F1 car model by Tyler_Dave (Sketchfab, CC BY 4.0). Race data from OpenF1. CitizenX map from Natural Earth. Goldfire CAD by AwtyBots, Team 5829. Map data © OpenStreetMap contributors. Font: Archivo (OFL).
