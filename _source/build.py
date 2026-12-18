"""Build the Optik Gross static site.

Run from the project root:  python3 _source/build.py

Sources (_source/)                    Output (project root)
  templates/*.tpl.html   pages          *.html            German pages
  templates/parts/       shared blocks  ru/*.html         Russian pages
  i18n/                  RU strings     assets/css/       style.css
  lib/                   header/footer, assets/img/       images
                         diagrams       assets/icons/     favicon & app icons
  css/style.css          styles
  svg/                   inline SVGs (logo, Figma diagrams; *_ru = Russian)
  img/                   raster images
  icons/                 favicon sources
  tools/                 scripts used to render the mesh backgrounds
"""
import re, sys, shutil, pathlib

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
TPL = SRC / 'templates'
for d in ('lib', 'i18n'):
    sys.path.insert(0, str(SRC / d))
from partials import header, cta, footer, page, CALENDLY  # noqa: E402
import viz  # noqa: E402
import i18n_ru, i18n_ru_gleit  # noqa: E402
TR = {**i18n_ru.T, **i18n_ru_gleit.T}

SVG = {p.stem: re.sub(r'<metadata>.*?</metadata>', '', p.read_text(), flags=re.S)
       for p in (SRC / 'svg').glob('*.svg')}
GEN = {
    'eye': lambda: viz.eye(viz.EYE_DE),
    'symptoms': lambda: viz.symptoms(**viz.SYM_DE),
    'eye_ru': lambda: viz.eye(viz.EYE_RU),
    'symptoms_ru': lambda: viz.symptoms(**viz.SYM_RU),
}
# internal names: German page -> Russian twin (written to ru/<same name>)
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
     'Sieben kurze Fragen: Welche Sehanalyse passt zu Ihnen?', '', 'page'),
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
KEEP = ('Basic', 'All Inclusive', 'Optik Gross', 'Low Vision', 'Etnia Barcelona', 'Flair', 'JOOP!')


def tr_text(t, fname):
    def node(m):
        raw = m.group(1); key = raw.strip()
        if not key or '{{' in key or not re.search(r'[A-Za-zÄÖÜäöüß]', key):
            return m.group(0)
        if key in TR:
            return '>' + raw.replace(key, TR[key]) + '<'
        if re.search(r'[a-zäöüß]{3,}', key) and key not in KEEP and not re.search(r'[А-Яа-яЁё]|=>|\(\)|@|\d{5}', key):
            MISSING.setdefault(fname, []).append(key)
        return m.group(0)
    t = re.sub(r'>([^<>]+)<', node, t)
    t = re.sub(r'(aria-label|placeholder)="([^"]+)"', lambda m: f'{m.group(1)}="{TR.get(m.group(2), m.group(2))}"', t)
    t = re.sub(r'\{\{cta:([^}]+)\}\}', lambda m: '{{cta:' + TR.get(m.group(1), m.group(1)) + '}}', t)
    for a, b2 in i18n_ru.SCRIPT.items():
        t = t.replace(a, b2)
    return t


def part(name):
    return (TPL / 'parts' / f'{name}.html')


def load_part(name):
    html = part(name).read_text()
    if name.startswith('lanes'):            # process table + its vertical phone version
        body = html.rstrip()
        assert body.endswith('</div>')
        html = body[:-6] + viz.lanes_mobile(html) + '</div>\n'   # inside the .lanes plaque
    return html


def render(name, active, fname):
    lang = 'ru' if fname.endswith('.ru.html') else 'de'
    de_f = next((d for d, r in RU.items() if r == fname), fname)
    ru_f = RU.get(de_f, 'index.ru.html')
    gen_ru = lang == 'ru' and not (TPL / f'{name}.tpl.html').exists()
    t = (TPL / f'{name.replace(".ru", "") if gen_ru else name}.tpl.html').read_text()
    if gen_ru:
        t = re.sub(r'\{\{part:([\w-]+)\}\}', lambda m: '{{part:%s.ru}}' % m.group(1) if part(m.group(1) + '.ru').exists() else m.group(0), t)
        t = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: '{{svg:%s_ru}}' % m.group(1) if m.group(1) + '_ru' in SVG else m.group(0), t)
        t = re.sub(r'\{\{gen:(eye|symptoms)\}\}', r'{{gen:\1_ru}}', t)
    for _ in range(3):  # parts may include parts
        t = re.sub(r'\{\{part:([\w.-]+)\}\}', lambda m: load_part(m.group(1)), t)
    if gen_ru:
        t = tr_text(t, fname)
    t = t.replace('{{calendly}}', CALENDLY)
    t = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: uniq(SVG[m.group(1)]), t)
    t = re.sub(r'\{\{gen:(\w+)\}\}', lambda m: uniq(GEN[m.group(1)]()), t)
    t = re.sub(r'\{\{header(?::[^}]*)?\}\}', lambda m: header(active, uniq(SVG['logo']), lang, ('@@DE@@' if lang == 'ru' else '') + de_f, ru_f), t)
    t = re.sub(r'\{\{cta:([^}]+)\}\}', lambda m: cta(m.group(1), lang), t)
    t = t.replace('{{footer}}', footer(uniq(SVG['logo']), lang))
    if lang == 'ru':
        for de, ru in RU.items():
            t = re.sub(r'href="%s([#?"])' % re.escape(de), r'href="%s\1' % ru, t)
    return t


NBSP = '\u00a0'
RU_SHORT = r'(?:[А-Яа-яЁё]{1,2}|для|без|над|под|при|про|обо|изо|ото|что|как|или|из-за|из-под)'
DE_SHORT = (r'(?:ab|als|am|an|auf|aus|bei|bis|das|dem|den|der|des|die|ein|eine|einen|einer|im|in|ins|mit|nach|ob|oder|ohne|um|und|von|vom|vor|wie|zu|zum|zur|für|über|unter|bei|beim|je|ist|es|sie|wir|so)')


def typo_text(s, lang):
    """Non-breaking spaces: no hanging short words, dashes, numbers with units."""
    word = RU_SHORT if lang == 'ru' else DE_SHORT
    pat = re.compile(r'(?<![\w\u00a0\-])(%s) (?=\S)' % word, re.I)
    for _ in range(2):                                    # "и в", "in der"
        s = pat.sub(lambda m: m.group(1) + NBSP, s)
    s = re.sub(r' ([—–]) ', NBSP + r'\1 ', s)              # dash never starts a line
    s = re.sub(r'(\d) (?=[%€]|[A-Za-zА-Яа-яÄÖÜäöüß])', r'\1' + NBSP, s)  # 39 €, 24 Monate
    s = re.sub(r' (ли|же|бы|ж|б)(?=[\s.,!?;:)])', NBSP + r'\1', s) if lang == 'ru' else s
    return s


def typo(html, lang):
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', html, flags=re.S | re.I)
    return ''.join(p if p.startswith('<') else typo_text(p, lang) for p in parts)


def place(html, lang):
    """Point links and assets at the folder layout: DE in root, RU in ru/."""
    html = re.sub(r'((?:src|href)="|url\()img/', r'\1assets/img/', html)
    if lang == 'de':
        return re.sub(r'href="([\w-]+)\.ru\.html', r'href="ru/\1.html', html)
    html = html.replace('href="@@DE@@', 'href="../')                          # language switch to German
    html = re.sub(r'href="([\w-]+)\.ru\.html', r'href="\1.html', html)       # Russian pages, same folder
    return re.sub(r'((?:src|href)="|url\()assets/', r'\1../assets/', html)


for f, tpl, title, desc, active, cls in list(PAGES):
    if f in i18n_ru.PAGES:
        PAGES.append((RU[f], tpl + '.ru', i18n_ru.PAGES[f][0], desc, active, cls))

for d in ('ru', 'assets/css', 'assets/img', 'assets/icons'):
    (OUT / d).mkdir(parents=True, exist_ok=True)
count = 0
for f, tpl, title, desc, active, cls in PAGES:
    if not (TPL / f'{tpl.replace(".ru", "")}.tpl.html').exists():
        print('skip', f)
        continue
    lang = 'ru' if f.endswith('.ru.html') else 'de'
    html = typo(place(page(title, desc, cls, render(tpl, active, f), lang), lang), lang)
    (OUT / ('ru/' + f.replace('.ru.html', '.html') if lang == 'ru' else f)).write_text(html)
    count += 1
css = (SRC / 'css' / 'style.css').read_text()
(OUT / 'assets/css/style.css').write_text(re.sub(r'url\((?:\.\./)?img/', 'url(../img/', css))
for p in (SRC / 'img').iterdir():
    shutil.copy(p, OUT / 'assets/img' / p.name)
for p in (SRC / 'icons').iterdir():
    shutil.copy(p, OUT / 'assets/icons' / p.name)
for f, keys in MISSING.items():
    print('untranslated in', f, ':', keys)
print('ok', count, 'pages')
