#!/usr/bin/env python3
"""采集「类目对比」页数据（前置类目分析）。

用法:
    python3 scripts/collect_category_comparison.py --category 97886 --period week \
        --out out/category_97886_week.json

产出结构:
{
  "meta": {...},
  "tabs":  {"category3": {...}, "brand": {...}, ...},
  "series": {"97886": [{"date":..,"value":..}, ...]},
  "price_drill": {...}          # 最高份额价格段下钻到品牌
}
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ozon_seller.category_comparison import CategoryComparisonClient  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--category", type=int, default=97886, help="category3 数字 id")
    ap.add_argument("--category-type", default="category3",
                    choices=["category1", "category2", "category3"])
    ap.add_argument("--period", default="week",
                    choices=["week", "month", "quarter", "year"])
    ap.add_argument("--metric", default="metric_gmv")
    ap.add_argument("--out", default="")
    ap.add_argument("--no-drill", action="store_true", help="跳过价格段下钻")
    args = ap.parse_args()

    c = CategoryComparisonClient()
    res = {"meta": {"category": args.category, "category_type": args.category_type,
                    "period": args.period, "metric": args.metric,
                    "collected_at": datetime.now().isoformat(timespec="seconds")}}

    tabs = c.all_tabs(period=args.period, category_id=args.category,
                      category_type=args.category_type, metric=args.metric)
    res["tabs"] = tabs
    for k, v in tabs.items():
        print(f"{k:10s} group={v['group']:22s} n={v['n']:3d} has_more={v['has_more']}")

    # 本类目自身的时间序列
    series = c.series([str(args.category)], metric=args.metric,
                      period=args.period, category_id=args.category,
                      category_type=args.category_type)
    res["series"] = {s["key"]: s["points"] for s in series}
    print("series points:", {k: len(v) for k, v in res["series"].items()})

    # 价格段下钻：取份额最高的段（用 next 段作上界）
    if not args.no_drill:
        bands = tabs["price"]["items"]
        if bands:
            # 价格段 key 必须按数值排序：实测 from > to 会 400
            ordered = sorted(bands, key=lambda b: int(b["key"]))
            keys = [b["key"] for b in ordered]
            top = max(ordered, key=lambda r: r.get("metric_gmv") or 0)
            i = keys.index(top["key"])
            hi = keys[min(i + 1, len(keys) - 1)]
            try:
                res["price_drill"] = {
                    "band": {"from": top["key"], "to": hi, "label": top["label"]},
                    "brand": c.drill_price_segment(top["key"], hi, group="brand",
                                                   period=args.period,
                                                   category_id=args.category,
                                                   category_type=args.category_type),
                }
                print("price drill:", top["label"], "->", hi,
                      "brands:", res["price_drill"]["brand"]["n"])
            except Exception as e:  # noqa: BLE001
                print("price drill skipped:", type(e).__name__, str(e)[:120])

    out = Path(args.out or f"out/category_{args.category}_{args.period}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
