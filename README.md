# Sumol Studio

Explore a Blender-built 330 mL orange soda can in an interactive Three.js viewer that fits in one offline HTML file.

[![License](https://img.shields.io/badge/license-MIT-15803d)](LICENSE)
[![Release](https://img.shields.io/github/v/release/trythinking0/sumol-studio)](https://github.com/trythinking0/sumol-studio/releases)
[![CI status](https://github.com/trythinking0/sumol-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/trythinking0/sumol-studio/actions/workflows/ci.yml)
[![Package downloads](https://img.shields.io/github/downloads/trythinking0/sumol-studio/total?label=package%20downloads)](https://github.com/trythinking0/sumol-studio/releases)

![The interactive can in the light studio, with camera presets below it](docs/viewer.png)

## Features

- Inspect the scored aluminum lid, pierced tab and concave base from four camera presets.
- Adjust 650 water beads and 3,500 mist droplets drawn in two instanced layers.
- Zoom in on the 8K wrap and curved lettering, or switch between light and dark studio settings.
- Share the built HTML file without a server, CDN or runtime downloads.

## Quickstart

Use Node.js 24 and npm. The web build includes precomputed assets, so you can skip Blender.

```sh
git clone https://github.com/trythinking0/sumol-studio.git
cd sumol-studio
npm ci
npm run build
```

Open `dist/index.html` in a recent WebGL 2 browser with gzip DecompressionStream support. To serve it locally instead, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist` and visit [localhost](http://127.0.0.1:8000).

| To | Use |
| --- | --- |
| Orbit or tilt | Drag or press the arrow keys |
| Inspect the lettering | Scroll or pinch to zoom |
| Return to the front | Double-click, press Home or 0, or click Reset |
| Turn the can | Press Play. Dragging pauses rotation. |
| Change speed or condensation | Open the sliders at the upper right |

## Development

Edit the interface in `src/ui.html` and the renderer in `src/viewer.js`. Run `npm run lint` and `npm test` before submitting changes. See [Contributing](CONTRIBUTING.md) for asset generation and visual checks.

## Maintainers

[@trythinking0](https://github.com/trythinking0) · Primary Maintainer

## Contributors & Automated Maintainers

- OpenAI Codex (`@codex`) contributed to the viewer, build tools, tests and documentation. With the GitHub integration enabled, comment `@codex review` on a pull request to request review.
- GitHub Actions runs lint and tests. A human maintainer approves merges and releases. See [Maintainers](MAINTAINERS.md).

## License and artwork

[MIT](LICENSE) covers the project code. The built viewer includes the Three.js license. This is an independent visualization. SUMOL branding and packaging belong to their respective owners and are outside the code license. The back label is an interpretation, and the dimensions are representative. See the [changelog](CHANGELOG.md).
