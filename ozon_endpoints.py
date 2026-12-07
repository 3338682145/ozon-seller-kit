#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""端点编号兼容层：kit 的 `p*` 编号 ↔ crawler-local / crawlee 的 `A*/B*/C*` 正式 ID。

为什么需要这层
--------------
`ozon-seller-kit`（本仓）早期按卖家后台**页面**编号：`p6` / `p7` / `p8` / `cjm`。
`ozon-crawler-local`（Jira/文档仓）与 `ozon-crawlee`（Jetson 采集端、PG 表名）在
2026-11-05 之后统一改成**通道 + 序号**：`A01` / `A03` / `A05` / `C01` …

两套编号指同一批接口，但**不是一一对应**（见 docs/ENDPOINT-CODE-MAP.md §2）：
本仓的 `p7` 实际打的是 `by_month` 月度快照，而 crawler-local 的 `A03` 是
`Stats/queries/search/v2`（7 天窗口）。所以本文件按**端点路径**登记，不按编号猜。

用法
----
    python3 ozon_endpoints.py                  # 打印映射表（markdown）
    python3 ozon_endpoints.py --json           # 机读（给下游脚本/落库）
    python3 ozon_endpoints.py --check          # 校验：本仓代码里的 path 与登记表一致

    from ozon_endpoints import resolve, tag
    resolve("p8").id                           # -> 'A05'
    resolve("A01").kit_codes                   # -> ('p6', 'p6-data-v3')
    tag("p6")                                  # -> {'_endpoint': 'A01', ...}

登记规则
--------
* `status="official"`：crawler-local `docs/api/INDEX.md` 已定的 ID，**不得改**。
* `status="proposed"`：crawler-local 尚未编号（`p1-cjm-*` / `p7-by-month`），
  本仓先给提案 ID 以便落库对齐；**crawler-local 定案后只改这里一行**。
* `implemented`：本仓是否有可直接跑的采集脚本（不是"接口能不能打"）。
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional, Tuple

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Endpoint:
    id: str                          # 正式 ID（A01 / A03M / C01 …）
    channel: str                     # A=seller BFF · B=官方 API · C=买家前台 · F=子服务
    host: str
    method: str
    path: str                        # 路径（不带 query），买家端为 entrypoint 的 url= 参数
    auth: str
    kit_codes: Tuple[str, ...] = ()  # 本仓旧编号 / 方法别名
    upstream_codes: Tuple[str, ...] = ()   # crawler-local 归档里的旧页面编号
    source_ids: Tuple[str, ...] = ()       # 本仓 collector/ 运行时的 source_id
    status: str = "official"         # official | proposed
    implemented: bool = False         # 本仓有采集脚本
    page_limit: Optional[int] = None  # 单请求硬顶（条/词/SKU）
    offset_cap: Optional[int] = None  # offset 硬顶
    doc: str = ""                    # crawler-local 文档
    note: str = ""                   # 口径差异 / 坑（一句话，细节在 map 文档）


# ── 登记表：先按正式 ID 排，proposed 的紧随其家族 ─────────────────────
_RAW = [
    Endpoint(
        id="A01", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/site/seller-analytics/what_to_sell/data/v3",
        auth="Seller Cookie(含 abt_data) + x-o3-company-id",
        kit_codes=("p6", "p6-data-v3", "what_to_sell"),
        upstream_codes=("p6-data-v3",),
        source_ids=("seller_p6",),
        implemented=True, page_limit=50,
        doc="ozon-crawler-local/docs/api/A01-seller-what-to-sell-v3.md",
        note="period 只认 monthly(28d)/weekly(7d)，其它值静默回落；filter.priceMin/brand 静默忽略；categories 必须是字符串数组",
    ),
    Endpoint(
        id="A03", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/site/searchteam/Stats/queries/search/v2",
        auth="Seller Cookie + x-o3-company-id",
        kit_codes=("p7-queries",),
        upstream_codes=("p7-queries",),
        implemented=False, page_limit=50, offset_cap=10000,
        doc="ozon-crawler-local/docs/api/A03-p7-search-queries.md",
        note="count 是 7 天窗口；period 只有 days_7/days_28 生效（days_28 免费号 403）；total 封顶 10000；text 为子串匹配",
    ),
    Endpoint(
        id="A03M", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/site/searchteam/Stats/queries/search/by_month",
        auth="Seller Cookie + x-o3-company-id（会员）",
        kit_codes=("p7", "keyword_p7"),
        upstream_codes=("p7-by-month",),
        source_ids=("seller_p7",),
        status="proposed", implemented=False, page_limit=50,
        doc="ozon-crawler-local/docs/api/A03-p7-search-queries.md §2.6",
        note="月度快照（本仓 9,979 词的来源）；字段与 A03 同 20 个，但窗口是整月，不能与 days_7 的 count 直接比；免费号 403",
    ),
    Endpoint(
        id="A04", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/site/exar-api/v2/gb/seller/metrics",
        auth="Seller Cookie + x-o3-company-id（页面预热非必需，实测纯 HTTP 直连 200）",
        kit_codes=("p3-metrics",),
        upstream_codes=("p3-metrics",),
        source_ids=("seller_cat_cmp",),
        implemented=True,
        doc="docs/reference/category-comparison-fields.md",
        note="类目对比表格：group_* 8 种（类目1/2/3级、品牌、卖家、价格段、销售模式、地理集群）；sort 必填，"
             "缺 sort 400；offset/limit 仅 premium pro 可用，故各 group 固定条数（seller 10 / brand 69 / price 30 / "
             "cluster 29 / source 2）；price_segment 用价格段行 key 且 from<=to",
    ),
    Endpoint(
        id="A04G", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/site/exar-api/v2/gb/seller/graph",
        auth="Seller Cookie + x-o3-company-id",
        kit_codes=("p3-graph",),
        upstream_codes=("p3-graph",),
        implemented=True,
        doc="docs/reference/category-comparison-fields.md",
        note="A04 的时间序列：keys 必须放在 filter 内且须在 filter.category 范围内，否则 200 但 groupedMetrics 为空；"
             "period_week/month 配 slice_day（月=28 点），quarter 配 slice_week，year 配 slice_month（12 点）",
    ),
    Endpoint(
        id="A09", channel="A", host="seller.ozon.ru", method="GET",
        path="/api/site/exar-api/v2/get_seller_tree",
        auth="Seller Cookie + x-o3-company-id",
        kit_codes=("p3-tree", "category-tree"),
        upstream_codes=("get_seller_tree",),
        implemented=True,
        doc="docs/reference/category-comparison-fields.md",
        note="全站类目树（约 1.89 MB），类目名 ↔ 数字 id 对照；query: is_own=false&is_premium=true",
    ),
    Endpoint(
        id="A05", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/search-query-analytics/v2/external/explanation_by_id",
        auth="Seller Cookie + 先 GET /app/analytics-search/search-results/explainer 预热",
        kit_codes=("p8", "p8-explanation-by-id", "explainer"),
        upstream_codes=("p8-explanation-by-id",),
        source_ids=("seller_p8",),
        implemented=True, page_limit=108,
        doc="ozon-crawler-local/docs/api/A05-p8-search-position.md",
        note="本仓 itemsPerPage=108 一次拿满，crawlee 记的是 Top100 分两页；金额单位两边记录不一致（₽ vs CNY），跨源比较前先核",
    ),
    Endpoint(
        id="A06", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/v1/search",
        auth="Seller Cookie + body 必带 company_id",
        implemented=False, page_limit=50,
        doc="ozon-crawler-local/docs/api/A06-seller-v1-search-variants.md",
        note="跨店真实变体族（variant_id/族内 skus/barcodes）；本仓的变体矩阵走 C01 webAspects，不是这条",
    ),
    Endpoint(
        id="A07", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/v1/seller-tree/resolve/by-sku",
        auth="Seller Cookie",
        kit_codes=("resolve-by-sku",),
        implemented=False, page_limit=50,
        doc="ozon-crawler-local/docs/api/A07-seller-tree-resolve-by-sku.md",
        note="SKU → description_type_id（=A01 category3Id = B10 type_id），可与 B10 join",
    ),
    Endpoint(
        id="A08", channel="A", host="seller.ozon.ru", method="POST",
        path="/api/search-query-analytics/v1/cjm/get-seller-analytics",
        auth="Seller Cookie，body 键必须蛇形 seller_id",
        kit_codes=("cjm", "cjm-my-products"),
        upstream_codes=("p1-my-products", "p1-cjm-analytics"),
        source_ids=("seller_cjm", "seller_cjm_headers"),
        status="proposed", implemented=True, page_limit=500,
        doc="ozon-crawler-local/docs/api/INDEX.md §4（p1 家族待编号）",
        note="只覆盖本店 SKU（自查，不可用于竞品）；指标是本地化字符串，随 x-o3-language 变；headers 走 ...-table-headers",
    ),
    Endpoint(
        id="C01", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=<站点路径>",
        auth="匿名会话 cookie（curl_cffi 指纹）",
        kit_codes=("buyer-search", "buyer-detail", "buyer-category", "buyer-entrypoint"),
        upstream_codes=("p2-page-json",),
        source_ids=("buyer_search", "buyer_category", "buyer_detail"),
        implemented=True,
        doc="ozon-crawler-local/docs/api/C01-buyer-entrypoint-widget.md",
        note="页面即 JSON：搜索 / 类目 / PDP 82 widgets / 店铺 33 widgets；分页必须沿 nextPage（paginator_token 会话内一次性）",
    ),
    Endpoint(
        id="C03", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=/modal/otherOffersFromSellers?product_id=<sku>&sort=price",
        auth="匿名会话 cookie",
        kit_codes=("buyer-offers", "other_offers"),
        source_ids=("buyer_offers",),
        implemented=True,
        doc="ozon-crawler-local/docs/api/C03-offers-from-sellers.md",
        note="一次返回全量跟卖商（最多 247 家）+ ОГРН/主体名；不需要翻页",
    ),
    Endpoint(
        id="C04", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=/product/<sku>/reviews/?sort=<sort>",
        auth="匿名会话 cookie",
        kit_codes=("buyer-reviews", "sku_reviews"),
        source_ids=("buyer_reviews",),
        implemented=True, page_limit=30,
        doc="ozon-crawler-local/docs/api/C04-buyer-reviews.md",
        note="一页 30 条，第 1 页就带完整 nextPage；score_asc 直接置顶 1 星",
    ),
    Endpoint(
        id="C06", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=/product/<sku>/questions/?qsort=<sort>",
        auth="匿名会话 cookie",
        kit_codes=("buyer-questions",),
        implemented=False, page_limit=10,
        doc="ozon-crawler-local/docs/api/C06-buyer-questions.md",
        note="游标翻页，第 1 页游标只在 HTML 里（与 C04 相反）；本仓未实现",
    ),
    Endpoint(
        id="C07", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=/product/<sku>/?layout_container=pdpPage2column&layout_page_index=2",
        auth="匿名会话 cookie",
        kit_codes=("buyer-attributes",),
        implemented=True,
        doc="ozon-crawler-local/docs/api/C07-buyer-attributes.md",
        note="short + long 合计 = totalCount；旧解析器只读 short 会少几条（本仓 sku_detail(include_pdp2=True) 已覆盖）",
    ),
    Endpoint(
        id="C08", channel="C", host="www.ozon.ru", method="GET",
        path="/api/entrypoint-api.bx/page/json/v2?url=/search/?text=<kw> 或 /category/<path>/",
        auth="匿名会话 cookie",
        kit_codes=("buyer-adverts",),
        implemented=True,
        doc="ozon-crawler-local/docs/api/C08-buyer-adverts.md",
        note="tile 级 advertLite 令牌（令牌不可解，存在≠付费）；本仓 extract_skus_from_page 已带 ad 标记",
    ),
]

ENDPOINTS: Dict[str, Endpoint] = {e.id: e for e in _RAW}


def _build_aliases() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for ep in ENDPOINTS.values():
        keys = {ep.id, ep.id.lower(), *ep.kit_codes, *ep.upstream_codes, *ep.source_ids}
        for k in keys:
            k_norm = k.strip().lower()
            if k_norm in out and out[k_norm] != ep.id:
                raise ValueError(f"别名冲突：{k!r} → {out[k_norm]} / {ep.id}")
            out[k_norm] = ep.id
    return out


ALIASES: Dict[str, str] = _build_aliases()


def canonical(name: str) -> str:
    """把任意旧编号/别名归一成正式 ID。认不出就抛 KeyError。"""
    key = str(name).strip().lower()
    if key in ALIASES:
        return ALIASES[key]
    raise KeyError(
        f"未知端点编号 {name!r}；已知："
        + ", ".join(sorted(ENDPOINTS))
        + "（别名见 python3 ozon_endpoints.py）"
    )


def resolve(name: str) -> Endpoint:
    """编号/别名 → Endpoint 对象。"""
    return ENDPOINTS[canonical(name)]


def tag(name: str, **extra) -> Dict[str, str]:
    """落库/输出用的端点元数据：把行数据挂到正式 ID 上，下游按 ID join。"""
    ep = resolve(name)
    meta = {"_endpoint": ep.id, "_endpoint_path": ep.path, "_endpoint_status": ep.status}
    meta.update({k: str(v) for k, v in extra.items()})
    return meta


# ── 自检：本仓代码里的 path 必须与登记表一致（防两边再飘）──────────────
def check() -> list:
    """返回问题列表；空列表 = 一致。不联网。"""
    problems = []

    # 1) 编号/别名唯一
    ids = [e.id for e in ENDPOINTS.values()]
    if len(ids) != len(set(ids)):
        problems.append("端点 ID 重复")
    try:
        _build_aliases()
    except ValueError as exc:
        problems.append(str(exc))

    # 2) 卖方包里的 path 常量
    sys.path.insert(0, str(ROOT))
    try:
        from ozon_seller import api as sapi
    except Exception as exc:  # noqa: BLE001
        problems.append(f"导入 ozon_seller.api 失败：{exc}")
        sapi = None
    if sapi is not None:
        want = {
            "A01": sapi.WHAT_TO_SELL,
            "A05": sapi.EXPLAINER,
            "A08": sapi.CJM_ANALYTICS,
            "A08#headers": sapi.CJM_HEADERS,
        }
        for code, path in want.items():
            ep = ENDPOINTS[code.split("#")[0]]
            base = ep.path.split("?")[0]
            if code.endswith("#headers"):
                if "get-seller-analytics" not in path:
                    problems.append(f"A08 headers 路径异常：{path}")
            elif path != base:
                problems.append(f"{code} path 不一致：代码 {path} ≠ 登记 {base}")

    # 3) 买方包里的路径片段（买方用 f-string 拼，只能查片段；
    #    不 import ozon_buyer：它依赖 curl_cffi，未装时会 sys.exit，自检不应该被依赖卡住）
    src = ""
    for name in ("api.py", "collector.py"):
        f = ROOT / "ozon_buyer" / name
        if f.exists():
            src += f.read_text(encoding="utf-8")
    if not src:
        problems.append("ozon_buyer/ 下找不到 api.py / collector.py")
    else:
        # 买家端路径分散在 api.py（C01/C03/C07）与 collector.py（C04），所以合并扫描
        fragments = {
            "C01": "/api/entrypoint-api.bx/page/json/v2",
            "C03": "otherOffersFromSellers",
            "C04": "/reviews/",
        }
        for code, frag in fragments.items():
            if frag not in src:
                problems.append(f"{code} 路径片段 {frag!r} 在 ozon_buyer/ 里找不到")

    # 4) 本仓宣称 implemented 的端点，必须有对应脚本或方法
    script_map = {
        "A01": ROOT / "scripts" / "collect_seller_p6.py",
        "A05": ROOT / "scripts" / "collect_seller_p8.py",
        "C01": ROOT / "scripts" / "collect_buyer.py",
    }
    for code, p in script_map.items():
        if not p.exists():
            problems.append(f"{code} 声明 implemented，但缺脚本 {p.relative_to(ROOT)}")
    return problems


def _table() -> str:
    rows = [
        "| 正式 ID | 通道 | 本仓编号 | 本仓 source_id | crawler-local 旧名 | 方法 · 路径 | 本仓已实现 | 状态 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for ep in ENDPOINTS.values():
        rows.append(
            f"| `{ep.id}` | {ep.channel} | {', '.join(ep.kit_codes) or '—'} | "
            f"{', '.join(ep.source_ids) or '—'} | {', '.join(ep.upstream_codes) or '—'} | "
            f"{ep.method} `{ep.path}` | "
            f"{'✅' if ep.implemented else '—'} | {ep.status} |"
        )
    return "\n".join(rows)


def _main(argv: list) -> int:
    if "--json" in argv:
        print(json.dumps({e.id: {
            "channel": e.channel, "host": e.host, "method": e.method, "path": e.path,
            "auth": e.auth, "kit_codes": list(e.kit_codes),
            "upstream_codes": list(e.upstream_codes), "source_ids": list(e.source_ids),
            "status": e.status,
            "implemented": e.implemented, "page_limit": e.page_limit,
            "offset_cap": e.offset_cap, "doc": e.doc, "note": e.note,
        } for e in ENDPOINTS.values()}, ensure_ascii=False, indent=2))
        return 0
    if "--check" in argv:
        problems = check()
        if problems:
            print("✗ 端点登记与本仓代码不一致：")
            for p in problems:
                print(f"  - {p}")
            return 1
        print(f"✓ {len(ENDPOINTS)} 个端点登记与代码一致"
              f"（official {sum(1 for e in ENDPOINTS.values() if e.status == 'official')} / "
              f"proposed {sum(1 for e in ENDPOINTS.values() if e.status == 'proposed')}）")
        return 0
    print(_table())
    print("\n别名：" + "  ".join(f"{k}→{v}" for k, v in sorted(ALIASES.items())))
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
