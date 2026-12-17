# Optik Gross — website

Static site (DE + RU). Pages are generated from templates in `_build/src/`.

- Edit templates, styles and texts in `_build/src/` (RU strings: `i18n_ru.py`, `i18n_ru_gleit.py`).
- Rebuild: `python3 _build/build.py` (from this folder) — writes all `*.html`, `style.css`, `img/`.
- Preview locally: `python3 -m http.server 8000` → http://localhost:8000
- Deploy: push to GitHub → Netlify publishes automatically (see `netlify.toml`).

Client materials (`materials/`) are kept out of the repository.
