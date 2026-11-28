# -*- coding: utf-8 -*-
import io, os, math
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_HERE, "fonts")

# Montserrat — заголовки, Inter — текст
_HEAD = "Montserrat-SemiBold"
_HEAD_B = "Montserrat-Bold"
_BODY = "Inter-Regular"
_BODY_M = "Inter-Medium"
_REG = _BODY
_BOLD = _HEAD


def _ensure_fonts():
    names = pdfmetrics.getRegisteredFontNames()
    for name, fn in [
        ("Montserrat-SemiBold", "Montserrat-SemiBold.ttf"),
        ("Montserrat-Bold", "Montserrat-Bold.ttf"),
        ("Montserrat-Regular", "Montserrat-Regular.ttf"),
        ("Inter-Regular", "Inter-Regular.ttf"),
        ("Inter-Medium", "Inter-Medium.ttf"),
        ("Inter-SemiBold", "Inter-SemiBold.ttf"),
    ]:
        if name not in names:
            pdfmetrics.registerFont(TTFont(name, os.path.join(_FONTS, fn)))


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


# Палитра — светлая, по цветам сайта Юнны (fifth-adaptive-panther.tilda.ws)
BG      = HexColor("#FAF8F6")   # фон страницы — тёплый светлый
CARD    = HexColor("#FFFFFF")   # карточки
INK     = HexColor("#1F1F1F")   # текст
INK_SOFT= HexColor("#6B6470")   # приглушённый текст
PURP    = HexColor("#8F5C9D")   # фирменный акцент
PURP_LT = HexColor("#C374C3")   # светлый акцент
PURP_BG = HexColor("#F1E7F4")   # подложка акцентная
LINE    = HexColor("#E6E0E4")   # линии и рамки
CREAM   = HexColor("#F2F0ED")   # нейтральная подложка
GREEN   = HexColor("#6E9B72")
RED     = HexColor("#B5645A")


def build_pdf(title, detail, top_blocks, advice_map, username="", res=None):
    """detail: [(block, pct, sum)], top_blocks: [names], res: результат analyze()"""
    _ensure_fonts()
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    W, H = A4
    res = res or {}
    findings = res.get("findings", [])
    programs = res.get("programs", [])
    main = res.get("main", {})
    overall = res.get("overall", 0)

    def page():
        c.setFillColor(BG)
        c.rect(0, 0, W, H, fill=1, stroke=0)

    def footer(n):
        c.setFillColor(INK_SOFT)
        c.setFont(_REG, 8)
        c.drawCentredString(W / 2, 12 * mm, f"Юнна Султанова • нейрогипнолог • {n}")

    def block_title(txt, sub=None):
        c.setFillColor(INK)
        c.setFont(_HEAD_B, 17)
        c.drawString(20 * mm, H - 32 * mm, txt)
        if sub:
            c.setFillColor(INK_SOFT)
            c.setFont(_REG, 10)
            c.drawString(20 * mm, H - 40 * mm, sub)
        c.setStrokeColor(PURP)
        c.setLineWidth(1)
        c.line(20 * mm, H - 46 * mm, W - 20 * mm, H - 46 * mm)

    # ---------- СТРАНИЦА 1: титул + карта влияния ----------
    page()
    c.setFillColor(PURP_LT)
    c.setFont(_HEAD_B, 27)
    c.drawString(20 * mm, H - 48 * mm, title)
    c.setFillColor(INK_SOFT)
    c.setFont(_REG, 11)
    c.drawString(20 * mm, H - 58 * mm, "Персональный разбор • INNERCODE MONEY")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(20 * mm, H - 64 * mm, W - 20 * mm, H - 64 * mm)

    # Общий уровень — крупная плашка
    c.setFillColor(CARD)
    c.setStrokeColor(LINE)
    c.roundRect(20 * mm, H - 92 * mm, W - 40 * mm, 22 * mm, 3 * mm, fill=1, stroke=1)
    c.setFillColor(INK_SOFT)
    c.setFont(_REG, 10)
    c.drawString(26 * mm, H - 78 * mm, "Общий уровень ограничений")
    c.setFillColor(PURP_LT if overall >= 50 else GREEN)
    c.setFont(_BOLD, 22)
    c.drawRightString(W - 26 * mm, H - 80 * mm, f"{overall}%")

    # --- КАРТА ВЛИЯНИЯ (вместо пирамиды) ---
    c.setFillColor(INK)
    c.setFont(_HEAD_B, 13)
    c.drawString(20 * mm, H - 108 * mm, "КАРТА ВЛИЯНИЯ")

    cx, cy = W / 2, H - 158 * mm
    R = 41 * mm
    NODE_W, NODE_H = 43 * mm, 14 * mm
    nodes = []
    for i, (name, pct, _v) in enumerate(detail[:4]):
        ang = math.radians(90 + i * 90)
        nx = cx + R * math.cos(ang)
        ny = cy + R * math.sin(ang) * 0.80
        nodes.append((name, pct, nx, ny))

    # связи от центра
    for name, pct, nx, ny in nodes:
        c.setStrokeColor(LINE)
        c.setLineWidth(1.4)
        c.line(cx, cy, nx, ny)
        c.setFillColor(PURP if name in (top_blocks or []) else LINE)
        c.circle(nx, ny, 1.6 * mm, fill=1, stroke=0)

    # центральный узел — главный блок
    main_block = main.get("block") or (top_blocks or [""])[0]
    c.setFillColor(PURP)
    c.circle(cx, cy, 17 * mm, fill=1, stroke=0)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont(_HEAD, 8.5)
    words = main_block.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if c.stringWidth(t, _BOLD, 8.5) <= 28 * mm:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    for i, ln in enumerate(lines):
        c.drawCentredString(cx, cy + 2 * mm - i * 4.2 * mm, ln)
    c.setFont(_REG, 7)
    c.drawCentredString(cx, cy - 11 * mm, "главный блок")

    # узлы с подписями
    for name, pct, nx, ny in nodes:
        is_main = name == main_block
        c.setFillColor(PURP_BG if is_main else CARD)
        c.setStrokeColor(PURP if is_main else LINE)
        c.setLineWidth(1.2)
        c.roundRect(nx - NODE_W / 2, ny - NODE_H / 2, NODE_W, NODE_H, 2 * mm, fill=1, stroke=1)
        c.setFillColor(INK)
        c.setFont(_HEAD, 8)
        nm = name
        if c.stringWidth(nm, _BOLD, 8) > (NODE_W - 4 * mm):
            while len(nm) > 4 and c.stringWidth(nm + "…", _BOLD, 8) > (NODE_W - 4 * mm):
                nm = nm[:-1]
            nm += "…"
        c.drawCentredString(nx, ny + 1.5 * mm, nm)
        c.setFillColor(INK_SOFT)
        c.setFont(_BODY_M, 7.5)
        c.drawCentredString(nx, ny - 4 * mm, f"{pct}%")

    c.setFillColor(INK_SOFT)
    c.setFont(_REG, 8.5)
    c.drawString(20 * mm, H - 207 * mm, "Центр — твой главный блок. Круги вокруг — что его усиливает.")
    footer(1)
    c.showPage()

    # ---------- СТРАНИЦА 2: что говорят ответы ----------
    page()
    block_title("ЧТО ГОВОРЯТ ТВОИ ОТВЕТЫ", "Разбор по каждому ответу — не общий шаблон")
    y = H - 62 * mm
    if findings:
        for f in findings:
            c.setFillColor(PURP_LT)
            c.circle(22 * mm, y + 1.6 * mm, 1.4 * mm, fill=1, stroke=0)
            c.setFillColor(INK)
            c.setFont(_REG, 10.5)
            for line in _wrap(c, f["text"], W - 50 * mm, 10.5):
                c.drawString(27 * mm, y, line)
                y -= 5.6 * mm
            c.setFillColor(INK_SOFT)
            c.setFont(_REG, 8.5)
            c.drawString(27 * mm, y, f"— {f['block']}")
            y -= 9 * mm
    else:
        c.setFillColor(INK_SOFT)
        c.setFont(_REG, 10.5)
        c.drawString(20 * mm, y, "Твои ответы ровные — явного одного блока не выделяется.")
        y -= 8 * mm
    footer(2)
    c.showPage()

    # ---------- СТРАНИЦА 3: блоки и проценты ----------
    page()
    block_title("ЧЕТЫРЕ БЛОКА", "Доля ограничений по каждому направлению")
    y = H - 64 * mm
    for name, pct, _v in detail:
        c.setFillColor(INK)
        c.setFont(_HEAD, 11)
        c.drawString(20 * mm, y, name)
        c.setFillColor(INK_SOFT)
        c.setFont(_REG, 9.5)
        c.drawRightString(W - 20 * mm, y, f"{pct}%")
        bar_w = W - 40 * mm
        c.setFillColor(PURP_BG)
        c.roundRect(20 * mm, y - 7 * mm, bar_w, 3.4 * mm, 1.7 * mm, fill=1, stroke=0)
        col = RED if pct >= 60 else (PURP_LT if pct >= 30 else GREEN)
        c.setFillColor(col)
        c.roundRect(20 * mm, y - 7 * mm, max(bar_w * pct / 100, 1.5 * mm), 3.4 * mm, 1.7 * mm, fill=1, stroke=0)
        y -= 17 * mm

    y -= 2 * mm
    c.setFillColor(INK)
    c.setFont(_HEAD_B, 13)
    c.drawString(20 * mm, y, "ЧТО ЗА ГЛАВНЫМ БЛОКОМ")
    y -= 10 * mm
    c.setFillColor(INK)
    c.setFont(_REG, 10)
    for line in _wrap(c, advice_map.get(main_block, ""), W - 40 * mm, 10):
        c.drawString(20 * mm, y, line)
        y -= 5.5 * mm
    footer(3)
    c.showPage()

    # ---------- СТРАНИЦА 4: программы ----------
    page()
    block_title("С ЧЕМ МОЖНО РАБОТАТЬ ДАЛЬШЕ", "Форматы под твои ответы")
    y = H - 62 * mm
    if programs:
        for i, p in enumerate(programs, 1):
            why_lines = _wrap(c, p["why"], W - 48 * mm, 9.5)
            note_lines = _wrap(c, p.get("note", ""), W - 48 * mm, 8.5) if p.get("note") else []
            card_h = 16 * mm + len(why_lines) * 4.9 * mm + (len(note_lines) * 4.4 * mm + 1.5 * mm if note_lines else 0) + 5 * mm

            c.setFillColor(CARD)
            c.setStrokeColor(LINE)
            c.roundRect(18 * mm, y - card_h, W - 36 * mm, card_h, 3 * mm, fill=1, stroke=1)

            c.setFillColor(PURP_LT)
            c.setFont(_HEAD, 12.5)
            c.drawString(24 * mm, y - 2 * mm, p["title"])
            meta = p.get("format", "")
            if p.get("price"):
                meta = (meta + " • " if meta else "") + p["price"]
            c.setFillColor(INK_SOFT)
            c.setFont(_REG, 9)
            c.drawString(24 * mm, y - 9 * mm, meta)
            c.setFillColor(INK)
            c.setFont(_REG, 9.5)
            yy = y - 16 * mm
            for line in why_lines:
                c.drawString(24 * mm, yy, line)
                yy -= 4.9 * mm
            if note_lines:
                yy -= 1.5 * mm
                c.setFillColor(PURP_LT)
                c.setFont(_REG, 8.5)
                for line in note_lines:
                    c.drawString(24 * mm, yy, line)
                    yy -= 4.4 * mm
            y -= card_h + 4 * mm
    else:
        c.setFillColor(INK_SOFT)
        c.setFont(_REG, 10.5)
        c.drawString(20 * mm, y, "Здесь появятся программы под твои ответы.")
        y -= 8 * mm

    y -= 2 * mm
    c.setFillColor(INK)
    c.setFont(_HEAD_B, 13)
    c.drawString(20 * mm, y, "КАК УСТРОЕН ГЛАВНЫЙ БЛОК")
    y -= 9 * mm
    steps = [
        "Как устроен главный блок — видно по тому, что он говорит.",
        "Что он защищает — обычно это вас.",
        "Что освобождается, когда запрет снимается.",
        "Что меняется в первую неделю.",
    ]
    for s in steps:
        c.setFillColor(INK)
        c.setFont(_REG, 10)
        for line in _wrap(c, s, W - 40 * mm, 10):
            c.drawString(20 * mm, y, line)
            y -= 5.4 * mm
        y -= 2 * mm
    footer(4)
    c.showPage()

    c.save()
    buf.seek(0)
    return buf
