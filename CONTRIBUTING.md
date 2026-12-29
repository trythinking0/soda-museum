# Contributing to Citrus Orbit

## Report an issue

Check for an existing report first. Use the bug template for repeatable problems and the feature template for proposals. For rendering issues include the browser version, GPU if known, viewport size, camera, lighting mode and the shortest reproduction you can provide. Remove private details from screenshots.

## Develop locally

Fork the repository and clone your fork. With Node.js 24 and npm installed, run the following in the project root.

```sh
git switch -c fix/camera-reset
npm ci
npm run build
npm run format
npm run lint
npm test
```

Open `dist/index.html` directly. Rebuild after edits. Tests rebuild the viewer, check the script syntax and control markup, verify the embedded files and inspect geometry and instance buffers. They do not measure GPU performance.

For visual changes, check narrow and wide layouts offline. Try all four angles, zoom, drag during playback, reset, change themes and slide condensation from 0 to 100%. Check the browser console. Include before and after images and the device used.

## Regenerate the assets (optional)

The standard web build reads `assets/print.png` and `assets/model.bin`. To change them, use Blender 5.2 with its bundled Python, plus Python 3 and Pillow for the illustration. Set `SUMOL_FONT` to a local, licensed bold TrueType font. The default is Arial Bold on macOS. Other fonts change the outlines.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install Pillow
.venv/bin/python tools/art.py
blender --background --factory-startup --python-exit-code 1 --python tools/can.py -- save
blender --background --factory-startup --python-exit-code 1 --python tools/export.py
npm test
```

These steps overwrite both exported assets and create `dist/Sumol Orange.blend`. The exporter converts Blender Z-up coordinates to Y-up millimeters. The gzip payload starts with a little-endian 32-bit padded JSON length, then the JSON manifest and typed array data. Offsets are relative to the data section. Keep exporter and decoder changes together.

## Submit a pull request

Commit only the sources and intentional asset changes. Push your branch to your fork, open a pull request against main and link the issue. Describe the user-visible change, tests run and any remaining limitations. Include setup steps for new dependencies. After the integration is enabled, comment `@codex review` to request feedback. Resolve the review with the primary maintainer.

## Coca-Cola and Pepsi variants

After building the base scene, run the following from the root to regenerate the two wraps, pack both Blender projects and refresh the viewer.

```sh
.venv/bin/python -m pip install resvg-py qrcode
.venv/bin/python tools/colas.py
blender --background --factory-startup --python-exit-code 1 --python tools/variants.py
npm test
```

Use PEPSI_FONT and PEPSI_BOLD to supply regular and bold TrueType fonts with Cyrillic support for the Pepsi and Sumol panels. Use COLA_BOLD and COLA_NARROW for Coca-Cola. The web viewer shares the Blender geometry across all three cans and hides the Sumol-specific front lettering for the colas.
