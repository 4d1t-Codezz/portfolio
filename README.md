# Portfolio

**[See it live](https://4d1t-codezz.github.io/portfolio/)**

![The opening screen: a name and fourteen small projects made of dots](docs/top.jpg)

One cloud of dots, 120,000 to 240,000 of them, that rearranges into each project, drawn from that project's own data. One turn of the mouse wheel or one swipe moves one full page. Drag a picture to turn it. Plain HTML, CSS and JS in `site/`, no build step. Every push to `main` updates the live page.

| Voice Guard | Hoverslam | Night Shift | AwtyBots |
|---|---|---|---|
| ![Two voice clips drawn as sound, a real one in front of an AI one](docs/voice-guard.jpg) | ![A rocket landing on a ship](docs/hoverslam.jpg) | ![A city at night, one building per file](docs/night-shift.jpg) | ![Goldfire, a 2026 robot](docs/awtybots.jpg) |

- **Change text, links or order:** `site/projects.js`. `hide: true` takes a project off the site.
- **Colors and titles:** each project has a `color` and its own title typeface, `site/fonts/t-<id>.woff2`, which holds only the letters in that title. Rename a project and you need a new one, or delete it to fall back to the main font.
- **Links:** every project needs at least one. An `.mp4` opens in the viewer. `site/try/` holds two small demos made for this site: choosing a reply like IRIS does, and a car that follows the tape you draw.
- **Run it:** `python -m http.server 5195 -d site`, then open http://localhost:5195
- **Remake the dots:** `tools/bake.py` (the header says how). It reads the other project folders, plus `tools/cave.mjs` and `tools/unpack-car.mjs` output for the cave and the F1 car, `tools/rocket.mjs` for the landing and `tools/city.mjs` for the night city. Bake `name` last, since the opening screen is made of small copies of the others.
- **Check it:** `tools/shots.py` takes screenshots, `tools/check.py` clicks through it and tests every link, `tools/pages.py` checks that scrolling always lands on a whole page, and `tools/phone.py` swipes through it like a thumb would. A window too small to fit a project on one screen scrolls normally. On phones the picture is pinned to the top and the text slides under it.

F1 car model by Tyler_Dave (Sketchfab, CC BY 4.0). Race data from OpenF1. CitizenX map from Natural Earth. Goldfire CAD by AwtyBots, Team 5829. Map data © OpenStreetMap contributors. Fonts: Big Shoulders, Familjen Grotesk and one for each title, all listed in `site/fonts/LICENSE.txt` (OFL).
