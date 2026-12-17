"""Build the Optik Gross static pages.

Usage (from the optik folder):  python3 _build/build.py
Edit templates in _build/src/*.tpl.html, shared blocks in _build/src/parts/,
styles in _build/src/style.css.
"""
import re, sys, shutil, pathlib

R = pathlib.Path(__file__).parent
sys.path.insert(0, str(R / 'src'))
from partials import header, cta, footer, page, CALENDLY  # noqa: E402
import viz  # noqa: E402
import i18n_ru, i18n_ru_gleit  # noqa: E402
TR = {**i18n_ru.T, **i18n_ru_gleit.T}

OUT = R.parent
SVG = {p.stem: re.sub(r'<metadata>.*?</metadata>', '', p.read_text(), flags=re.S)
       for p in (R / 'img').glob('*.svg')}
GEN = {
    'eye': lambda: viz.eye(viz.EYE_DE),
    'symptoms': lambda: viz.symptoms(**viz.SYM_DE),
    'eye_ru': lambda: viz.eye(viz.EYE_RU),
    'symptoms_ru': lambda: viz.symptoms(**viz.SYM_RU),
}
# pages with a Russian twin: de file -> ru file
RU = {'index.html': 'index.ru.html', **{p: p.replace('.html', '.ru.html') for p in i18n_ru.PAGES}}

# file, template, <title>, meta description, active nav item, body class
PAGES = [
    ('index.html', 'index', 'Optik Gross – Augenoptik & Optometrie in Bremen',
     'Augenoptik und Optometrie in Bremen: ausführliche Sehanalyse, Gleitsichtbrillen und Vorsorge – mit Zeit und ohne Druck.', '', 'home'),
    ('ueber-uns.html', 'ueber-uns', 'Über uns | Optik Gross Bremen',
     'Optik Gross in Bremen: Augenoptikermeisterin und Optometristin Vera Gross und ihr ganzheitlicher Blick auf das Sehen.', 'Über uns', 'page'),
    ('sehanalyse.html', 'sehanalyse', 'Unsere Sehanalyse & Pakete | Optik Gross Bremen',
     'Basic, 7 Stufen Sehanalyse oder All Inclusive: Welche Untersuchung zu Ihnen passt – transparent erklärt.', 'Sehanalyse', 'page'),
    ('prozess.html', 'prozess', 'So entsteht Ihre Brille | Optik Gross Bremen',
     'Sieben Schritte von der Anamnese bis zur Anpassung – und unser Service danach.', 'Prozess', 'page'),
    ('produkte.html', 'produkte', 'Unsere Produkte | Optik Gross Bremen',
     'Gleitsichtbrillen, Einstärken-, Bildschirm- und Sonnenbrillen, Low Vision und unser Service-Abo.', 'Produkte', 'page'),
    ('gleitsichtglaeser.html', 'gleitsichtglaeser', 'Gleitsichtgläser – wie sie funktionieren | Optik Gross Bremen',
     'Wie Gleitsichtgläser funktionieren, warum Standardgläser oft nicht passen und wie wir Ihr Glas individuell anpassen.', 'Produkte', 'lenses'),
    ('einstaerkenbrillen.html', 'einstaerkenbrillen', 'Einstärkenbrillen | Optik Gross Bremen',
     'Fern- und Lesebrillen, präzise auf Ihre Werte abgestimmt.', 'Produkte', 'page'),
    ('bildschirmarbeitsplatzbrillen.html', 'bildschirm', 'Bildschirmarbeitsplatzbrillen | Optik Gross Bremen',
     'Entspannt sehen am Bildschirm: Office-Gläser für Entfernungen bis etwa vier Meter.', 'Produkte', 'page'),
    ('sonnenbrillen.html', 'sonnenbrillen', 'Sonnenbrillen | Optik Gross Bremen',
     'Sonnenbrillen mit und ohne Sehstärke: Schutz vor UV, Blendung und für mehr Kontrast.', 'Produkte', 'page'),
    ('low-vision.html', 'low-vision', 'Low Vision – vergrößernde Sehhilfen | Optik Gross Bremen',
     'Wenn die Brille nicht mehr ausreicht: Lupen, Lupenbrillen, elektronische Hilfen und Kantenfilter.', 'Produkte', 'page'),
    ('kontakt.html', 'kontakt', 'Kontakt & Anfahrt | Optik Gross Bremen',
     'Optik Gross, Osterholzer Landstraße 32, 28327 Bremen – Öffnungszeiten, Anfahrt und Kontakt.', 'Kontakt', 'page'),
    ('termin.html', 'termin', 'Termin buchen | Optik Gross Bremen',
     'Termin bei Optik Gross anfragen – ohne Registrierung.', '', 'page'),
    ('index.ru.html', 'index.ru', 'Optik Gross — оптика и оптометрия в Бремене (RU, черновик)',
     'Русская версия главной для согласования.', '', 'home'),
    ('anamnese.html', 'anamnese', 'Vorbereitung auf Ihre Sehanalyse | Optik Gross Bremen',
     'Kurze Vorbereitung auf Ihren Termin: Was trifft auf Sie zu?', '', 'page'),
]

n = [0]


def uniq(s):
    """Make ids inside an inlined SVG unique."""
    n[0] += 1
    k = f'_{n[0]}'
    for i in set(re.findall(r'id="([^"]+)"', s)):
        s = s.replace(f'id="{i}"', f'id="{i}{k}"').replace(f'url(#{i})', f'url(#{i}{k})')
    return s


MISSING = {}


def tr_text(t, fname):
    def node(m):
        raw = m.group(1); key = raw.strip()
        if not key or '{{' in key or not re.search(r'[A-Za-zÄÖÜäöüß]', key):
            return m.group(0)
        if key in TR:
            return '>' + raw.replace(key, TR[key]) + '<'
        if re.search(r'[a-zäöüß]{3,}', key) and key not in ('Basic', 'All Inclusive', 'Optik Gross', 'Low Vision', 'Etnia Barcelona', 'Flair', 'JOOP!'):
            MISSING.setdefault(fname, []).append(key)
        return m.group(0)
    t = re.sub(r'>([^<>]+)<', node, t)
    t = re.sub(r'(aria-label|placeholder)="([^"]+)"', lambda m: f'{m.group(1)}="{TR.get(m.group(2), m.group(2))}"', t)
    t = re.sub(r'\{\{cta:([^}]+)\}\}', lambda m: '{{cta:' + TR.get(m.group(1), m.group(1)) + '}}', t)
    for a, b2 in i18n_ru.SCRIPT.items():
        t = t.replace(a, b2)
    return t


def render(name, active, fname):
    lang = 'ru' if fname.endswith('.ru.html') else 'de'
    de_f = next((d for d, r in RU.items() if r == fname), fname)
    ru_f = RU.get(de_f, 'index.ru.html')
    gen_ru = fname.endswith('.ru.html') and not (R / 'src' / f'{name}.tpl.html').exists()
    t = (R / 'src' / f'{name.replace(".ru", "") if gen_ru else name}.tpl.html').read_text()
    if gen_ru:
        t = re.sub(r'\{\{part:([\w-]+)\}\}', lambda m: '{{part:%s.ru}}' % m.group(1) if (R / 'src' / 'parts' / f'{m.group(1)}.ru.html').exists() else m.group(0), t)
        t = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: '{{svg:%s_ru}}' % m.group(1) if m.group(1) + '_ru' in SVG else m.group(0), t)
        t = re.sub(r'\{\{gen:(eye|symptoms)\}\}', r'{{gen:\1_ru}}', t)
    for _ in range(3):  # parts may include parts
        t = re.sub(r'\{\{part:([\w.-]+)\}\}', lambda m: (R / 'src' / 'parts' / f'{m.group(1)}.html').read_text(), t)
    if gen_ru:
        t = tr_text(t, fname)
    t = t.replace('{{calendly}}', CALENDLY)
    t = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: uniq(SVG[m.group(1)]), t)
    t = re.sub(r'\{\{gen:(\w+)\}\}', lambda m: uniq(GEN[m.group(1)]()), t)
    t = re.sub(r'\{\{header(?::[^}]*)?\}\}', lambda m: header(active, uniq(SVG['logo']), lang, de_f, ru_f), t)
    t = re.sub(r'\{\{cta:([^}]+)\}\}', lambda m: cta(m.group(1), lang), t)
    t = t.replace('{{footer}}', footer(uniq(SVG['logo']), lang))
    if lang == 'ru':
        for de, ru in RU.items():
            t = re.sub(r'href="%s([#?"])' % re.escape(de), r'href="%s\1' % ru, t)
    return t


for f, tpl, title, desc, active, cls in list(PAGES):
    if f in i18n_ru.PAGES:
        PAGES.append((RU[f], tpl + '.ru', i18n_ru.PAGES[f][0], desc, active, cls))

(OUT / 'img').mkdir(exist_ok=True)
for f, tpl, title, desc, active, cls in PAGES:
    if not (R / 'src' / f'{tpl.replace(".ru", "")}.tpl.html').exists():
        print('skip', f)
        continue
    (OUT / f).write_text(page(title, desc, cls, render(tpl, active, f), 'ru' if f.endswith('.ru.html') else 'de'))
(OUT / 'style.css').write_text((R / 'src' / 'style.css').read_text())
for p in [*(R / 'img').glob('*.jpg'), *(R / 'img').glob('*.webp'), *(R / 'img').glob('grain.png')]:
    shutil.copy(p, OUT / 'img' / p.name)
for f, keys in MISSING.items():
    print('untranslated in', f, ':', keys)
print('ok', len(list(OUT.glob('*.html'))), 'pages')
