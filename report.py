from questions import BLOCKS, BLOCK_ADVICE, SCALE_LABELS


def build_report(answers):
    """answers: список dict {'i': int, 'w': int, 'text': str}
    Возвращает (текст_разбора, [(блок, процент, баллы), ...], топ2_блока)"""
    sums = {b[0]: 0 for b in BLOCKS}
    for a in answers:
        idx = a["i"]
        block = BLOCKS[idx // 4][0]
        sums[block] += a["w"]

    max_per_block = 12  # 4 вопроса * макс. вес 3
    total = sum(sums.values())
    max_total = len(answers) * 3 or 1

    lines = []
    detail = []
    for name, _text in BLOCKS:
        val = sums[name]
        pct = round(val / max_per_block * 100)
        detail.append((name, pct, val))
        bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
        lines.append(f"{name}\n{bar} {pct}%")

    overall = round(total / max_total * 100)
    top = sorted(detail, key=lambda x: -x[2])[:2]

    head = "ТВОЙ РАЗБОР\n"
    head += f"Общий уровень ограничений: {overall}%\n\n"
    body = "\n\n".join(lines)
    tail = "\n\nГЛАВНОЕ:\n"
    for i, (name, pct, _v) in enumerate(top, 1):
        tail += f"{i}. {name} — {pct}%\n"
    advice = ""
    for name, _p, _v in top:
        advice += f"\n• {name}: {BLOCK_ADVICE[name]}\n"

    text = head + body + tail + advice + "\nЭто не приговор — это точка, с которой можно работать."
    return text, detail, [t[0] for t in top]
