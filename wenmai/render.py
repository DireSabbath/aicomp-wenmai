"""把摘要画成一份离线 HTML。图里没有弹幕原文。"""

from __future__ import annotations

import html
import json
from pathlib import Path

from wenmai.starfield import section_html as starfield_section, write_views

DIM_COLOR = {
    "作品评价": "#9c2b1e",
    "知识认知": "#2457a6",
    "情感认同": "#a15c07",
    "审美鉴赏": "#2f6f62",
    "传播思辨": "#5c3d7a",
    "传承意向": "#8a4b2f",
}


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _num(value) -> str:
    if isinstance(value, float):
        return f"{value:,.3f}"
    return f"{int(value):,}"


def _pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def _fmt(value, places: int | None = None) -> str:
    if places is not None and isinstance(value, float):
        return f"{value:.{places}f}"
    return _num(value)


def _hbar(
    rows: list[tuple[str, float, str]],
    width: int = 860,
    label_w: int = 132,
    value_w: int = 88,
    suffix: str = "",
    places: int | None = None,
    title: str = "条形图",
    bind: bool = True,
    row_cap: float = 74.0,
) -> str:
    if not rows:
        return "<p class='empty'>这一项还没有数。</p>"
    peak = max(value for _, value, _ in rows) or 1
    # 行数少的图拉高行高，免得一页只放一张矮图
    row = max(28.0, min(row_cap, 430.0 / len(rows)))
    bar_h = min(26.0, row * 0.5)
    size = f" style='font-size:{min(18.0, 12 + (row - 28) * 0.14):.1f}px'"
    height = 8 + len(rows) * row
    span = max(40, width - label_w - value_w)
    parts = [
        f"<svg viewBox='0 0 {width} {height:.0f}' class='chart' role='img'>",
        f"<title>{_esc(title)}</title>",
    ]
    for index, (label, value, color) in enumerate(rows):
        y = 8 + index * row
        mid = y + row / 2
        bar = span * (value / peak)
        shown = _fmt(value, places) + suffix
        opener = f"<g data-code='{_esc(label)}' class='hit'>" if bind else "<g>"
        parts.append(
            opener
            + f"<text x='0' y='{mid + 5:.1f}' class='lab'{size}>{_esc(label)}</text>"
            f"<rect x='{label_w}' y='{mid - bar_h / 2:.1f}' width='{bar:.1f}' height='{bar_h:.1f}' fill='{color}'></rect>"
            f"<text x='{label_w + bar + 8:.1f}' y='{mid + 5:.1f}' class='val'{size}>{_esc(shown)}</text>"
            f"<title>{_esc(label)} {_esc(shown)}</title></g>"
        )
    parts.append("</svg>")
    return "".join(parts)


def _group_rows(summary: dict) -> list[tuple[str, dict]]:
    groups = summary.get("groups") or {}
    order = ["museum", "classics", "craft", "opera_art", "festival"]
    keys = [key for key in order if key in groups] + [key for key in groups if key not in order]
    return [(key, groups[key]) for key in keys]


def _swatches(items: list[tuple[str, str]]) -> str:
    return "<div class='legend-row'>" + "".join(
        f"<span class='swatch' style='--c:{color}'>{_esc(label)}</span>" for label, color in items
    ) + "</div>"


def _keynote(html: str) -> str:
    return f"<p class='keynote'>{html}</p>" if html else ""


def _per10k_of(summary: dict, dim: str) -> float:
    danmaku = summary.get("danmaku") or 0
    return (summary.get("by_dimension") or {}).get(dim, 0) * 10000 / danmaku if danmaku else 0.0


def _title_chips(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    by_dim = summary.get("by_dimension") or {}
    if not dims:
        return ""
    chips = "".join(
        f"<span class='chip dim' style='--c:{DIM_COLOR.get(dim, '#333')}'>{_esc(dim)}"
        f"<small>{by_dim.get(dim, 0):,} 条 · 每万条 {_per10k_of(summary, dim):.1f}</small></span>"
        for dim in dims
    )
    return f"<h3>六个维度在这批弹幕里的位置</h3><div class='chips'>{chips}</div>"


def _group_chips(summary: dict) -> str:
    rows = [
        (info.get("title") or "", int(info.get("videos") or 0), int(info.get("empty") or 0))
        for _, info in _group_rows(summary)
    ]
    if not rows:
        return ""
    chips = "".join(
        f"<span class='chip grp'>{_esc(title)}<small>{videos:,} 支 · 空池 {empty:,}</small></span>"
        for title, videos, empty in rows
    )
    return f"<h3>五组载体</h3><div class='chips'>{chips}</div>"


def _per10k_note(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    cells = sorted(((_per10k_of(summary, dim), dim) for dim in dims), reverse=True)
    if not cells or cells[0][0] <= 0:
        return ""
    hi, lo = cells[0], cells[-1]
    gap = f"，相差 {hi[0] / lo[0]:.0f} 倍" if lo[0] > 0 else ""
    return _keynote(
        f"最高是{_esc(hi[1])}，每万条 {hi[0]:.1f} 次；最低是{_esc(lo[1])}，{lo[0]:.1f} 次{gap}。"
    )


def _rate_note(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    cells = []
    for _, info in _group_rows(summary):
        rates = info.get("dimension_rate") or {}
        for dim in dims:
            value = float(rates.get(dim) or 0)
            if value > 0:
                cells.append((value, info.get("title") or "", dim))
    if not cells:
        return ""
    cells.sort(reverse=True)
    hi, lo = cells[0], cells[-1]
    return _keynote(
        f"最深的格子是{_esc(hi[1])} × {_esc(hi[2])}，每千条弹幕 {hi[0] * 1000:.2f} 次；"
        f"最浅的是{_esc(lo[1])} × {_esc(lo[2])}，{lo[0] * 1000:.3f} 次。"
    )


def _lift_note(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    cells = []
    for _, info in _group_rows(summary):
        lifts = info.get("lift") or {}
        for dim in dims:
            value = float(lifts.get(dim) or 0)
            if value > 0:
                cells.append((value, info.get("title") or "", dim))
    if not cells:
        return ""
    cells.sort(reverse=True)
    hi, lo = cells[0], cells[-1]
    return _keynote(
        f"最高 {_esc(hi[1])} × {_esc(hi[2])} {hi[0]:.2f} 倍，最低 {_esc(lo[1])} × {_esc(lo[2])} {lo[0]:.2f} 倍。"
        "低于 1 的格子也在说话：那一组的观众几乎不从这一维接收。"
    )


def _conc_note(summary: dict) -> str:
    table = summary.get("concentration") or {}
    cells = [
        (float(info.get("top_share") or 0), code)
        for code, info in table.items()
        if info.get("videos")
    ]
    if not cells:
        return ""
    cells.sort(reverse=True)
    hi, lo = cells[0], cells[-1]
    return _keynote(
        f"最集中是{_esc(hi[1])}，头部一片占 {hi[0]:.1%}；最分散是{_esc(lo[1])}，{lo[0]:.1%}。"
        "头部占比越高，越要回头对上上一张的绝对比例。"
    )


def _symbol_note(summary: dict) -> str:
    table = summary.get("symbol_dimension") or {}
    dims = summary.get("dimensions") or []
    if not table or not dims:
        return ""
    total = sum(sum(int(counts.get(dim) or 0) for dim in dims) for counts in table.values())
    know = sum(int(counts.get("知识认知") or 0) for counts in table.values())
    best = None
    for category, counts in table.items():
        for dim in dims:
            if dim == "知识认知":
                continue
            value = int(counts.get(dim) or 0)
            if value and (best is None or value > best[0]):
                best = (value, category, dim)
    text = f"点到符号的弹幕里，{know / total:.0%} 落在知识认知，所以那一列几乎吸走所有点名；去掉这一列" if total else ""
    if best:
        text += f"，最密的是{_esc(best[1])} × {_esc(best[2])}，{best[0]:,} 次。"
    return _keynote(text)


def _binding_note(summary: dict) -> str:
    rows = [item for item in (summary.get("symbol_bindings") or []) if item.get("bound")]
    if not rows:
        return ""
    rows.sort(key=lambda item: item["lift"][item["bound"]], reverse=True)
    top = rows[0]
    dim = top["bound"]
    return _keynote(
        f"绑得最紧的是「{_esc(top['name'])}」→ {_esc(dim)}：{top['count']:,} 条点名里有 "
        f"{top['by_dimension'].get(dim, 0):,} 条同时落在这一维，是其他符号点名的 {top['lift'][dim]:.2f} 倍。"
        "倍数越高，基底越薄，要连着第二列一起读。"
    )


def _residue_note(summary: dict) -> str:
    rows = summary.get("residue_bigrams") or []
    if not rows:
        return ""
    top = "、".join(f"{_esc(item['gram'])}（{item['count']:,}）" for item in rows[:3])
    return _keynote(
        f"排在最前的是 {top}。这些是口语骨架和纯情绪，码表不收，所以命中率停在 "
        f"{_pct(summary.get('coded_rate') or 0)}；这不是漏标。"
    )


def _eval_table(summary: dict) -> str:
    rules = summary.get("rules_core") or {}
    rule_hard = summary.get("rules_hard") or {}
    model = summary.get("model_core") or {}
    model_hard = summary.get("model_hard") or {}
    if not rules and not model:
        return ""

    def cell(item: dict) -> str:
        if not item:
            return "<td>—</td><td>—</td><td>—</td>"
        return (
            f"<td>{_pct(float(item.get('exact_match') or 0))}</td>"
            f"<td>{float(item.get('micro_f1') or 0):.3f}</td>"
            f"<td>{float(item.get('macro_f1') or 0):.3f}</td>"
        )

    return (
        "<table class='plain'><thead>"
        "<tr><th rowspan='2'>来源</th><th colspan='3'>33 条核心句</th><th colspan='3'>8 条难句</th></tr>"
        "<tr><th>精确匹配</th><th>micro F1</th><th>macro F1</th>"
        "<th>精确匹配</th><th>micro F1</th><th>macro F1</th></tr></thead><tbody>"
        f"<tr><td>规则</td>{cell(rules)}{cell(rule_hard)}</tr>"
        f"<tr><td>字符模型</td>{cell(model)}{cell(model_hard)}</tr>"
        "</tbody></table>"
    )


def _model_misses(summary: dict) -> str:
    misses = (summary.get("model_core") or {}).get("misses") or []
    if not misses:
        return ""
    items = "".join(
        "<li><code>{}</code> 少标 {}；多标 {}</li>".format(
            _esc(item.get("text") or ""),
            "、".join(_esc(name) for name in (item.get("missing") or [])) or "无",
            "、".join(_esc(name) for name in (item.get("extra") or [])) or "无",
        )
        for item in misses
    )
    return f"<h3>字符模型在核心句上错的那 {len(misses)} 条</h3><ul class='misses'>{items}</ul>"


def _funnel_table(summary: dict) -> str:
    videos = int(summary.get("videos") or 0)
    pending = int(summary.get("pending") or 0)
    empty = int(summary.get("empty_pools") or 0)
    counted = int((summary.get("timeline") or {}).get("videos") or 0)
    rows = [
        ("清单在热门线上", videos + pending, "五组载体，按播放取头部"),
        ("接口读到并落盘", videos, f"还差 {pending} 支没落盘" if pending else "全部落盘"),
        ("当前池里有弹幕", videos - empty, f"空池 {empty:,} 支"),
        ("不少于 30 条，进了时序曲线", counted, "少于 30 条的不进曲线"),
    ]
    body = "".join(
        f"<tr><td>{_esc(name)}</td><td>{count:,}</td><td>{_esc(note)}</td></tr>"
        for name, count, note in rows
    )
    return (
        "<h3>从清单到曲线的口径链</h3>"
        "<table class='plain'><thead><tr><th>环节</th><th>片子</th><th>说明</th></tr></thead>"
        f"<tbody>{body}</tbody></table>"
    )


def _closing(summary: dict) -> str:
    items = [
        f"命中率：{summary.get('coded', 0):,} / {summary.get('danmaku', 0):,} 条落入十七类，"
        f"{_pct(summary.get('coded_rate') or 0)}。短句和纯情绪按码表定义不收，不是漏标。",
        f"空池：{summary.get('empty_pools', 0):,} 支视频的公开池现在为空，是拉到了没有字。",
        f"银标不是金标：规则在 {summary.get('train_size', 0)} 条自写句上全对，只说明操作化定义锁住了，"
        "不能说规则在真实弹幕上没有错。",
        "倍数要带基线读：载体倍数的分母是全库同一维比例，符号倍数的分母是所有点到符号的弹幕。",
    ]
    return "".join(f"<li>{_esc(line)}</li>" for line in items)


def _per_10k(summary: dict) -> str:
    danmaku = summary.get("danmaku") or 0
    dims = summary.get("dimensions") or []
    by_dim = summary.get("by_dimension") or {}
    if not danmaku or not dims:
        return "<p class='empty'>还没有弹幕来换算每万条。</p>"
    rows = [
        (dim, by_dim.get(dim, 0) * 10000 / danmaku, DIM_COLOR.get(dim, "#333"))
        for dim in dims
    ]
    return _hbar(rows, places=1, title="每万条弹幕", bind=False)


def _composition(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    rows = [(key, info) for key, info in _group_rows(summary) if sum((info.get("by_dimension") or {}).values())]
    if not rows or not dims:
        return "<p class='empty'>还没有载体上的维度命中。</p>"
    width = 920
    label_w = 132
    bar_w = width - label_w - 16
    row = max(36.0, min(84.0, 420.0 / len(rows)))
    bar_h = min(32.0, row * 0.44)
    height = 8 + len(rows) * row
    parts = [f"<svg viewBox='0 0 {width} {height:.0f}' class='chart' role='img'><title>组内维度构成</title>"]
    for index, (_, info) in enumerate(rows):
        counts = [int((info.get("by_dimension") or {}).get(dim) or 0) for dim in dims]
        total = sum(counts) or 1
        y = 8 + index * row
        mid = y + row / 2
        parts.append(f"<text x='0' y='{mid + 6:.1f}' class='lab'>{_esc(info.get('title') or '')}</text>")
        x = label_w
        for dim, count in zip(dims, counts):
            width_i = bar_w * count / total
            if width_i <= 0:
                continue
            color = DIM_COLOR.get(dim, "#333")
            share = count / total
            parts.append(
                f"<rect x='{x:.1f}' y='{mid - bar_h / 2:.1f}' width='{max(width_i, 0.8):.1f}' height='{bar_h:.1f}' fill='{color}'>"
                f"<title>{_esc(info.get('title') or '')} · {_esc(dim)} {share:.1%}</title></rect>"
            )
            if width_i >= 46:
                parts.append(
                    f"<text x='{x + width_i / 2:.1f}' y='{mid + 4:.1f}' class='onbar' text-anchor='middle'>{share:.0%}</text>"
                )
            x += width_i
    parts.append("</svg>")
    legend = _swatches([(dim, DIM_COLOR.get(dim, "#333")) for dim in dims])
    return legend + "".join(parts)


def _pools(summary: dict) -> str:
    rows = []
    for _, info in _group_rows(summary):
        videos = int(info.get("videos") or 0)
        empty = int(info.get("empty") or 0)
        if videos:
            rows.append((info.get("title") or "", empty, videos - empty))
    if not rows:
        return "<p class='empty'>还没有载体分组。</p>"
    width = 920
    label_w = 132
    value_w = 150
    bar_max = width - label_w - value_w
    row = max(32.0, min(84.0, 420.0 / len(rows)))
    bar_h = min(30.0, row * 0.44)
    height = 8 + len(rows) * row
    peak = max(empty + live for _, empty, live in rows) or 1
    parts = [f"<svg viewBox='0 0 {width} {height:.0f}' class='chart' role='img'><title>有字的池和空池</title>"]
    for index, (title, empty, live) in enumerate(rows):
        y = 8 + index * row
        mid = y + row / 2
        live_w = bar_max * live / peak
        empty_w = bar_max * empty / peak
        parts.append(
            f"<text x='0' y='{mid + 6:.1f}' class='lab'>{_esc(title)}</text>"
            f"<rect x='{label_w}' y='{mid - bar_h / 2:.1f}' width='{live_w:.1f}' height='{bar_h:.1f}' fill='#2f6f62'>"
            f"<title>{_esc(title)} 有字 {live}</title></rect>"
            f"<rect x='{label_w + live_w:.1f}' y='{mid - bar_h / 2:.1f}' width='{empty_w:.1f}' height='{bar_h:.1f}' fill='#c4b8a5'>"
            f"<title>{_esc(title)} 空池 {empty}</title></rect>"
            f"<text x='{label_w + live_w + empty_w + 8:.1f}' y='{mid + 6:.1f}' class='val'>{live:,} 有字 / {empty:,} 空</text>"
        )
    parts.append("</svg>")
    legend = _swatches([("有字的当前池", "#2f6f62"), ("当前池为空", "#c4b8a5")])
    return legend + "".join(parts)


def _signatures(summary: dict) -> str:
    rows = []
    for _, info in _group_rows(summary):
        title = info.get("title") or ""
        by_code = info.get("by_code") or {}
        lifts = info.get("code_lift") or {}
        for code, count in by_code.items():
            lift = float(lifts.get(code) or 0)
            if count >= 20 and lift >= 1.3:
                rows.append(
                    (f"{title} · {code}", lift, DIM_COLOR.get(_dim_of(summary, code), "#333"))
                )
    rows.sort(key=lambda item: item[1], reverse=True)
    if not rows:
        return "<p class='empty'>还没有同时达到 20 条、且不低于全库 1.3 倍的二级类。</p>"
    return _hbar(
        rows[:12],
        width=920,
        label_w=248,
        value_w=72,
        places=2,
        suffix=" 倍",
        title="二级类相对抬升",
        bind=False,
    )


def _stay(summary: dict) -> str:
    matrix = summary.get("transitions") or []
    dims = summary.get("dimensions") or []
    if not matrix or not dims or not any(any(row) for row in matrix):
        return "<p class='empty'>还没有不少于 30 条弹幕的片子来看停留。</p>"
    stays = []
    flows = []
    for index, dim in enumerate(dims):
        row = matrix[index] if index < len(matrix) else []
        total = sum(row)
        if total >= 30:
            stays.append((dim, row[index] / total, DIM_COLOR.get(dim, "#333")))
        for target_index, target in enumerate(dims):
            if target_index == index or target_index >= len(row):
                continue
            if row[target_index] >= 8:
                flows.append(
                    (f"{dim} → {target}", row[target_index], DIM_COLOR.get(dim, "#333"))
                )
    flows.sort(key=lambda item: item[1], reverse=True)
    stay_rows = [(label, value * 100, color) for label, value, color in stays]
    stay_chart = _hbar(stay_rows, places=1, suffix="%", title="停留率", bind=False, row_cap=44)
    flow_chart = (
        _hbar(flows, width=920, label_w=220, title="换到另一维", bind=False, row_cap=44)
        if flows
        else "<p class='empty'>相邻进度里，换到另一维的次数都少于 8。</p>"
    )
    return stay_chart + flow_chart


def _group_words(summary: dict) -> str:
    blocks = []
    for _, info in _group_rows(summary):
        words = info.get("words") or []
        if not words:
            continue
        chips = "".join(
            "<span class='chip'>{gram}<small>z {z:.1f} · {count} 次{videos}</small></span>".format(
                gram=_esc(item["gram"]),
                z=item["z"],
                count=item["count"],
                videos=f" · {item['videos']} 支" if item.get("videos") else "",
            )
            for item in words
        )
        blocks.append(f"<h3>{_esc(info.get('title') or '')}</h3><div class='chips'>{chips}</div>")
    if not blocks:
        return "<p class='empty'>各组残差里还没有明显高于其余组的二字。</p>"
    return "".join(blocks)


def _lines(summary: dict) -> str:
    timeline = summary.get("timeline") or {}
    series = timeline.get("series") or {}
    if not series or not timeline.get("videos"):
        return "<p class='empty'>还没有足够长的片子来画进度曲线。</p>"
    width, height = 860, 340
    left, right, top, bottom = 48, 16, 16, 32
    inner_w = width - left - right
    inner_h = height - top - bottom
    peak = max((max(values) if values else 0) for values in series.values()) or 0.01
    peak = max(peak, 0.05)
    parts = [
        f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'>",
        "<title>视频进度上的维度比例</title>",
    ]
    for tick in range(5):
        y = top + inner_h * (1 - tick / 4)
        parts.append(
            f"<line x1='{left}' y1='{y:.1f}' x2='{width - right}' y2='{y:.1f}' class='grid'/>"
            f"<text x='{left - 8}' y='{y + 4:.1f}' class='tick' text-anchor='end'>{peak * tick / 4:.0%}</text>"
        )
    for dim, values in series.items():
        if not values:
            continue
        points = []
        for index, value in enumerate(values):
            x = left + inner_w * (index / max(1, len(values) - 1))
            y = top + inner_h * (1 - value / peak)
            points.append(f"{x:.1f},{y:.1f}")
        color = DIM_COLOR.get(dim, "#333")
        parts.append(
            f"<polyline data-dim='{_esc(dim)}' fill='none' stroke='{color}' stroke-width='2.2' points='{' '.join(points)}'></polyline>"
        )
    for index, label in ((0, "片头"), (len(next(iter(series.values()))) - 1, "片尾")):
        x = left + inner_w * (index / max(1, len(next(iter(series.values()))) - 1))
        parts.append(
            f"<text x='{x:.1f}' y='{height - 8}' class='tick' text-anchor='middle'>{label}</text>"
        )
    parts.append("</svg>")
    legend = "".join(
        f"<button type='button' class='legend' data-dim='{_esc(dim)}' style='--c:{DIM_COLOR.get(dim, '#333')}'>{_esc(dim)}</button>"
        for dim in series
    )
    return f"<div class='legend-row'>{legend}</div>" + "".join(parts)


def _heatmap(summary: dict) -> str:
    groups = summary.get("groups") or {}
    dims = summary.get("dimensions") or []
    rows = [(key, info) for key, info in groups.items() if info.get("danmaku")]
    if not rows or not dims:
        return "<p class='empty'>还没有载体分组。</p>"
    cell_w, cell_h = 92, 54
    label_w = 120
    width = label_w + cell_w * len(dims) + 8
    height = 36 + cell_h * len(rows) + 8
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>载体与维度</title>"]
    for index, dim in enumerate(dims):
        x = label_w + index * cell_w
        parts.append(
            f"<text x='{x + cell_w / 2:.1f}' y='22' class='tick' text-anchor='middle'>{_esc(dim)}</text>"
        )
    for r, (_, info) in enumerate(rows):
        y = 32 + r * cell_h
        parts.append(f"<text x='0' y='{y + 22}' class='lab'>{_esc(info.get('title') or '')}</text>")
        rates = info.get("dimension_rate") or {}
        for c, dim in enumerate(dims):
            rate = float(rates.get(dim) or 0)
            color = DIM_COLOR.get(dim, "#333")
            opacity = 0.08 + 0.92 * min(1, rate / 0.35)
            x = label_w + c * cell_w
            parts.append(
                f"<rect x='{x + 4}' y='{y + 4}' width='{cell_w - 8}' height='{cell_h - 8}' fill='{color}' fill-opacity='{opacity:.3f}'></rect>"
                f"<text x='{x + cell_w / 2:.1f}' y='{y + 24}' class='cell' text-anchor='middle'>{rate:.0%}</text>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _matrix(summary: dict) -> str:
    codes = summary.get("codes") or []
    co = summary.get("cooccurrence") or []
    counts = summary.get("by_code") or {}
    if not codes or not co:
        return "<p class='empty'>还没有共现。</p>"
    cell = 28
    left = 96
    head = 88
    width = left + cell * len(codes) + 8
    height = head + cell * len(codes) + 8
    parts = [
        f"<svg viewBox='0 0 {width} {height}' class='chart matrix' role='img'><title>类别共现</title>"
    ]
    for index, code in enumerate(codes):
        x = left + index * cell + cell / 2
        y = head + index * cell + 18
        parts.append(
            f"<text class='vlab' x='{x - 7:.1f}' y='6' text-anchor='start'>{_esc(code)}</text>"
            f"<text x='{left - 8}' y='{y:.1f}' class='tiny' text-anchor='end'>{_esc(code)}</text>"
        )
    for i, left_code in enumerate(codes):
        for j, right_code in enumerate(codes):
            if i == j:
                value = 1.0 if counts.get(left_code) else 0.0
            else:
                both = co[i][j] if i < len(co) and j < len(co[i]) else 0
                union = counts.get(left_code, 0) + counts.get(right_code, 0) - both
                value = both / union if union else 0.0
            color = DIM_COLOR.get(_dim_of(summary, left_code), "#333")
            x = left + j * cell
            y = head + i * cell
            parts.append(
                f"<rect x='{x + 1}' y='{y + 1}' width='{cell - 2}' height='{cell - 2}' fill='{color}' fill-opacity='{0.06 + 0.94 * value:.3f}'>"
                f"<title>{_esc(left_code)} × {_esc(right_code)} {value:.2f}</title></rect>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _dim_of(summary: dict, code: str) -> str:
    for dim, codes in _pairs(summary):
        if code in codes:
            return dim
    return "作品评价"


def _pairs(summary: dict) -> list[tuple[str, list[str]]]:
    if summary.get("code_groups"):
        return [(dim, summary["code_groups"][dim]) for dim in summary["dimensions"] if dim in summary["code_groups"]]
    sizes = [3, 3, 3, 2, 3, 3]
    codes = list(summary.get("codes") or [])
    dims = list(summary.get("dimensions") or [])
    pairs = []
    cursor = 0
    for dim, size in zip(dims, sizes):
        pairs.append((dim, codes[cursor : cursor + size]))
        cursor += size
    return pairs


def _lift(summary: dict) -> str:
    groups = summary.get("groups") or {}
    dims = summary.get("dimensions") or []
    rows = [(key, info) for key, info in groups.items() if info.get("danmaku") and info.get("lift")]
    if not rows or not dims:
        return "<p class='empty'>还没有足够的载体来算相对抬升。</p>"
    cell_w, cell_h = 92, 54
    label_w = 120
    width = label_w + cell_w * len(dims) + 8
    height = 36 + cell_h * len(rows) + 8
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>相对抬升</title>"]
    for index, dim in enumerate(dims):
        x = label_w + index * cell_w
        parts.append(
            f"<text x='{x + cell_w / 2:.1f}' y='22' class='tick' text-anchor='middle'>{_esc(dim)}</text>"
        )
    for r, (_, info) in enumerate(rows):
        y = 32 + r * cell_h
        parts.append(f"<text x='0' y='{y + 22}' class='lab'>{_esc(info.get('title') or '')}</text>")
        lifts = info.get("lift") or {}
        for c, dim in enumerate(dims):
            lift = float(lifts.get(dim) or 0)
            color = "#9c2b1e" if lift >= 1 else "#2457a6"
            opacity = 0.08 + 0.92 * min(1, abs(lift - 1) / 1.2) if lift else 0.05
            x = label_w + c * cell_w
            parts.append(
                f"<rect x='{x + 4}' y='{y + 4}' width='{cell_w - 8}' height='{cell_h - 8}' fill='{color}' fill-opacity='{opacity:.3f}'>"
                f"<title>{_esc(info.get('title') or '')} · {_esc(dim)} {lift:.2f} 倍</title></rect>"
                f"<text x='{x + cell_w / 2:.1f}' y='{y + 24}' class='cell' text-anchor='middle'>{lift:.2f}</text>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _share_bars(rows: list[tuple[str, float, str]]) -> str:
    if not rows:
        return "<p class='empty'>还没有跨视频的集中度。</p>"
    width = 860
    label_w = 132
    height = 8 + len(rows) * 28
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>头部视频占比</title>"]
    for index, (label, value, color) in enumerate(rows):
        y = 8 + index * 28
        bar = (width - label_w - 88) * min(1, value)
        parts.append(
            f"<text x='0' y='{y + 16}' class='lab'>{_esc(label)}</text>"
            f"<rect x='{label_w}' y='{y + 4}' width='{bar:.1f}' height='16' fill='{color}'></rect>"
            f"<text x='{label_w + bar + 8:.1f}' y='{y + 16}' class='val'>{value:.0%}</text>"
        )
    parts.append("</svg>")
    return "".join(parts)


MODE_NAME = {
    "1": "滚动",
    "4": "底部",
    "5": "顶部",
    "6": "逆向",
    "7": "高级",
    "8": "代码",
    "9": "BAS",
}


def _modes(summary: dict) -> str:
    modes = (summary.get("modes") or {}).get("all") or {}
    if not modes:
        return "<p class='empty'>这些弹幕没有模式字段。</p>"
    rows = []
    for key, count in sorted(modes.items(), key=lambda item: -item[1]):
        rows.append((MODE_NAME.get(key, f"模式 {key}"), count, "#8a4b2f"))
    return _hbar(rows)


def _hours(summary: dict) -> str:
    hours = summary.get("hours") or {}
    coded = hours.get("coded") or []
    other = hours.get("other") or []
    if len(coded) != 24 or not (any(coded) or any(other)):
        return "<p class='empty'>这些弹幕没有发送时间。</p>"

    def norm(values: list[int]) -> list[float]:
        total = sum(values) or 1
        return [value / total for value in values]

    series = (("已编码", norm(coded), "#9c2b1e"), ("未编码", norm(other), "#2457a6"))
    width, height = 860, 240
    left, right, top, bottom = 48, 16, 16, 28
    inner_w = width - left - right
    inner_h = height - top - bottom
    peak = max(max(values) for _, values, _ in series) or 0.01
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>发送时刻</title>"]
    for tick in range(4):
        y = top + inner_h * (1 - tick / 3)
        parts.append(
            f"<line x1='{left}' y1='{y:.1f}' x2='{width - right}' y2='{y:.1f}' class='grid'/>"
        )
    for _label, values, color in series:
        points = []
        for index, value in enumerate(values):
            x = left + inner_w * (index / 23)
            y = top + inner_h * (1 - value / peak)
            points.append(f"{x:.1f},{y:.1f}")
        parts.append(
            f"<polyline fill='none' stroke='{color}' stroke-width='2.2' points='{' '.join(points)}'></polyline>"
        )
    for hour in (0, 6, 12, 18, 23):
        x = left + inner_w * (hour / 23)
        parts.append(
            f"<text x='{x:.1f}' y='{height - 8}' class='tick' text-anchor='middle'>{hour}时</text>"
        )
    parts.append("</svg>")
    legend = (
        "<div class='legend-row'>"
        "<span class='legend' style='--c:#9c2b1e'>已编码</span>"
        "<span class='legend' style='--c:#2457a6'>未编码</span>"
        "</div>"
    )
    return legend + "".join(parts)


def _transitions(summary: dict) -> str:
    matrix = summary.get("transitions") or []
    dims = summary.get("dimensions") or []
    if not matrix or not any(any(row) for row in matrix):
        return "<p class='empty'>还没有不少于 30 条弹幕的片子来看维度怎么接上。</p>"
    cell_w, cell_h = 108, 54
    label_w = 108
    width = label_w + cell_w * len(dims) + 8
    height = 36 + cell_h * len(dims) + 8
    peak = max(max(row) for row in matrix) or 1
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>维度承接</title>"]
    for index, dim in enumerate(dims):
        x = label_w + index * cell_w
        parts.append(
            f"<text x='{x + cell_w / 2:.1f}' y='22' class='tick' text-anchor='middle'>{_esc(dim)}</text>"
        )
    for r, dim in enumerate(dims):
        y = 32 + r * cell_h
        parts.append(f"<text x='0' y='{y + 22}' class='lab'>{_esc(dim)}</text>")
        for c, _target in enumerate(dims):
            value = matrix[r][c] if r < len(matrix) and c < len(matrix[r]) else 0
            color = DIM_COLOR.get(dim, "#333")
            opacity = 0.06 + 0.94 * (value / peak)
            x = label_w + c * cell_w
            parts.append(
                f"<rect x='{x + 4}' y='{y + 4}' width='{cell_w - 8}' height='{cell_h - 8}' fill='{color}' fill-opacity='{opacity:.3f}'></rect>"
                f"<text x='{x + cell_w / 2:.1f}' y='{y + 24}' class='cell' text-anchor='middle'>{value}</text>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _pmi(summary: dict) -> str:
    codes = summary.get("codes") or []
    matrix = summary.get("pmi") or []
    if not codes or not matrix or not any(any(row) for row in matrix):
        return "<p class='empty'>还没有足够的共现来算点互信息。</p>"
    cell = 28
    left = 96
    head = 88
    width = left + cell * len(codes) + 8
    height = head + cell * len(codes) + 8
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart matrix' role='img'><title>点互信息</title>"]
    for index, code in enumerate(codes):
        x = left + index * cell + cell / 2
        y = head + index * cell + 18
        parts.append(
            f"<text class='vlab' x='{x - 7:.1f}' y='6' text-anchor='start'>{_esc(code)}</text>"
            f"<text x='{left - 8}' y='{y:.1f}' class='tiny' text-anchor='end'>{_esc(code)}</text>"
        )
    for i, left_code in enumerate(codes):
        for j, right_code in enumerate(codes):
            value = matrix[i][j] if i < len(matrix) and j < len(matrix[i]) else 0.0
            color = "#9c2b1e" if value >= 0 else "#2457a6"
            opacity = 0.05 + 0.95 * min(1, abs(value) / 1.5)
            x = left + j * cell
            y = head + i * cell
            parts.append(
                f"<rect x='{x + 1}' y='{y + 1}' width='{cell - 2}' height='{cell - 2}' fill='{color}' fill-opacity='{opacity:.3f}'>"
                f"<title>{_esc(left_code)} × {_esc(right_code)} PMI {value:.2f}</title></rect>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _symbol_dims(summary: dict) -> str:
    table = summary.get("symbol_dimension") or {}
    dims = summary.get("dimensions") or []
    if not table or not dims:
        return ""
    rows = sorted(table.items(), key=lambda item: -sum(item[1].values()))
    cell_w, cell_h = 92, 54
    label_w = 108
    width = label_w + cell_w * len(dims) + 8
    height = 36 + cell_h * len(rows) + 8
    peak = max((max(counts.values()) if counts else 0) for _, counts in rows) or 1
    parts = [f"<svg viewBox='0 0 {width} {height}' class='chart' role='img'><title>符号与维度</title>"]
    for index, dim in enumerate(dims):
        x = label_w + index * cell_w
        parts.append(
            f"<text x='{x + cell_w / 2:.1f}' y='22' class='tick' text-anchor='middle'>{_esc(dim)}</text>"
        )
    for r, (category, counts) in enumerate(rows):
        y = 32 + r * cell_h
        parts.append(f"<text x='0' y='{y + 22}' class='lab'>{_esc(category)}</text>")
        for c, dim in enumerate(dims):
            value = int(counts.get(dim) or 0)
            color = DIM_COLOR.get(dim, "#333")
            opacity = 0.06 + 0.94 * (value / peak)
            x = label_w + c * cell_w
            parts.append(
                f"<rect x='{x + 4}' y='{y + 4}' width='{cell_w - 8}' height='{cell_h - 8}' fill='{color}' fill-opacity='{opacity:.3f}'></rect>"
                f"<text x='{x + cell_w / 2:.1f}' y='{y + 24}' class='cell' text-anchor='middle'>{value}</text>"
            )
    parts.append("</svg>")
    return "".join(parts)


def _support_table(summary: dict) -> str:
    support = summary.get("support") or {}
    dimensions = support.get("dimensions") or []
    codes = [
        item
        for item in (support.get("codes") or [])
        if item.get("count", 0) < 800 or item.get("top_share", 0) >= 0.2
    ]
    if not dimensions and not codes:
        return ""
    dim_rows = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            _esc(item["dimension"]),
            f"{item['count']:,}",
            item["dominant_videos"],
        )
        for item in dimensions
    )
    code_rows = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            _esc(item["code"]),
            f"{item['count']:,}",
            item["videos"],
            f"{item['top_share']:.0%}",
        )
        for item in sorted(codes, key=lambda item: item["count"])
    )
    return f"""
<h3>一级维度有没有成为某支片子的占优维</h3>
<table class="plain"><thead><tr><th>维度</th><th>条数</th><th>以它为占优维的片子</th></tr></thead><tbody>{dim_rows}</tbody></table>
<h3>条数少，或头部片子占比高的二级类</h3>
<table class="plain"><thead><tr><th>类别</th><th>条数</th><th>出现的视频</th><th>头部占比</th></tr></thead><tbody>{code_rows}</tbody></table>
"""


def _bindings_table(summary: dict) -> str:
    rows = summary.get("symbol_bindings") or []
    picked = [item for item in rows if item.get("bound")]
    picked.sort(key=lambda item: item["lift"][item["bound"]], reverse=True)
    intro = (
        f"<p class='note'>点名不少于 20 次的符号有 {len(rows)} 个，"
        f"其中 {len(picked)} 个绑在知识认知以外的维度上。倍数是相对其他符号点名。</p>"
    )
    if not rows:
        return "<p class='empty'>还没有足够多次的符号点名。</p>"
    if not picked:
        return intro + "<p class='empty'>没有符号同时跨过 1.3 倍和 8 条。</p>"
    body = []
    for item in picked:
        dim = item["bound"]
        body.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{:.2f}</td></tr>".format(
                _esc(item["name"]),
                f"{item['count']:,}",
                _esc(dim),
                f"{item['by_dimension'].get(dim, 0):,}",
                item["lift"][dim],
            )
        )
    return (
        intro
        + "<table class='plain'><thead><tr><th>符号</th><th>点名条数</th><th>同一条绑在</th>"
        "<th>同时落入该维</th><th>相对其他符号点名</th></tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table>"
    )


def _gap_chart(summary: dict) -> str:
    gap = summary.get("rule_gap") or {}
    counts = gap.get("by_code") or {}
    if not gap.get("sample_n"):
        return "<p class='empty'>这批池子里还没有留出未编码抽样。</p>"
    rows = []
    for code, count in counts.items():
        if count:
            rows.append((code, count, DIM_COLOR.get(_dim_of(summary, code), "#333")))
    rows.sort(key=lambda item: item[1], reverse=True)
    note = (
        f"<p class='note'>抽样 {gap['sample_n']:,} 条，模型标中 {gap.get('fired_n', 0):,} 条。"
        "训练用了团队自写句和其余银标，这批句子本身没有参与训练。原文不在这页上。</p>"
    )
    return note + (_hbar(rows[:12]) if rows else "<p class='empty'>这批抽样里模型没有额外标出类别。</p>")


def _video_section(summary: dict) -> str:
    cards = summary.get("video_cards") or []
    if not cards:
        return ""
    payload = []
    for card in cards:
        payload.append(
            {
                "bvid": card.get("bvid") or "",
                "title": card.get("title") or "",
                "group": card.get("group_title") or "",
                "danmaku": int(card.get("danmaku") or 0),
                "coded": int(card.get("coded") or 0),
                "empty": bool(card.get("empty")),
                "dominant": card.get("dominant") or "",
                "by_dimension": card.get("by_dimension") or {},
                "lift": {
                    dim: (None if value is None else round(float(value), 2))
                    for dim, value in (card.get("lift") or {}).items()
                },
                "symbols": card.get("symbols") or [],
            }
        )
    data = json.dumps(
        {"cards": payload, "dimensions": summary.get("dimensions") or []},
        ensure_ascii=False,
    ).replace("<", "\\u003c")
    return f"""
<section id="video">
<h2>按一支片子读</h2>
<p class="note">每支片子的方向是它自己的六维构成，抬升是相对它所在的载体，不是相对全库。空池会直接写明现在没有可编码的弹幕。符号只列词表里的名字。</p>
<input id="video-q" class="search" type="search" placeholder="输入片名或 BV 号">
<div id="video-list"></div>
<div id="video-detail" class="detail">先从上面选一支片子。</div>
</section>
<script>
const VIDEO = {data};
(function () {{
  const input = document.getElementById("video-q");
  const list = document.getElementById("video-list");
  const detail = document.getElementById("video-detail");
  if (!input || !VIDEO.cards) return;
  function line(text) {{
    const node = document.createElement("p");
    node.textContent = text;
    return node;
  }}
  function show(card) {{
    detail.replaceChildren();
    const title = document.createElement("strong");
    title.textContent = card.title;
    detail.appendChild(title);
    if (card.empty) {{
      detail.appendChild(line(card.group + "。当前池是空的，没有可编码的弹幕。"));
      return;
    }}
    detail.appendChild(line(card.group + "。弹幕 " + card.danmaku + " 条，已编码 " + card.coded + " 条。占优维是" + (card.dominant || "没有") + "。"));
    const parts = VIDEO.dimensions.map(function (dim) {{
      const count = (card.by_dimension && card.by_dimension[dim]) || 0;
      const lift = card.lift ? card.lift[dim] : null;
      return dim + " " + count + (lift == null ? "" : "，相对该组 " + Number(lift).toFixed(2) + " 倍");
    }});
    detail.appendChild(line(parts.join("；")));
    if (card.symbols && card.symbols.length) {{
      detail.appendChild(line("点到的符号：" + card.symbols.map(function (item) {{ return item.name + " " + item.count; }}).join("、")));
    }} else {{
      detail.appendChild(line("没有点到词表里的符号。"));
    }}
  }}
  function renderList() {{
    const query = input.value.trim();
    const hits = VIDEO.cards.filter(function (card) {{
      return !query || card.title.indexOf(query) >= 0 || card.bvid.indexOf(query) >= 0;
    }}).slice(0, 8);
    list.replaceChildren();
    hits.forEach(function (card) {{
      const button = document.createElement("button");
      button.type = "button";
      button.className = "match";
      button.textContent = (card.empty ? "空池 · " : "") + card.group + " · " + card.title;
      button.addEventListener("click", function () {{ show(card); }});
      list.appendChild(button);
    }});
  }}
  input.addEventListener("input", renderList);
  renderList();
}})();
</script>
"""


PAGE_CSS = """
:root { color-scheme: light; --ink:#1b1814; --paper:#f4f0e7; --card:#fffdf8; --line:#ded4c3; --rule:#ece5d7; --muted:#5f574a; --accent:#9c2b1e; }
* { box-sizing: border-box; }
html, body { height:100%; }
body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.62 "Segoe UI","PingFang SC","Noto Sans SC",sans-serif; -webkit-font-smoothing:antialiased; }
body.deck { overflow:hidden; }
/* 翻页骨架 */
#deck { position:fixed; inset:0; display:flex; transition:transform .5s cubic-bezier(.33,0,.2,1); will-change:transform; }
.page { flex:0 0 100vw; height:100vh; height:100dvh; overflow-y:auto; overflow-x:hidden; scrollbar-width:thin; scrollbar-color:#c6b9a3 transparent; }
.page::-webkit-scrollbar { width:9px; }
.page::-webkit-scrollbar-thumb { background:#c6b9a3; border-radius:5px; }
.page::-webkit-scrollbar-track { background:transparent; }
.sheet { max-width:1180px; margin:0 auto; padding:64px 56px 104px; }
/* 固定框架 */
.chrome { position:fixed; inset:0; z-index:9; pointer-events:none; }
.chrome .bar { position:absolute; inset:0 0 auto; height:3px; background:rgba(27,24,20,.06); }
.chrome .bar i { display:block; height:100%; width:0; background:var(--accent); transition:width .4s ease; }
.runhead { position:absolute; inset:0 0 auto; display:flex; justify-content:space-between; gap:16px; padding:calc(16px * var(--chrome,1)) calc(34px * var(--chrome,1)) 0; font-size:calc(11.5px * var(--chrome,1)); letter-spacing:.16em; color:var(--muted); }
.runhead b { font-weight:500; color:var(--ink); }
.rail { position:absolute; right:22px; top:50%; transform:translateY(-50%) scale(var(--chrome,1)); transform-origin:100% 50%; display:flex; flex-direction:column; gap:6px; pointer-events:auto; }
.rail button { width:7px; height:7px; padding:0; border:0; border-radius:50%; background:#c8bba4; cursor:pointer; transition:transform .2s, background .2s; }
.rail button:hover { background:var(--muted); transform:scale(1.4); }
.rail button.on { background:var(--accent); transform:scale(1.6); }
.nav { position:absolute; right:34px; bottom:26px; transform:scale(var(--chrome,1)); transform-origin:100% 100%; display:flex; align-items:center; gap:2px; padding:4px 6px 4px 4px; background:var(--card); border:1px solid var(--line); border-radius:999px; box-shadow:0 2px 12px rgba(70,50,25,.09); pointer-events:auto; }
.nav button { width:30px; height:30px; padding:0; border:0; border-radius:50%; background:none; color:var(--ink); font-size:17px; line-height:1; cursor:pointer; }
.nav button:hover:enabled { background:rgba(156,43,30,.1); color:var(--accent); }
.nav button:disabled { color:#c8bca8; cursor:default; }
.nav span { min-width:56px; font:12px/1 ui-monospace,SFMono-Regular,Menlo,monospace; color:var(--muted); text-align:center; }
.more { position:absolute; left:34px; bottom:28px; transform:scale(var(--chrome,1)); transform-origin:0 100%; display:none; align-items:center; gap:6px; padding:5px 12px; border:1px solid var(--line); border-radius:999px; background:var(--card); font-size:12px; color:var(--muted); }
.more.on { display:flex; }
/* 文字 */
.kicker { margin:0 0 20px; font-size:12px; letter-spacing:.22em; color:var(--accent); }
h1 { margin:0 0 22px; font:600 62px/1.05 "Iowan Old Style","Palatino Linotype","Songti SC","Noto Serif SC",serif; letter-spacing:-.015em; }
.lead { max-width:66ch; margin:0; color:var(--muted); font-size:17px; }
h2 { margin:0 0 16px; font:600 30px/1.28 "Iowan Old Style","Palatino Linotype","Songti SC","Noto Serif SC",serif; }
.sheet > h2::before { content:""; display:block; width:36px; height:3px; margin-bottom:16px; background:var(--accent); }
h3 { margin:24px 0 10px; font:600 16px/1.4 "Songti SC","Noto Serif SC",serif; }
.note { margin:0 0 22px; max-width:82ch; color:var(--muted); font-size:15px; }
p { margin:0 0 14px; }
/* 概况 */
.stats, .metrics { display:flex; flex-wrap:wrap; gap:1px; background:var(--line); border:1px solid var(--line); }
.stats { margin:36px 0 0; }
.metrics { margin:0 0 26px; }
.stat { flex:1 1 190px; min-width:0; padding:18px 20px; background:var(--card); }
.stat span { display:block; margin-bottom:8px; font-size:12px; letter-spacing:.06em; color:var(--muted); }
.stat strong { font:600 30px/1.1 "Iowan Old Style","Palatino Linotype",serif; }
/* 图 */
.chart { display:block; width:100%; height:auto; background:var(--card); border:1px solid var(--line); }
svg.matrix { max-width:660px; margin:0 auto; }
svg.narrow { max-width:720px; margin:0 auto; }
svg.chart + svg.chart { margin-top:-1px; }
.lab { font-size:13px; fill:var(--ink); }
.val, .tick, .cell { font-size:12px; fill:var(--muted); }
.tiny { font-size:11px; fill:var(--muted); }
.vlab { writing-mode:vertical-rl; text-orientation:upright; font-size:12px; fill:var(--ink); }
.grid { stroke:var(--line); stroke-width:1; }
.legend-row { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 16px; }
.legend, .swatch { display:inline-flex; align-items:center; padding:5px 11px; border:1px solid var(--line); border-radius:999px; background:var(--card); font:inherit; font-size:13px; color:var(--ink); }
.legend { cursor:pointer; }
.legend:hover { border-color:var(--accent); }
.legend::before, .swatch::before { content:""; width:9px; height:9px; margin-right:7px; border-radius:50%; background:var(--c); }
.legend.off { opacity:.32; }
.onbar { font-size:11px; fill:var(--card); }
/* 交互块 */
.findings { margin:0; padding-left:1.3em; columns:2; column-gap:56px; }
.findings.solo { columns:1; font-size:16.5px; }
.findings li { margin:0 0 10px; break-inside:avoid; }
@media (max-width: 980px) { .findings { columns:1; } }
#focus { min-height:3.4em; padding:14px 16px; border-left:3px solid var(--accent); background:var(--card); font-size:15px; }
.chips { display:flex; flex-wrap:wrap; gap:8px; }
.chip { padding:5px 10px; border:1px solid var(--line); background:var(--card); font-size:13px; }
.chip small { margin-left:7px; color:var(--muted); }
.chip.dim { display:inline-flex; flex-direction:column; gap:2px; padding:9px 14px; border-left:3px solid var(--c); font-size:15px; }
.chip.dim small { margin:0; }
.chip.grp { font-size:14px; padding:8px 12px; }
.chip.grp small { margin-left:8px; }
.keynote { margin:16px 0 0; padding:10px 14px; border-left:3px solid var(--accent); background:var(--card); font-size:14.5px; }
.cap { margin:16px 0 8px; font-size:13px; color:var(--muted); }
.misses { margin:0; padding-left:1.3em; font-size:14.5px; }
.misses li { margin:0 0 6px; }
.misses code { font:13px/1.5 ui-monospace,monospace; color:var(--ink); }
.warn { padding:10px 14px; border:1px solid #e3c49b; border-left:3px solid #c8892f; background:#fdf4e6; font-size:14px; }
.empty { margin:0; color:var(--muted); }
input.search { width:100%; max-width:34em; padding:10px 12px; border:1px solid var(--line); background:var(--card); font:inherit; font-size:14px; }
input.search:focus { outline:2px solid rgba(156,43,30,.35); outline-offset:1px; }
.match { display:block; width:100%; margin-top:-1px; padding:9px 12px; border:1px solid var(--line); background:var(--card); font:inherit; font-size:14px; text-align:left; cursor:pointer; }
.match:hover { background:#f7f2e7; }
.detail { margin-top:14px; padding:16px 18px; border:1px solid var(--line); background:var(--card); font-size:14.5px; }
.detail strong { display:block; margin-bottom:6px; }
.hit { cursor:pointer; }
/* 表 */
table.plain { width:100%; margin:0 0 22px; border:1px solid var(--line); border-collapse:separate; border-spacing:0; background:var(--card); font-size:14px; }
table.plain th { position:sticky; top:0; z-index:2; padding:10px 12px; border-bottom:1px solid var(--line); background:#efe8da; font-weight:600; text-align:left; white-space:nowrap; }
table.plain td { padding:9px 12px; border-bottom:1px solid var(--rule); vertical-align:top; }
table.plain tr:last-child td { border-bottom:0; }
table.plain tbody tr:nth-child(even) td { background:#faf7f0; }
table.plain tbody tr:hover td { background:#f4eee1; }
/* 定义 */
dl.defs { display:grid; grid-template-columns:9.5em minmax(0,1fr) 9.5em minmax(0,1fr); gap:22px 28px; margin:0; }
dl.defs dt { font-weight:600; cursor:pointer; }
dl.defs dt:hover { color:var(--accent); }
dl.defs dd { margin:0; color:var(--muted); font-size:15.5px; line-height:1.6; }
dl.defs .dimtag { display:block; margin-top:2px; font-weight:400; font-size:12px; letter-spacing:.04em; color:var(--muted); opacity:.8; }
footer { margin-top:36px; padding-top:18px; border-top:1px solid var(--line); color:var(--muted); font-size:13px; }
footer p { margin:0 0 8px; }
kbd { padding:1px 6px; border:1px solid var(--line); border-bottom-width:2px; border-radius:4px; background:var(--card); font:11px/1.6 ui-monospace,monospace; }
@media (max-width:1000px) {
  .sheet { padding:56px 24px 96px; }
  h1 { font-size:40px; }
  h2 { font-size:24px; }
  .stats, .metrics { grid-template-columns:repeat(2,1fr); }
  dl.defs { grid-template-columns:7.5em minmax(0,1fr); }
  .rail { display:none; }
  .nav { right:18px; bottom:18px; }
  .runhead { padding:14px 20px 0; }
  .more { left:20px; bottom:20px; }
}
@media print {
  body.deck { overflow:visible; }
  #deck { position:static; display:block; transform:none !important; }
  .page { width:auto; height:auto; overflow:visible; break-after:page; }
  .chrome { display:none; }
  .sheet > h2::before { display:none; }
}
"""

DECK_JS = r"""
(function () {
  var flow = document.getElementById("flow");
  var deck = document.getElementById("deck");
  if (!flow || !deck) return;
  var pages = [], page = null, sheet = null;
  Array.prototype.slice.call(flow.children).forEach(function (node) {
    var tag = node.tagName;
    if (tag === "HEADER" || tag === "SECTION" || tag === "FOOTER") {
      page = document.createElement("section");
      page.className = "page";
      sheet = document.createElement("div");
      sheet.className = "sheet";
      page.appendChild(sheet);
      deck.appendChild(page);
      pages.push(page);
      sheet.appendChild(node);
    } else if (sheet) {
      sheet.appendChild(node);
    }
  });
  flow.remove();
  document.body.classList.add("deck");
  var rail = document.getElementById("rail");
  var now = document.getElementById("now");
  var fill = document.querySelector(".chrome .bar i");
  var more = document.getElementById("more");
  var head = document.getElementById("head-title");
  var prev = document.getElementById("prev");
  var next = document.getElementById("next");
  var dots = pages.map(function (p, i) {
    var t = p.querySelector("h1, h2");
    var title = t ? t.textContent.trim() : "第 " + (i + 1) + " 页";
    var b = document.createElement("button");
    b.type = "button";
    b.title = (i + 1) + ". " + title;
    b.setAttribute("aria-label", b.title);
    b.dataset.headed = t ? "1" : "";
    b.addEventListener("click", function () { go(i); });
    rail.appendChild(b);
    return b;
  });
  var index = 0;
  function fits(p) { return p.scrollHeight <= p.clientHeight + 4; }
  // 版式按 1440x900 设计，整页跟着屏幕等比放大（1920x1080 → 1.2）
  function baseScale() {
    var w = innerWidth / 1440;
    var h = innerHeight / 900;
    return Math.max(0.8, Math.min(1.9, Math.min(w, h)));
  }
  // 放大后还装不下的页再收，收到基准的 0.55 就让它自己滚
  function autofit(p) {
    var sheet = p.firstChild;
    var base = baseScale();
    var floor = base * 0.55;
    var s = base;
    sheet.style.zoom = s.toFixed(3);
    for (var i = 0; i < 3; i++) {
      if (p.scrollHeight <= p.clientHeight + 4) return;
      s = Math.max(floor, s * (p.clientHeight - 8) / p.scrollHeight);
      sheet.style.zoom = s.toFixed(3);
    }
  }
  function autofitAll() {
    document.documentElement.style.setProperty("--chrome", Math.max(1, Math.min(1.3, baseScale())).toFixed(2));
    pages.forEach(autofit);
    if (pages[index]) more.classList.toggle("on", !fits(pages[index]));
  }
  autofitAll();
  var fitTimer = 0;
  window.addEventListener("resize", function () {
    clearTimeout(fitTimer);
    fitTimer = setTimeout(autofitAll, 150);
  });
  function go(n) {
    index = Math.max(0, Math.min(pages.length - 1, n));
    deck.style.transform = "translateX(-" + index * 100 + "vw)";
    now.textContent = index + 1 + " / " + pages.length;
    head.textContent = index === 0 || !dots[index].dataset.headed ? "" : dots[index].title.replace(/^\d+\.\s*/, "");
    dots.forEach(function (d, i) { d.classList.toggle("on", i === index); });
    fill.style.width = (index + 1) / pages.length * 100 + "%";
    prev.disabled = index === 0;
    next.disabled = index === pages.length - 1;
    var current = pages[index];
    current.scrollTop = 0;
    more.classList.toggle("on", !fits(current));
    var sec = current.querySelector("section[id]");
    if (sec) history.replaceState(null, "", "#" + sec.id);
  }
  var lock = 0;
  function flip(dir) {
    var t = Date.now();
    if (t < lock) return;
    lock = t + 560;
    go(index + dir);
  }
  prev.addEventListener("click", function () { flip(-1); });
  next.addEventListener("click", function () { flip(1); });
  document.addEventListener("keydown", function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    var k = e.key;
    if (k === "ArrowRight" || k === "ArrowDown" || k === "PageDown" || k === " ") { e.preventDefault(); flip(1); }
    else if (k === "ArrowLeft" || k === "ArrowUp" || k === "PageUp") { e.preventDefault(); flip(-1); }
    else if (k === "Home") { e.preventDefault(); go(0); lock = Date.now() + 300; }
    else if (k === "End") { e.preventDefault(); go(pages.length - 1); lock = Date.now() + 300; }
  });
  document.addEventListener("wheel", function (e) {
    var p = pages[index];
    var down = e.deltaY > 0;
    var atTop = p.scrollTop <= 1;
    var atEnd = p.scrollTop + p.clientHeight >= p.scrollHeight - 2;
    if (!((down && atEnd) || (!down && atTop))) return;
    if (Math.abs(e.deltaY) < 4) return;
    e.preventDefault();
    flip(down ? 1 : -1);
  }, { passive: false });
  var sx = 0, sy = 0, st = 0;
  document.addEventListener("touchstart", function (e) {
    sx = e.touches[0].clientX; sy = e.touches[0].clientY; st = Date.now();
  }, { passive: true });
  document.addEventListener("touchend", function (e) {
    var dx = e.changedTouches[0].clientX - sx;
    var dy = e.changedTouches[0].clientY - sy;
    if (Date.now() - st > 700) return;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) flip(dx < 0 ? 1 : -1);
  }, { passive: true });
  pages.forEach(function (p) {
    p.addEventListener("scroll", function () {
      if (p === pages[index]) more.classList.toggle("on", !fits(p));
    }, { passive: true });
  });
  var start = 0;
  if (location.hash.length > 1) {
    var id = location.hash.slice(1);
    pages.forEach(function (p, i) { if (i === 0 && p.querySelector("#" + id)) start = i; else if (p.querySelector("#" + id)) start = i; });
  }
  go(start);
  // 外层页（pipeline.html 的成图章节）靠这个翻页：deck 是固定视口，contentWindow.scrollTo 不管用。
  window.deckGo = function (id) {
    if (!id) { go(0); return true; }
    for (var i = 0; i < pages.length; i++) {
      if (pages[i].querySelector("#" + id)) { go(i); return true; }
    }
    return false;
  };
})();
"""


def render(summary: dict) -> str:
    dims = summary.get("dimensions") or []
    codes = summary.get("codes") or []
    by_dim = summary.get("by_dimension") or {}
    by_code = summary.get("by_code") or {}
    descriptions = summary.get("descriptions") or {}
    dim_rows = [(dim, by_dim.get(dim, 0), DIM_COLOR.get(dim, "#333")) for dim in dims]
    code_rows = []
    for dim, members in _pairs(summary):
        for code in members:
            code_rows.append((code, by_code.get(code, 0), DIM_COLOR.get(dim, "#333")))
    symbol_rows = [
        (item["name"], item["count"], "#2457a6")
        for item in (summary.get("symbols") or {}).get("top") or []
    ]
    findings = "".join(f"<li>{_esc(line)}</li>" for line in summary.get("findings") or [])
    dim_of = {code: dim for dim, group in (summary.get("code_groups") or {}).items() for code in group}
    defs = "".join(
        f"<dt data-code='{_esc(code)}'>{_esc(code)}<span class='dimtag'>{_esc(dim_of.get(code, ''))}</span></dt><dd>{_esc(descriptions.get(code, ''))}</dd>"
        for code in codes
    )
    rules = summary.get("rules_core") or {}
    hard = summary.get("rules_hard") or {}
    model_core = summary.get("model_core") or {}
    agree = summary.get("model_agreement") or {}
    model_only = sum((agree.get("model_only") or {}).values()) if agree else 0
    rule_only = sum((agree.get("rule_only") or {}).values()) if agree else 0
    metric_rows = [
        ("规则 · 核心句精确匹配", _pct(rules["exact_match"]) if rules else "—"),
        ("规则 · 核心句宏平均 F1", f"{rules['macro_f1']:.3f}" if rules else "—"),
        ("规则 · 难句召回（宏平均 F1）", f"{hard['macro_f1']:.3f}" if hard else "—"),
        ("字符模型 · 核心句宏平均 F1", f"{model_core['macro_f1']:.3f}" if model_core else "—"),
        ("字符模型 · 对照银标宏平均 F1", f"{agree['macro_f1']:.3f}" if agree else "尚未采样"),
        ("银标抽样 · 模型多标次数", f"{model_only:,}" if agree else "尚未采样"),
        ("银标抽样 · 规则有而模型无", f"{rule_only:,}" if agree else "尚未采样"),
    ]
    metric_html = "".join(
        f"<div class='stat'><span>{_esc(label)}</span><strong>{_esc(value)}</strong></div>"
        for label, value in metric_rows
    )
    bursts = summary.get("bursts") or {}
    burst_rows = sorted(
        ((code, bursts.get(code, 0), DIM_COLOR.get(_dim_of(summary, code), "#333")) for code in codes),
        key=lambda item: item[1],
        reverse=True,
    )
    burst_rows = [row for row in burst_rows if row[1]]
    concentration = summary.get("concentration") or {}
    conc_rows = []
    for dim, members in _pairs(summary):
        for code in members:
            info = concentration.get(code) or {}
            if info.get("videos"):
                conc_rows.append((code, float(info.get("top_share") or 0), DIM_COLOR.get(dim, "#333")))
    conc_rows.sort(key=lambda item: item[1], reverse=True)
    residue = summary.get("residue_bigrams") or []
    residue_rows = [(item["gram"], item["count"], "#7d7466") for item in residue[:16]]
    categories = (summary.get("symbols") or {}).get("by_category") or {}
    cat_rows = [(name, count, "#2f6f62") for name, count in sorted(categories.items(), key=lambda item: -item[1])]
    length = summary.get("length_coverage") or {}
    length_note = ""
    if length:
        bits = []
        for key, label in (("le4", "4 字及以内"), ("gt4", "4 字以上")):
            slot = length.get(key) or {}
            n = slot.get("n") or 0
            coded = slot.get("coded") or 0
            rate = coded / n if n else 0
            bits.append(f"{label} {coded:,}/{n:,}（{_pct(rate)}）")
        length_note = "；".join(bits)
    payload = json.dumps(
        {"descriptions": descriptions, "by_code": by_code},
        ensure_ascii=False,
    ).replace("<", "\\u003c")
    pending = summary.get("pending") or 0
    pending_note = f"<p class='warn'>清单里还有 {pending} 支视频没落盘，这页只画已经读到的部分。</p>" if pending else ""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>文脉 · 传统文化弹幕六维</title>
<style>{PAGE_CSS}
</style>
</head>
<body>
<div id="deck">
<main id="flow">
<header>
<p class="kicker">文脉 · 传统文化弹幕六维读法</p>
<h1>观众在热门片子里怎样接收传统</h1>
<p class="lead">六维十七类来自这次的码表。规则负责可解释的编码，字符模型用来对照规则还盖不住的说法。进度曲线按视频等权，避免一条超长片子淹没其他片子。</p>
{pending_note}
</header>
<div class="stats">
<div class="stat"><span>已读视频</span><strong>{summary.get('videos', 0):,}</strong></div>
<div class="stat"><span>当前池为空</span><strong>{summary.get('empty_pools', 0):,}</strong></div>
<div class="stat"><span>弹幕</span><strong>{summary.get('danmaku', 0):,}</strong></div>
<div class="stat"><span>至少落入一类</span><strong>{_pct(summary.get('coded_rate') or 0)}</strong></div>
<div class="stat"><span>多类并中</span><strong>{_pct(summary.get('multi_rate') or 0)}</strong></div>
</div>
{_title_chips(summary)}
{_group_chips(summary)}
<section>
<h2>读下来的几句</h2>
<ol class="findings">{findings}</ol>
</section>
<section id="density">
<h2>每万条弹幕里的六维</h2>
<p class="note">绝对条数会让知识认知占满横轴，传播思辨只剩一条缝。这里把每一维换成每万条弹幕里出现多少次，稀有的维度才能和常见的维度放在同一张图里读。</p>
{_per_10k(summary)}
{_per10k_note(summary)}
</section>
<section id="composition">
<h2>各组把编码用在哪里</h2>
<p class="note">每一条横条内部加总为 100%，分母是该组六个维度的命中次数，不是该组弹幕条数。一条弹幕可以同时落入多维，所以这个构成回答的是「编码落在哪些维」，不是「有多少条被编码」。</p>
{_composition(summary)}
</section>
<section id="pools">
<h2>哪些载体还拉得到弹幕</h2>
<p class="note">绿色是当前公开池里有字的视频，灰色是清单在热门线上、播放器里现在为空的视频。空池是拉到了，不是漏拉。</p>
{_pools(summary)}
</section>
<section id="signatures">
<h2>哪一类在哪一组更密</h2>
<p class="note">只画该组至少 20 条、且不低于全库 1.3 倍的二级类。倍数是该组里这一类占弹幕的比例，除以全库同一比例。读的时候和绝对条数一起看，避免小样本把倍数抬得很高。</p>
{_signatures(summary)}
</section>
<section id="stay">
<h2>停留与换维</h2>
<p class="note">停留率是相邻进度里，下一格仍然是同一维的比例，只画这一维的相邻次数不少于 30 的维度。下面只画换到另一维、且不少于 8 次的交接。知识认知停在原地时，对角线会很长；这里把「停住」和「交到别的维」拆开。</p>
{_stay(summary)}
</section>
<section id="words">
<h2>各组没被码表盖住的用词</h2>
<p class="note">从未编码、也不是纯笑声的句子里抽二字，再看某一组比其余组高多少个标准误。功能词已去掉。z 大于 2、该组至少 12 次、至少出现在 8 支视频里，并且单支视频不超过一半，才留下。一支片子反复刷的口令不会占满这一组。这是两组比例差，不是主题模型，也不把这些词补进十七类。</p>
{_group_words(summary)}
</section>
<section id="gap">
<h2>规则没标、模型标了</h2>
<p class="note">只看规则没有落入十七类、并且没有拿去训练的那一批。字符模型用团队自写句加上其余银标来训。这里的次数是模型多标，不是人工金标，也不据此改码表，除非说法本身站得住并且核心句精确匹配仍为 1。</p>
{_gap_chart(summary)}
</section>
<section id="binding">
<h2>点名某个符号时，同一条落在哪一维</h2>
<p class="note">点名本身就会落入知识认知，所以对照不是全库，而是所有点到符号的弹幕。倍数不低于 1.3、且该维至少 8 条，才算这个名字额外绑在知识认知以外的某一维上。至少 20 次点名才进入计算。</p>
{_bindings_table(summary)}
{_binding_note(summary)}
</section>
<section id="support">
<h2>稀有类的支撑</h2>
<p class="note">条数少，或没有一支片子以这一维为占优维，都不能读成观众没有这个想法。头部占比高时，这个数主要来自少数片子。</p>
{_support_table(summary)}
</section>
{starfield_section(summary)}
{_video_section(summary)}
<section>
<h2>一级维度</h2>
<p class="note">一条弹幕只要命中该维下的任一二级类，这一维就记 1 次。六个数相加可以大于已编码条数。</p>
{_hbar(dim_rows)}
</section>
<section>
<h2>十七个二级类</h2>
<p class="note">点一条可以在下面看到它的定义。颜色跟所属的一级维度相同。</p>
<div id="focus">点一条类别，这里会写出它的定义和计数。</div>
{_hbar(code_rows)}
</section>
<section>
<h2>载体分组</h2>
<p class="note">格子里是该类占该组全部弹幕的比例，不是占已编码弹幕的比例。颜色越深，这种接收越常见。</p>
{_heatmap(summary)}
{_rate_note(summary)}
</section>
<section>
<h2>相对抬升</h2>
<p class="note">格子是该组比例除以全库比例。1 表示和全库一样。高于 1 用朱色，低于 1 用青色。某一组弹幕很少时，倍数会抖，所以读的时候要同时看上一张的绝对比例。</p>
{_lift(summary)}
{_lift_note(summary)}
</section>
<section>
<h2>是不是被一支片子带起来</h2>
<p class="note">条形是这一类里，贡献最多的一支视频占了多少。接近一整条，就说明这个数主要来自头部片子，不能直接当成所有热门视频的共性。HHI 写在摘要里，页面只画头部占比。</p>
{_share_bars(conc_rows[:12])}
{_conc_note(summary)}
</section>
<section>
<h2>片内维度怎么接上</h2>
<p class="note">不少于 30 条弹幕的片子，按 20 段进度看哪一维最多，再数相邻两段的承接。行是前一段，列是下一段。对角线高，表示这一维会在片子里连着出现。</p>
{_transitions(summary)}
</section>
<section>
<h2>从片头到片尾</h2>
<p class="note">每条线是：在这个进度上，弹幕落入该维度的比例，再对片子取平均。只统计不少于 30 条弹幕的片子，避免极短视频把曲线拉歪。点图例可以只留一条线。</p>
{_lines(summary)}
</section>
<section>
<h2>文化符号点名了什么</h2>
<p class="note">点名器物、技艺、典籍、民俗、书画戏曲、文物遗址或人物。长名称优先，所以「清明上河图」不会被当成「清明」，「《大学》」也不会被学校名称里的「大学」带走。单独的「大学」「尚书」不收，避免把大学校名和兵部尚书算进典籍。</p>
{_hbar(cat_rows)}
</section>
<section>
<h2>点得最多的名字</h2>
<p class="note">按点名条数排前十六。名字本身只说明它被提到过，绑在哪一维看下一张。</p>
{_hbar(symbol_rows[:16])}
</section>
<section>
<h2>符号点名的落在哪一维</h2>
<p class="note">行是符号类别，列是一级维度。格子是同一条弹幕里点到这个类别、又落入该维的次数。颜色越深，同类点名里越集中在这一维。</p>
{_symbol_dims(summary)}
{_symbol_note(summary)}
</section>
<section>
<h2>类与类一起出现</h2>
<p class="note">对角是该类自己。其余格子是 Jaccard：两类同时出现的条数，除以至少出现其中一类的条数。</p>
{_matrix(summary)}
</section>
<section>
<h2>一起出现得比偶然更多</h2>
<p class="note">点互信息看的是「两类一起出现」是否高于各自单独出现的乘积。朱色是高于偶然，青色是低于偶然。它不代替 Jaccard：很稀有的两类只要经常绑在一起，这里也会很深。</p>
{_pmi(summary)}
</section>
<section>
<h2>弹幕形态和发送时刻</h2>
<p class="note">形态是播放器里的滚动、顶部或底部。时刻按东八区，两条线各自归一，比较的是形状，不是谁的条数更多。</p>
{_modes(summary)}
{_hours(summary)}
</section>
<section>
<h2>疑问旁边有没有补证，以及突发</h2>
<p class="note">知识疑问若与之后 5 秒内的知识补证落在同一时间窗，记一次邻近。突发看的是单个视频内部，不是把所有片子叠成一条。</p>
<p>时间窗内的知识疑问：<strong>{summary.get('qa_questions', 0):,}</strong> 条。未编码里的笑声或气氛：<strong>{_pct(summary.get('laugh_rate') or 0)}</strong>。长度：{_esc(length_note) or "—"}</p>
{_hbar(burst_rows[:12])}
</section>
<section>
<h2>码表没盖住的字</h2>
<p class="note">只从未编码、也不是纯笑声的句子里抽二字。用来看码表还缺什么，不是另一套主题模型。</p>
{_hbar(residue_rows, title="未编码里的高频二字")}
{_residue_note(summary)}
</section>
<section>
<h2>规则和字符模型</h2>
<p class="note">核心句和难句都是团队自写的，用来锁操作化定义，并公开规则盖不住的说法。真实弹幕上的模型分数只是在对照规则银标。</p>
<div class="metrics">{metric_html}</div>
{_eval_table(summary)}
{_model_misses(summary)}
</section>
<section>
<h2>十七类定义</h2>
<dl class="defs">{defs}</dl>
</section>
<section>
<h2>四条口径，带到答辩上说</h2>
<ol class="findings solo">{_closing(summary)}</ol>
{_title_chips(summary)}
{_funnel_table(summary)}
<footer>
<p>{_esc(summary.get('rights') or '')}</p>
<p>作品评价看创作质量，观看体验看加载、字幕和时长，两者分开。知识性纠错进知识补证，不进制作诟病，除非句子同时在说制作。</p>
</footer>
</section>
</main>
</div>
<script>
const DATA = {payload};
const focus = document.getElementById("focus");
function show(code) {{
  const text = (DATA.descriptions && DATA.descriptions[code]) || "";
  const count = DATA.by_code ? DATA.by_code[code] : "";
  focus.textContent = code + "：" + text + (count === "" || count === undefined ? "" : " 计数 " + count + "。");
}}
document.querySelectorAll("[data-code]").forEach((node) => {{
  node.addEventListener("click", () => show(node.getAttribute("data-code")));
}});
document.querySelectorAll(".legend").forEach((button) => {{
  button.addEventListener("click", () => {{
    const dim = button.getAttribute("data-dim");
    const lines = [...document.querySelectorAll("polyline[data-dim]")];
    const active = lines.filter((line) => line.getAttribute("data-dim") === dim);
    const solo = active.length && active.every((line) => line.style.opacity !== "0.15") && lines.some((line) => line.style.opacity === "0.15");
    lines.forEach((line) => {{
      const on = line.getAttribute("data-dim") === dim;
      line.style.opacity = solo ? "1" : (on ? "1" : "0.15");
    }});
    document.querySelectorAll(".legend").forEach((item) => {{
      item.classList.toggle("off", !solo && item.getAttribute("data-dim") !== dim);
    }});
    if (solo) document.querySelectorAll(".legend").forEach((item) => item.classList.remove("off"));
  }});
}});
</script>
<div class="chrome">
<div class="bar"><i></i></div>
<div class="runhead"><span>文脉 · 传统文化弹幕六维</span><b id="head-title"></b></div>
<div class="rail" id="rail"></div>
<div class="more" id="more">↕ 本页可滚动</div>
<div class="nav"><button type="button" id="prev" aria-label="上一页">‹</button><span id="now">1 / 1</span><button type="button" id="next" aria-label="下一页">›</button></div>
</div>
<script>{DECK_JS}</script>
</body>
</html>
"""


def render_file(summary_path: Path, out_path: Path) -> None:
    summary = json.loads(Path(summary_path).read_text(encoding="utf-8"))
    out_path = Path(out_path)
    out_path.write_text(render(summary), encoding="utf-8")
    write_views(summary, out_path.parent / "starfield")
