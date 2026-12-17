"""Hand-built SVG visualizations (generated at build time)."""

INK, MUTED, BLUE, LINE = "#2E2E2C", "#6E6E69", "#5B6B85", "rgba(91,107,133,.45)"


def _label(x, y, title, sub, anchor="start"):
    s = f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Geist, system-ui, sans-serif" font-size="14" font-weight="500" fill="{INK}">{title}</text>'
    if sub:
        s += f'<text x="{x}" y="{y + 19}" text-anchor="{anchor}" font-family="Geist, system-ui, sans-serif" font-size="13" fill="{MUTED}">{sub}</text>'
    return s


ANGLE = 30          # every leader leaves its point at this angle to the horizontal
COL_L, COL_R = 190, 770   # label columns: left labels end here, right labels start here


def _callout(px, py, side, ys, title, sub):
    """Leader from point (px, py): a 30° segment up/down to the label's row ys,
    then a horizontal shelf to the label column. side: -1 left column, 1 right."""
    import math
    run = abs(ys - py) / math.tan(math.radians(ANGLE))
    bx = px + side * run
    edge = COL_L + 8 if side < 0 else COL_R - 8
    assert (bx - edge) * side <= 0, f"leader for {title} overshoots its column"
    path = f'<path d="M{px} {py} L{bx:.1f} {ys} H{edge}" stroke="{LINE}" fill="none"/>'
    dot = f'<circle cx="{px}" cy="{py}" r="4" fill="#FFFDF8" stroke="{BLUE}" stroke-width="1.5"/>'
    tx = COL_L if side < 0 else COL_R
    return path + dot + _label(tx, ys + 5, title, sub, "end" if side < 0 else "start")


def eye(labels):
    """Side view of an eye with what the analysis looks at."""
    L = labels
    cx, cy, r = 470, 250, 150
    s = [f'<svg viewBox="-20 0 1020 450" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{L["aria"]}">',
         '<defs><linearGradient id="eyeball" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F4F6F8"/><stop offset="1" stop-color="#EEF1F4"/></linearGradient>'
         '<radialGradient id="retina" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#EECCB7"/><stop offset="1" stop-color="#F9E7D7"/></radialGradient></defs>']
    # light ray
    s.append(f'<path d="M{COL_L - 190} {cy} H{cx + 138}" stroke="{BLUE}" stroke-width="1.2" stroke-dasharray="4 5" opacity=".7"/>')
    # muscles
    s.append(f'<path d="M415 {cy - 146} Q520 {cy - 168} 600 {cy - 118}" stroke="#DC9B82" stroke-width="9" fill="none" stroke-linecap="round" opacity=".55"/>')
    s.append(f'<path d="M415 {cy + 146} Q520 {cy + 168} 600 {cy + 118}" stroke="#DC9B82" stroke-width="9" fill="none" stroke-linecap="round" opacity=".55"/>')
    # optic nerve
    s.append(f'<path d="M{cx + 128} {cy + 40} C{cx + 175} {cy + 52} {cx + 215} {cy + 60} {cx + 260} {cy + 64}" stroke="#E7D3BE" stroke-width="26" fill="none" stroke-linecap="round"/>')
    # eyeball
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#eyeball)" stroke="{INK}" stroke-width="1.5"/>')
    # retina arc
    s.append(f'<path d="M{cx + 70} {cy - 124} A142 142 0 0 1 {cx + 70} {cy + 124}" stroke="url(#retina)" stroke-width="10" fill="none" stroke-linecap="round"/>')
    s.append(f'<circle cx="{cx + 138}" cy="{cy}" r="6" fill="#DC9B82"/>')
    # cornea + anterior chamber
    s.append(f'<path d="M{cx - 132} {cy - 72} Q{cx - 205} {cy} {cx - 132} {cy + 72}" fill="#FFFDF8" stroke="{INK}" stroke-width="1.5"/>')
    # iris
    s.append(f'<path d="M{cx - 128} {cy - 66} L{cx - 116} {cy - 26} M{cx - 128} {cy + 66} L{cx - 116} {cy + 26}" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>')
    # lens
    s.append(f'<ellipse cx="{cx - 100}" cy="{cy}" rx="20" ry="56" fill="#E3EBF2" stroke="{INK}" stroke-width="1.3"/>')
    # callouts
    s.append(_label(COL_L, cy + 24, L["ray"][0], L["ray"][1], "end"))
    s.append(_callout(cx + 10, cy - 60, -1, 30, *L["pressure"]))
    s.append(_callout(cx - 126, cy - 60, -1, 112, *L["angle"]))
    s.append(_callout(cx - 164, cy - 34, -1, 194, *L["cornea"]))
    s.append(_callout(cx - 100, cy + 40, -1, 352, *L["lens"]))
    s.append(_callout(560, cy - 150, 1, 40, *L["muscles"]))
    s.append(_callout(cx + 138, cy, 1, 180, *L["macula"]))
    s.append(_callout(cx + 230, cy + 62, 1, 335, *L["nerve"]))
    s.append('</svg>')
    return "".join(s)


def symptoms(sym, causes, links, aria):
    """Symptom (left) -> possible cause (right) map."""
    W, lx2, rx1 = 920, 300, 600
    ys = [44 + i * 64 for i in range(len(sym))]
    yc = [52 + i * 76 for i in range(len(causes))]
    H = max(ys[-1], yc[-1]) + 50
    s = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{aria}">']
    for (a, b, dashed) in links:
        y1, y2 = ys[a], yc[b]
        d = ' stroke-dasharray="4 5"' if dashed else ''
        s.append(f'<path d="M{lx2} {y1} C{lx2 + 150} {y1} {rx1 - 150} {y2} {rx1} {y2}" stroke="{LINE}" stroke-width="1.3" fill="none"{d}/>')
    for i, t in enumerate(sym):
        y = ys[i]
        s.append(f'<rect x="0" y="{y - 22}" width="{lx2}" height="44" rx="22" fill="#FFFFFF" fill-opacity=".75" stroke="rgba(46,46,44,.08)"/>')
        s.append(f'<text x="22" y="{y + 5}" font-family="Geist, system-ui, sans-serif" font-size="15" fill="{INK}">{t}</text>')
        s.append(f'<circle cx="{lx2}" cy="{y}" r="4" fill="#FFFDF8" stroke="{BLUE}" stroke-width="1.5"/>')
    for i, (t, tag, col) in enumerate(causes):
        y = yc[i]
        s.append(f'<rect x="{rx1}" y="{y - 28}" width="{W - rx1}" height="56" rx="16" fill="#FFFDF8" stroke="rgba(46,46,44,.10)"/>')
        s.append(f'<circle cx="{rx1}" cy="{y}" r="4" fill="{BLUE}"/>')
        s.append(f'<text x="{rx1 + 22}" y="{y - 3}" font-family="Poppins, Montserrat, system-ui, sans-serif" font-size="16" fill="{INK}">{t}</text>')
        s.append(f'<text x="{rx1 + 22}" y="{y + 17}" font-family="Geist, system-ui, sans-serif" font-size="12" font-weight="500" letter-spacing=".06em" fill="{col}">{tag}</text>')
    s.append('</svg>')
    return "".join(s)


EYE_DE = dict(
    aria="Schematischer Schnitt durch das Auge mit den Bereichen, die wir untersuchen",
    ray=("Sehschärfe &amp; Brechung", "der Weg des Lichts"),
    cornea=("Hornhaut", "Topografie und Dicke"),
    angle=("Kammerwinkel", "Abfluss des Kammerwassers"),
    lens=("Augenlinse", "Transparenz"),
    pressure=("Augeninnendruck", "Vorsorge"),
    muscles=("Augenmuskeln", "Zusammenspiel beider Augen"),
    macula=("Netzhautmitte", "Amslertest"),
    nerve=("Sehnerv", "bei Auffälligkeiten → Augenarzt"),
)

SYM_DE = dict(
    sym=["Unscharfes Sehen", "Kopfschmerzen nach dem Lesen", "Doppelbilder, unruhiges Sehen",
         "Blendung in der Dämmerung", "Gerade Linien wirken verbogen", "Keine Beschwerden"],
    causes=[("Veränderte Sehstärke", "BASIC", "#5B6B85"),
            ("Zusammenspiel beider Augen", "7 STUFEN SEHANALYSE", "#5B6B85"),
            ("Trübung der Augenlinse", "ALL INCLUSIVE", "#C4826B"),
            ("Veränderung der Netzhautmitte", "ALL INCLUSIVE", "#C4826B"),
            ("Erhöhter Augeninnendruck", "ALL INCLUSIVE", "#C4826B")],
    links=[(0, 0, 0), (0, 2, 0), (1, 0, 0), (1, 1, 0), (2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 1)],
    aria="Welche Ursachen hinter typischen Beschwerden stecken können",
)

EYE_RU = dict(
    aria="Схематичный разрез глаза с зонами, которые мы обследуем",
    ray=("Острота и рефракция", "путь света"),
    cornea=("Роговица", "топография и толщина"),
    angle=("Угол передней камеры", "отток внутриглазной жидкости"),
    lens=("Хрусталик", "прозрачность"),
    pressure=("Внутриглазное давление", "профилактика"),
    muscles=("Глазные мышцы", "согласованная работа глаз"),
    macula=("Центр сетчатки", "тест Амслера"),
    nerve=("Зрительный нерв", "при отклонениях → к врачу"),
)

SYM_RU = dict(
    sym=["Нечёткое зрение", "Головная боль после чтения", "Двоение, «беспокойная» картинка",
         "Слепит в сумерках", "Прямые линии кажутся кривыми", "Жалоб нет"],
    causes=[("Изменилась сила зрения", "BASIC", "#5B6B85"),
            ("Согласованность двух глаз", "7 STUFEN SEHANALYSE", "#5B6B85"),
            ("Помутнение хрусталика", "ALL INCLUSIVE", "#C4826B"),
            ("Изменения в центре сетчатки", "ALL INCLUSIVE", "#C4826B"),
            ("Повышенное глазное давление", "ALL INCLUSIVE", "#C4826B")],
    links=SYM_DE["links"],
    aria="Какие причины могут стоять за типичными жалобами",
)
