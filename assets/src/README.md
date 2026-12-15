# Banner source

Regenerates `../banner-dark.svg`, `../banner-light.svg`, `../footer-dark.svg`
and `../footer-light.svg` from scratch — text is rendered to real glyph
outlines (via HarfBuzz + fontTools), so the output needs no installed fonts
to display correctly anywhere, including GitHub's `<picture>` rendering.

```bash
npm install
python3 make_banner.py ..
python3 make_footer.py ..
```

`FONTSOURCE_DIR` defaults to `./node_modules/@fontsource`; set it to point
elsewhere if you installed the font packages another way.

To change what the diagram shows — the automation-tier split, the network
profiles, the palette (pulled from `web/app/globals.css`) — edit the
constants at the top of `make_banner.py` and rerun.
