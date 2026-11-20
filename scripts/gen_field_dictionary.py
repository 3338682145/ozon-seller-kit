#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 docs/fields.json 生成 docs/field-dictionary-endpoints.md（字段表）。

单一来源 = `docs/fields.json`；这个脚本只做渲染 + 校验，不改含义。

    python3 scripts/gen_field_dictionary.py           # 生成 md
    python3 scripts/gen_field_dictionary.py --check   # 只校验，不写文件（CI 用）

校验内容：
  1. 每个 implemented 的端点在 fields.json 里至少有一条字段
  2. endpoint 值必须是 ozon_endpoints.py 认得的 ID（或 `A|B` 并列写法）
  3. usable 只能是约定枚举
  4. 同一 (endpoint, section, field) 不重复（A01 的 items[] 与 benchmark 允许同名字段）
"""
from __future__ import annotations

import json
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ozon_endpoints import ENDPOINTS, resolve  # noqa: E402

FIELDS_JSON = ROOT / "docs" / "fields.json"
OUT_MD = ROOT / "docs" / "field-dictionary-endpoints.md"

USABLE = {
    "ok": "✅ 真值",
    "caution": "⚠️ 有值但口径有坑",
    "empty": "⬜ 恒空/null",
    "placeholder": "🚫 恒占位（0/\"0\"/-1）",
    "denied": "🔒 需会员/付费",
    "derived": "🧮 需自己算",
}


def load() -> list:
    if not FIELDS_JSON.exists():
        raise SystemExit(f"缺少 {FIELDS_JSON.relative_to(ROOT)}")
    data = json.loads(FIELDS_JSON.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("fields.json 顶层必须是数组")
    return data


def endpoint_ids(raw: str) -> list:
    """`A03|A03M` → ['A03', 'A03M']；单个也照常"""
    return [x.strip() for x in raw.split("|") if x.strip()]


def check(rows: list) -> list:
    problems: list[str] = []
    seen: set[tuple[str, str, str]] = set()

    for r in rows:
        for key in ("endpoint", "field", "label_zh", "meaning", "usable"):
            if not str(r.get(key, "")).strip():
                problems.append(f"字段 {r.get('field')!r} 缺 {key}")
        try:
            for eid in endpoint_ids(r.get("endpoint", "")):
                resolve(eid)
        except KeyError as exc:
            problems.append(str(exc))
        if r.get("usable") not in USABLE:
            problems.append(f"{r.get('endpoint')}/{r.get('field')}: usable={r.get('usable')!r} 不在枚举里")
        k = (r.get("endpoint", ""), r.get("section", ""), r.get("field", ""))
        if k in seen:
            problems.append(f"重复字段 {k[0]} / {k[1]} / {k[2]}")
        seen.add(k)

    covered: set[str] = set()
    for r in rows:
        covered.update(endpoint_ids(r.get("endpoint", "")))
    for eid, ep in ENDPOINTS.items():
        if ep.implemented and eid not in covered:
            problems.append(f"{eid}（{ep.path}）声明 implemented，但 fields.json 里没有它的字段")
    return problems


def render(rows: list) -> str:
    grouped: "OrderedDict[str, list]" = OrderedDict()
    for r in rows:
        grouped.setdefault(r["endpoint"], []).append(r)

    def order(key: str):
        first = endpoint_ids(key)[0]
        return list(ENDPOINTS).index(first) if first in ENDPOINTS else 999

    out = [
        "# 字段表（端点原始字段 → 含义 / 有值率 / 可用性）",
        "",
        "> 由 `scripts/gen_field_dictionary.py` 从 [`fields.json`](fields.json) 生成，**不要手改本文**。",
        "> 端点编号见 [`ENDPOINT-CODE-MAP.md`](ENDPOINT-CODE-MAP.md) / [`ozon_endpoints.py`](../ozon_endpoints.py)。",
        "> 统一字段命名（跨端点归一）见 [`field-dictionary.md`](field-dictionary.md)，两者分工不同：",
        "> 本文是**上游原始字段**逐条释义，那边是**落库后的统一字段**口径。",
        "",
    ]

    for key in sorted(grouped, key=order):
        eps = endpoint_ids(key)
        ep = ENDPOINTS.get(eps[0])
        title = " / ".join(f"`{e}`" for e in eps)
        out.append(f"## {title}" + (f" · {ep.method} `{ep.path}`" if ep else ""))
        if ep:
            meta = [f"通道 `{ep.channel}`", f"鉴权：{ep.auth}"]
            if ep.page_limit:
                meta.append(f"单请求上限 {ep.page_limit}")
            out.append("")
            out.append(" · ".join(meta))
            if ep.note:
                out.append(f"\n> 口径提醒：{ep.note}")
        out.append("")

        # 按 section 分组，保持 JSON 里的先后顺序
        sections: "OrderedDict[str, list]" = OrderedDict()
        for r in grouped[key]:
            sections.setdefault(r.get("section") or "—", []).append(r)
        for sec, items in sections.items():
            out.append(f"### {sec}")
            out.append("")
            out.append("| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |")
            out.append("|---|---|---|---|---|---|---|")
            for r in items:
                meaning = str(r.get("meaning", "")).replace("|", "\\|").replace("\n", " ")
                note = str(r.get("note", "")).replace("|", "\\|").replace("\n", " ")
                out.append(
                    f"| `{r['field']}` | {r.get('label_zh', '')} | {r.get('type', '')} | {meaning} | "
                    f"{r.get('value_rate', '-') or '-'} | {USABLE.get(r['usable'], r['usable'])} | {note or '—'} |"
                )
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(argv: list) -> int:
    rows = load()
    problems = check(rows)
    if problems:
        print("✗ fields.json 有问题：")
        for p in problems:
            print("  -", p)
        return 1
    md = render(rows)
    if "--check" in argv:
        print(f"✓ {len(rows)} 条字段 / {len({r['endpoint'] for r in rows})} 个端点分组，校验通过")
        return 0
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"✓ 生成 {OUT_MD.relative_to(ROOT)}：{len(rows)} 条字段")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
