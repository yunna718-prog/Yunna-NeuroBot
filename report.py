# -*- coding: utf-8 -*-
"""Текстовый разбор для Telegram: индивидуальные выводы + подбор программ."""

from analysis import analyze
from questions import BLOCK_ADVICE


def build_report(answers):
    """Возвращает (текст_разбора, detail, top_blocks, res)."""
    res = analyze(answers)
    detail = res["detail"]
    top = res["top"]
    main = res["main"]

    lines = []
    lines.append(f"ОБЩИЙ УРОВЕНЬ ОГРАНИЧЕНИЙ: {res['overall']}%")
    lines.append("")
    lines.append("ГЛАВНОЕ")
    lines.append(main["text"])
    lines.append("")

    if res["findings"]:
        lines.append("ЧТО СКАЗЫВАЮТ ТВОИ ОТВЕТЫ")
        for f in res["findings"]:
            lines.append(f"— {f['text']}")
        lines.append("")

    lines.append("БЛОКИ")
    for name, pct, _v in detail:
        lines.append(f"{name} — {pct}%")
    lines.append("")

    lines.append("ЧТО С ЭТИМ ДЕЛАТЬ")
    lines.append(BLOCK_ADVICE.get(main["block"], ""))
    lines.append("")

    if res["programs"]:
        lines.append("С ЧЕМ МОЖНО РАБОТАТЬ ДАЛЬШЕ")
        for p in res["programs"]:
            head = p["title"]
            if p.get("format"):
                head += f" — {p['format']}"
            if p.get("price"):
                head += f" — {p['price']}"
            lines.append(head)
            lines.append(p["why"])
            if p.get("note"):
                lines.append(p["note"])
            lines.append("")

    lines.append("Это не приговор. Это точка, с которой можно начать.")

    return "\n".join(lines), detail, top, res
