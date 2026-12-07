"""类目对比（what-to-sell / categories-comparison）采集客户端。

字段语义与请求契约见 docs/reference/category-comparison-fields.md（2026-12-07 实测）。

三个端点（本页全部数据来源）：
  * A04  POST /api/site/exar-api/v2/gb/seller/metrics   表格本体（8 个 group = 页面 6 个 tab + 类目 1/2 级）
  * A04G POST /api/site/exar-api/v2/gb/seller/graph     选中行的时间序列（逐日 / 逐月）
  * A09  GET  /api/site/exar-api/v2/get_seller_tree     全站类目树（约 1.9 MB）

复用 ozon_seller.api.SellerClient 的鉴权链（cookie+UA 绑定、307 处理、重试）。
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from .api import SellerClient

METRICS_PATH = "/api/site/exar-api/v2/gb/seller/metrics"
GRAPH_PATH = "/api/site/exar-api/v2/gb/seller/graph"
TREE_PATH = "/api/site/exar-api/v2/get_seller_tree"

APP_NAME = "seller-ui"
PAGE_TYPE = "analytics_platform"
REFERER = "/app/analytics/what-to-sell/categories-comparison"

#: page tab -> group
GROUPS = {
    "category1": "group_category1",
    "category2": "group_category2",
    "category3": "group_category3",
    "brand": "group_brand",
    "seller": "group_seller",
    "price": "group_price_boundary",
    "source": "group_source",
    "cluster": "group_cluster",
}

#: period -> 合法 period_slice（实测，见文档 2.3）
PERIOD_SLICES = {
    "period_week": ("slice_day",),
    "period_month": ("slice_day",),
    "period_quarter": ("slice_week",),
    "period_year": ("slice_month",),
}

#: 缺失的 period 简写 -> 全名
PERIODS = {
    "week": "period_week",
    "month": "period_month",
    "quarter": "period_quarter",
    "year": "period_year",
}

#: items[] 里的数值指标（其余 metric_* 是字符串计数字段）
FLOAT_METRICS = ("metric_aiv", "metric_aiv_growth", "metric_buyout",
                 "metric_category_share", "metric_leader_share", "metric_gmv",
                 "metric_gmv_growth")
INT_METRICS_STR = ("metric_items", "metric_sellers", "metric_brands",
                   "metric_clusters", "rating", "max_rating")


class CategoryComparisonError(ValueError):
    """参数非法或响应异常。"""


def build_filter(category_type: str = "category3", category_id: Optional[int] = None,
                 is_own: bool = False, brand_ids: Optional[Iterable[str]] = None,
                 seller_ids: Optional[Iterable[str]] = None,
                 price_segment: Optional[Dict[str, str]] = None,
                 seller_country: str = "", sex: Optional[Iterable[str]] = None,
                 keys: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """构造 filter。price_segment 用价格段行的 key 作边界（见文档 2.2）。"""
    f: Dict[str, Any] = {
        "sex": list(sex or []),
        "brand_ids": list(brand_ids or []),
        "seller_ids": list(seller_ids or []),
        "category": {"category_type": category_type,
                     "id": category_id, "is_own": is_own},
        "price_segment": dict(price_segment or {}),
        "seller_country": seller_country,
    }
    if keys is not None:
        f["keys"] = list(keys)
    return f


class CategoryComparisonClient:
    """类目对比页面客户端。"""

    def __init__(self, client: Optional[SellerClient] = None) -> None:
        self.client = client or SellerClient()

    # ── 内部 ───────────────────────────────────────────────────────
    def _post(self, path: str, body: Dict[str, Any]) -> Dict[str, Any]:
        return self.client.post(path, body, app_name=APP_NAME,
                                page_type=PAGE_TYPE, referer=REFERER)

    @staticmethod
    def _period(period: str) -> str:
        return PERIODS.get(period, period)

    # ── A04 ───────────────────────────────────────────────────────
    def table(self, group: str = "category3", *, period: str = "week",
              metric: str = "metric_gmv", direction: str = "direction_desc",
              price_segment: Optional[Dict[str, str]] = None,
              brand_ids: Optional[Iterable[str]] = None,
              seller_ids: Optional[Iterable[str]] = None,
              seller_country: str = "", category_type: str = "category3",
              category_id: Optional[int] = 97886, is_own: bool = False,
              period_slice: Optional[str] = None) -> Dict[str, Any]:
        """取一个 tab 的表格。返回 {"group","items","has_more",...}。

        group 接受短名（category3/brand/seller/price/source/cluster…）或原始 group_*。
        """
        g = GROUPS.get(group, group)
        per = self._period(period)
        if per not in PERIOD_SLICES:
            raise CategoryComparisonError(
                f"unknown period {period!r}; expect one of {list(PERIODS) + list(PERIOD_SLICES)}")
        slice_ = period_slice or PERIOD_SLICES[per][0]
        body = {
            "filter": build_filter(category_type, category_id, is_own,
                                   brand_ids, seller_ids, price_segment,
                                   seller_country),
            "group": g,
            "period": per,
            "period_slice": slice_,
            "sort": {"direction": direction, "metric": metric},  # 实测必填
            # ⚠️ 会员门槛：必须 true。给 false 时 seller/brand 只回 2 行（2026-12-07 实测）。
            # 注：offset/limit 仅 premium pro 可用，本客户端不翻页。
            "is_premium": True,
        }
        j = self._post(METRICS_PATH, body)
        items: List[Dict[str, Any]] = j.get("items") or []
        return {"group": g, "period": per, "period_slice": slice_,
                "metric": metric, "n": len(items),
                "has_more": bool(j.get("has_more")), "items": items}

    def all_tabs(self, *, period: str = "week", category_id: Optional[int] = 97886,
                 **kw: Any) -> Dict[str, Dict[str, Any]]:
        """依次取 8 个 group（6 tab + 类目 1/2 级），返回 {group: 结果}。"""
        out: Dict[str, Dict[str, Any]] = {}
        for short in ("category1", "category2", "category3", "brand",
                      "seller", "price", "source", "cluster"):
            out[short] = self.table(short, period=period,
                                    category_id=category_id, **kw)
        return out

    # ── A04G ──────────────────────────────────────────────────────
    def series(self, keys: Iterable[str], *, metric: str = "metric_gmv",
               group: str = "category3", period: str = "week",
               period_slice: Optional[str] = None, category_type: str = "category3",
               category_id: Optional[int] = 97886, is_own: bool = False,
               exclude_date_grouping: bool = False) -> List[Dict[str, Any]]:
        """取选中行的时间序列。keys 必须在 filter 范围内，否则静默返回空。

        返回 [{"key":..,"points":[{"date":"YYYY-MM-DD","value":float}, ...]}]
        """
        per = self._period(period)
        slice_ = period_slice or PERIOD_SLICES.get(per, ("slice_day",))[0]
        body = {
            "filter": build_filter(category_type, category_id, is_own, keys=list(keys)),
            "metric": metric,
            "period": per,
            "period_slice": slice_,
            "exclude_date_grouping": exclude_date_grouping,
        }
        j = self._post(GRAPH_PATH, body)
        out = []
        for grp in j.get("groupedMetrics") or []:
            pts = []
            for it in grp.get("items") or []:
                try:
                    v = float(it.get("value"))
                except (TypeError, ValueError):
                    v = None
                pts.append({"date": it.get("date"), "value": v})
            out.append({"key": grp.get("key"), "points": pts})
        return out

    # ── A09 ───────────────────────────────────────────────────────
    def tree(self) -> Dict[str, Any]:
        """全站类目树（约 1.9 MB），用于 category 名称 ↔ id 对照。"""
        return self.client.post(TREE_PATH, None, app_name=APP_NAME,
                                page_type=PAGE_TYPE, referer=REFERER)

    # ── 便捷：价格段下钻 ──────────────────────────────────────────
    def price_bands(self, **kw: Any) -> List[Dict[str, Any]]:
        """价格阶段行（key 即后续 price_segment 的边界）。"""
        return self.table("price", **kw)["items"]

    def drill_price_segment(self, from_key: str, to_key: str, *, group: str = "brand",
                            **kw: Any) -> Dict[str, Any]:
        """按价格段边界下钻（含两端）。"""
        return self.table(group, price_segment={"from": from_key, "to": to_key}, **kw)
