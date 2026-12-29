# Soda Museum

Explore Blender-built 330 mL Sumol Orange, Coca-Cola and Pepsi cans in an interactive Three.js viewer that fits in one offline HTML file.

[![License](https://img.shields.io/badge/license-MIT-15803d)](LICENSE)
[![Release](https://img.shields.io/github/v/release/trythinking0/soda-museum)](https://github.com/trythinking0/soda-museum/releases)
[![CI status](https://github.com/trythinking0/soda-museum/actions/workflows/ci.yml/badge.svg)](https://github.com/trythinking0/soda-museum/actions/workflows/ci.yml)
[![Package downloads](https://img.shields.io/github/downloads/trythinking0/soda-museum/total?label=package%20downloads)](https://github.com/trythinking0/soda-museum/releases)

![The interactive can in the light studio, with camera presets below it](docs/viewer.png)

## Features

- Switch the can above the viewer while keeping your angle, lighting and condensation settings.
- Inspect the scored aluminum lid, pierced tab and concave base from four camera presets.
- Adjust 650 water beads and 3,500 mist droplets drawn in two instanced layers.
- Inspect 8K ingredient panels, nutrition tables and barcodes. Use Back and pinch or scroll to zoom.
- Share the built HTML file without a server, CDN or runtime downloads.

## Quickstart

[Download the standalone viewer](https://github.com/trythinking0/soda-museum/releases/latest/download/index.html) and open it locally, or build it from source.

Use Node.js 24 and npm. The web build includes precomputed assets, so you can skip Blender.

```sh
git clone https://github.com/trythinking0/soda-museum.git
cd soda-museum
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

## Packaging references

- [Sumol Orange](https://atlanticofoods.ie/cdn/shop/products/11979.jpg?v=1707417825) keeps the English/French front. The [photographed Portuguese/Spanish back](https://www.portugalvineyards.com/103254-home_default/sumol-orange-juice-in-can.jpg) supplied the formula, nutrition per 100 and 330 mL, and barcode. These are different editions.
- [Coca-Cola Portugal](https://www.coca-cola.com/pt/pt/brands/coca-cola) informed the script and wave. The [Portuguese can photograph](https://ireland.apollo.olxcdn.com/v1/files/h8kxadwtvhqp1-PT/image) and [330 mL retail listing](https://www.auchan.pt/pt/bebidas-e-garrafeira/refrigerantes/refrigerantes-colas/refrigerante-com-gas-coca-cola-original-0.33l-%28sdr%29/4014663.html) informed the reconstructed back. [Wordmark source](https://commons.wikimedia.org/wiki/File:Coca-Cola_logo.svg).
- [PepsiCo Ukraine](https://products.pepsico.ua/products/pepsi-cola-033l-zbsleek-1-24-uacp) provided the multi-angle references for the globe, Ukrainian declaration, barcode and side energy mark.

Coca-Cola and Pepsi ingredient lists are translated into English. Packaging varies by market. The models share representative aluminum ends and omit batch-specific stamps. Refer to the physical packaging for dietary information.

## License and artwork

[MIT](LICENSE) covers the project code. The built viewer includes the Three.js license. This is an independent visualization. SUMOL, Coca-Cola and Pepsi branding and packaging belong to their respective owners and are outside the code license. The labels are stylized interpretations, and the dimensions are representative. See the [changelog](CHANGELOG.md).
