import io, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_HERE, "fonts")
_REG = "DejaVu"
_BOLD = "DejaVu-Bold"


def _ensure_fonts():
    if _REG not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(_REG, os.path.join(_FONTS, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont(_BOLD, os.path.join(_FONTS, "DejaVuSans-Bold.ttf")))
        from reportlab.pdfbase.pdfmetrics import registerFontFamily
        registerFontFamily(_REG, normal=_REG, bold=_BOLD, italic=_REG, boldItalic=_BOLD)


def _wrap(c, text, max_width, size=9.5, font=_REG):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if c.stringWidth(t, font, size) <= max_width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_pdf(title, detail, top_blocks, advice_map, username=""):
    _ensure_fonts()
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    W, H = A4
    BG = HexColor("#1B1033")
    YEL = HexColor("#F5C542")
    WHT = HexColor("#FFFFFF")
    GRY = HexColor("#B9AECD")
    VIO = HexColor("#3B2566")
    DARK = HexColor("#241542")

    def page():
        c.setFillColor(BG)
        c.rect(0, 0, W, H, fill=1, stroke=0)

    def footer(n):
        c.setFillColor(GRY)
        c.setFont(_REG, 8)
        c.drawCentredString(W / 2, 12 * mm, f"Юнна Султанова • нейрогипнолог • {n}")

    # 1
    page()
    c.setFillColor(YEL)
    c.setFont(_BOLD, 30)
    c.drawString(20 * mm, H - 55 * mm, title)
    c.setFillColor(WHT)
    c.setFont(_REG, 13)
    c.drawString(20 * mm, H - 68 * mm, "Денежные убеждения • INNERCODE MONEY")
    c.setStrokeColor(YEL)
    c.setLineWidth(0.6)
    c.line(20 * mm, H - 74 * mm, W - 20 * mm, H - 74 * mm)
    c.setFillColor(GRY)
    c.setFont(_REG, 11)
    c.drawString(20 * mm, H - 88 * mm, f"Подготовлено для: @{username}" if username else "Персональный разбор")
    y = H - 110 * mm
    for name, pct, _v in detail:
        c.setFillColor(YEL)
        c.setFont(_BOLD, 12)
        c.drawString(20 * mm, y, name)
        c.setFillColor(GRY)
        c.setFont(_REG, 10)
        c.drawRightString(W - 20 * mm, y, f"{pct}%")
        c.setFillColor(VIO)
        c.rect(20 * mm, y - 6 * mm, (W - 40 * mm) * pct / 100, 3 * mm, fill=1, stroke=0)
        c.setFillColor(DARK)
        c.rect(20 * mm + (W - 40 * mm) * pct / 100, y - 6 * mm, (W - 40 * mm) * (1 - pct / 100), 3 * mm, fill=1, stroke=0)
        y -= 16 * mm
    footer(1)
    c.showPage()

    # 2
    page()
    c.setFillColor(YEL)
    c.setFont(_BOLD, 18)
    c.drawString(20 * mm, H - 35 * mm, "ЧТО ЗА ЭТИМ СТОИТ")
    y = H - 55 * mm
    for name, pct, _v in detail:
        c.setFillColor(WHT)
        c.setFont(_BOLD, 12)
        c.drawString(20 * mm, y, f"{name} — {pct}%")
        c.setFillColor(GRY)
        c.setFont(_REG, 9.5)
        for line in _wrap(c, advice_map.get(name, ""), W - 40 * mm):
            y -= 5 * mm
            c.drawString(20 * mm, y, line)
        y -= 9 * mm
    footer(2)
    c.showPage()

    # 3
    page()
    c.setFillColor(YEL)
    c.setFont(_BOLD, 18)
    c.drawString(20 * mm, H - 35 * mm, "ЧТО ДЕЛАТЬ ДАЛЬШЕ")
    y = H - 55 * mm
    steps = [
        "1. Назовите главный блок. Не «исправьте» — назовите.",
        "2. Найдитесь в теле, где он живёт. Обычно это грудь или живот.",
        "3. Скажите вслух то, что он говорит, — как будто это слова другого человека.",
        "4. Спросите: что он защищает? Обычно — вас.",
        "5. Освободите место под желание и дайте ему разрешение.",
    ]
    for s in steps:
        c.setFillColor(GRY)
        c.setFont(_REG, 11)
        for line in _wrap(c, s, W - 40 * mm, 11):
            c.drawString(20 * mm, y, line)
            y -= 6 * mm
        y -= 3 * mm
    footer(3)
    c.showPage()

    # 4
    page()
    c.setFillColor(YEL)
    c.setFont(_BOLD, 18)
    c.drawString(20 * mm, H - 35 * mm, "ТВОЯ ПИРАМИДА")
    levels = [("Пирамида денег", 90), ("Окно возможностей", 70), ("Действие", 50), ("Способность", 30)]
    base_y = H - 60 * mm
    for i, (label, w) in enumerate(levels):
        bw = (W - 40 * mm) * w / 100
        x = (W - bw) / 2
        y = base_y - i * 16 * mm
        c.setFillColor(VIO if i % 2 == 0 else HexColor("#2C1A52"))
        c.rect(x, y, bw, 12 * mm, fill=1, stroke=0)
        c.setFillColor(WHT)
        c.setFont(_BOLD, 10)
        c.drawCentredString(W / 2, y + 4.5 * mm, label)
    c.setFillColor(YEL)
    c.setFont(_BOLD, 14)
    c.drawString(20 * mm, H - 150 * mm, "Следующий шаг")
    c.setFillColor(WHT)
    c.setFont(_REG, 11)
    c.drawString(20 * mm, H - 162 * mm, "Посмотрите разбор на сессии: работаем с главным блоком")
    c.drawString(20 * mm, H - 168 * mm, "напрямую, через погружение в состояние.")
    c.setFillColor(YEL)
    c.setFont(_BOLD, 13)
    c.drawString(20 * mm, 40 * mm, "@Yunna_Sultanova")
    c.setFillColor(GRY)
    c.setFont(_REG, 9)
    c.drawString(20 * mm, 33 * mm, "Нейрогипноз • сила мысли • исполнение желания")
    footer(4)
    c.showPage()

    c.save()
    buf.seek(0)
    return buf
