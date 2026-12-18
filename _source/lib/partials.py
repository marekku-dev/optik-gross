CALENDLY = "https://calendly.com/optikgross/beratung"

NAV = [
    ("Über uns", "ueber-uns.html"),
    ("Sehanalyse", "sehanalyse.html"),
    ("Prozess", "prozess.html"),
    ("Produkte", "produkte.html"),
    ("Kontakt", "kontakt.html"),
]


NAV_RU = ["О нас", "Анализ зрения", "Процесс", "Продукты", "Контакты"]


def header(active, logo_svg, lang="de", de_href="index.html", ru_href="index.ru.html"):
    cur = ' aria-current="page"'
    names = NAV_RU if lang == "ru" else [n for n, _ in NAV]
    items = "\n".join(
        f'      <li><a href="{href}"{cur if de == active else ""}>{label}</a></li>'
        for (de, href), label in zip(NAV, names)
    )
    home = "index.ru.html" if lang == "ru" else "index.html"
    btn = "Записаться" if lang == "ru" else "Termin buchen"
    on = ' aria-current="true"'
    switch = (f'<div class="lang" aria-label="Sprache / Язык"><a href="{de_href}" hreflang="de"{on if lang == "de" else ""}>DE</a>'
              f'<a href="{ru_href}" hreflang="ru"{on if lang == "ru" else ""}>RU</a></div>')
    return f"""<header class="site-header">
    <a class="logo" href="{home}" aria-label="Optik Gross">{logo_svg}</a>
    <nav aria-label="Navigation"><ul class="nav">
{items}
    </ul></nav>
    <div class="h-right">{switch}<a class="btn btn-outline" href="termin.html">{btn}</a></div>
  </header>"""


def cta(text, lang="de"):
    title, _, body = text.rpartition("|")
    title = title or ("Запишитесь на удобное время" if lang == "ru" else "Jetzt Wunschtermin vereinbaren")
    text = body
    eb, btn = ("Будем рады проконсультировать", "Записаться") if lang == "ru" else ("Wir beraten Sie gerne.", "Termin buchen")
    return f"""<section class="cta">
  <p class="eyebrow">{eb}</p>
  <h2 class="h1">{title}</h2>
  <p class="body">{text}</p>
  <div class="actions">
    <a class="btn btn-primary" href="termin.html">{btn}</a>
    <a class="btn btn-ghost" href="tel:+4942117315900">0421 17315900</a>
  </div>
</section>"""


def footer(logo_svg, lang="de"):
    if lang == "ru":
        hours = "Пн, Вт, Чт, Пт 9–13 и 14–18 · Ср 9–13 · Сб по записи"
        disc = "* Информация носит общий характер и не заменяет осмотр у офтальмолога. Профилактический осмотр — не реже раза в 2 года, после 65 лет — ежегодно."
        legal = '<a href="#">Выходные данные</a><a href="#">Конфиденциальность</a><a href="#">Доступность</a>'
    else:
        hours = "Mo, Di, Do, Fr 9–13 &amp; 14–18 · Mi 9–13 · Sa n. V."
        disc = "* Die Informationen dienen der allgemeinen Aufklärung und ersetzen keine Untersuchung beim Augenarzt. Vorsorge beim Augenarzt mindestens alle 2 Jahre, ab 65 jährlich."
        legal = '<a href="#">Impressum</a><a href="#">Datenschutz</a><a href="#">Barrierefreiheit</a>'
    return f"""<footer class="site-footer">
  <div class="footer-glass">
    <div class="footer-row">
      <span class="logo">{logo_svg}</span>
      <span>Osterholzer Landstr. 32 · 28327 Bremen</span>
      <span><a href="tel:+4942117315900">0421 17315900</a> · <a href="mailto:info@optik-gross-bremen.de">info@optik-gross-bremen.de</a></span>
      <span>{hours}</span>
    </div>
    <div class="footer-divider"></div>
    <div class="footer-legal">
      <p>{disc}</p>
      <nav aria-label="Legal">{legal}<span>© 2026 Optik Gross</span></nav>
    </div>
  </div>
</footer>"""


def page(title, desc, body_class, body, lang="de"):
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=Poppins:wght@300;400&family=Montserrat:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
<link rel="icon" href="assets/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/icons/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
<link rel="manifest" href="assets/icons/site.webmanifest">
<meta name="theme-color" content="#D3DEEA">
</head>
<body class="{body_class}">
{body}
<script>
/* phone: hide the second header row while scrolling down, show it again on the way up */
(() => {{
  const h = document.querySelector('.site-header'); if (!h) return;
  let last = scrollY;
  addEventListener('scroll', () => {{
    const y = scrollY;
    if (Math.abs(y - last) < 6) return;
    h.classList.toggle('h-compact', y > last && y > 80);
    last = y;
  }}, {{passive: true}});
}})();
</script>
</body>
</html>
"""
