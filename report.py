# -*- coding: utf-8 -*-
"""Текстовый разбор для Telegram: индивидуальные выводы + пирамида дохода + глубокий разбор."""

from analysis import analyze
from questions import BLOCK_ADVICE
import deep as deep_mod


def build_report(answers):
    """Возвращает (текст_разбора, detail, top_blocks, res)."""
    res = analyze(answers)
    detail = res["detail"]
    top = res["top"]
    main = res["main"]

    d = deep_mod.build_deep(answers, detail, top, res["overall"])
    res["deep"] = d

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

    # --- пирамида дохода ---
    lines.append("ПИРАМИДА ДОХОДА")
    lines.append(f"Уровень: {d['income_level_name']}")
    lines.append(d["income_level_text"])
    lines.append("")

    # --- глубокий разбор ---
    lines.append("ГЛУБОКИЙ РАЗБОР")
    lines.append(f"Схема {d['schema_code']} — {d['schema_title']}")
    lines.append(d["schema_text"])
    lines.append("")

    lines.append("ГИПОТЕЗА")
    lines.append(d["hypothesis"])
    lines.append("")

    lines.append("ЧТО РАБОТАЕТ В ПОДСОЗНАНИИ")
    lines.append(d["subconscious"])
    lines.append("")

    lines.append("ОТКУДА ЭТО")
    lines.append(d["origin"])
    lines.append("")

    lines.append("РАСШИРЕНИЕ И ЗАЩИТА")
    lines.append(d["expansion"])
    lines.append("")

    lines.append("СИМВОЛИКА")
    lines.append(d["symbolism"])
    lines.append("")

    lines.append("СОПРОТИВЛЕНИЕ")
    lines.append(d["resistance"])
    lines.append("")

    if d["manifestations"]:
        lines.append("ЧТО УЖЕ РАБОТАЕТ")
        for m in d["manifestations"]:
            lines.append(f"— {m}")
        lines.append("")

    if d["hits"]:
        lines.append("ЧТО ПРОЗВУЧАЛО В СВОБОДНЫХ ОТВЕТАХ")
        for h in d["hits"][:6]:
            lines.append(f"— «{h['word']}» → {h['block']}")
        lines.append("")

    if d["therapy_questions"]:
        lines.append("ВОПРОСЫ ДЛЯ РАБОТЫ НА СЕССИЯХ")
        for tq in d["therapy_questions"]:
            lines.append(f"· {tq['block']}")
            for q in tq["questions"]:
                lines.append(f"   — {q}")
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
