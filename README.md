# Optik Gross — website

Static site, German and Russian. Hosted on Netlify, deployed on every push to `main`.

## Structure

```
index.html, *.html     German pages (generated)
ru/*.html              Russian pages (generated)
assets/css/            style.css (generated from _source/css)
assets/img/            images
assets/icons/          favicon, app icons, web manifest
_source/               everything you edit
  build.py             builds the pages
  templates/           page templates (*.tpl.html) and shared blocks (parts/)
  i18n/                Russian strings
  lib/                 header, footer, page shell; generated diagrams
  css/style.css        styles
  svg/                 inline SVGs: logo, diagrams (*_ru = Russian versions)
  img/, icons/         image and icon sources (copied to assets/)
  tools/               scripts used to render the mesh backgrounds
netlify.toml           hosting settings
```

## Workflow

1. Edit files in `_source/`.
2. Rebuild: `python3 _source/build.py` (from this folder).
3. Preview: `python3 -m http.server 8000` → http://localhost:8000
4. Commit and push — Netlify publishes automatically.

Client materials live outside the repository (`materials/` is ignored).
