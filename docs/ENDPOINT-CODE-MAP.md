# 端点编号对照表（`p*` ↔ `A*`/`B*`/`C*`）

> 状态：v2 · 2026-11-20 · 机器可读版本见 [`ozon_endpoints.py`](../ozon_endpoints.py)（**唯一权威**，本文是它的说明书）
> 字段级释义：[`field-dictionary-endpoints.md`](field-dictionary-endpoints.md)（原始字段）/ [`field-dictionary.md`](field-dictionary.md)（落库统一字段）
> 校验：`python3 ozon_endpoints.py --check` —— 本仓代码里的 path 与登记表不一致就报错

---

## 1. 为什么有那么两套编号

| 仓库 | 编号体系 | 起因 |
|---|---|---|
| **本仓 `ozon-seller-kit`** | `p6` / `p7` / `p8` / `cjm` | 早期按**卖家后台页面位置**命名（第 6 个卡片、第 8 个页签），代码注释和脚本参数都是这套 |
| **`ozon-crawler-local`**（文档仓） | `A01` / `A03` / `A05` / `C01` … | 2026-11-05 重构为 `<通道字母><序号>`，通道按鉴权类型分（`A` 卖家 BFF、`B` 官方 API、`C` 买家前台、`D` 页面内、`E` 第三方、`F` 子服务），见 `docs/api/00-SPEC.md` §1 |
| **`ozon-crawlee`**（Jetson 采集端） | 直接沿用 `A01`… 并落成 PG 表名 `seller_a01_sku` | 它是按 crawler-local 的文档写的采集器 |
| **本仓 `collector/`**（新运行时） | `source_id`：`seller_p6` / `seller_p8` / `seller_cjm` / `buyer_search` … | 2026-11-18 引入的 Runtime 用 `source_id` 做守卫（`ALLOWED_ENDPOINTS`），和 `p*` 一样是历史名 |

**不要再新增 `p*` 编号。** 新代码一律用正式 ID；`p*` 和 `source_id` 都只作为兼容别名保留。

---

## 2. 对照表（按路径登记，不按编号猜）

`resolve()` 同时认三种写法：正式 ID、`p*` 旧编号、`collector/` 的 `source_id`。
例：`resolve("seller_p6").id == "A01"`，`resolve("p8").id == "A05"`，`resolve("buyer_detail").id == "C01"`。

| 正式 ID | 本仓编号 | crawler-local 旧名 | 方法 · 路径 | 本仓已实现 |
|---|---|---|---|---|
| `A01` | `p6` / `p6-data-v3` / `what_to_sell` | `p6-data-v3` | POST `/api/site/seller-analytics/what_to_sell/data/v3` | ✅ `scripts/collect_seller_p6.py` |
| `A03` | `p7-queries` | `p7-queries` | POST `/api/site/searchteam/Stats/queries/search/v2` | — |
| **`A03M`**（提案） | **`p7`** / `keyword_p7` | `p7-by-month` | POST `/api/site/searchteam/Stats/queries/search/by_month` | — |
| `A04` | `p3-metrics` | `p3-metrics` | POST `/api/site/exar-api/v2/gb/seller/metrics` | — |
| `A04G` | `p3-graph` | `p3-graph` | POST `/api/site/exar-api/v2/gb/seller/graph` | — |
| `A05` | `p8` / `p8-explanation-by-id` / `explainer` | `p8-explanation-by-id` | POST `/api/search-query-analytics/v2/external/explanation_by_id` | ✅ `scripts/collect_seller_p8.py` |
| `A06` | — | — | POST `/api/v1/search`（body 必带 `company_id`） | — |
| `A07` | `resolve-by-sku` | — | POST `/api/v1/seller-tree/resolve/by-sku` | — |
| **`A08`**（提案） | `cjm` / `cjm-my-products` | `p1-my-products` / `p1-cjm-analytics` | POST `/api/search-query-analytics/v1/cjm/get-seller-analytics` | ✅ `SellerClient.my_products()` |
| `C01` | `buyer-search` / `buyer-detail` / `buyer-category` | `p2-page-json` | GET `entrypoint-api.bx/page/json/v2?url=…` | ✅ `scripts/collect_buyer.py` |
| `C03` | `buyer-offers` / `other_offers` | — | GET `…url=/modal/otherOffersFromSellers?product_id=<sku>` | ✅ `BuyerClient.other_offers()` |
| `C04` | `buyer-reviews` / `sku_reviews` | — | GET `…url=/product/<sku>/reviews/?sort=<sort>` | ✅ `BuyerClient.sku_reviews()` |
| `C06` | `buyer-questions` | — | GET `…url=/product/<sku>/questions/?qsort=<sort>` | — |
| `C07` | `buyer-attributes` | — | GET `…url=/product/<sku>/?layout_container=pdpPage2column&layout_page_index=2` | ✅ `sku_detail(include_pdp2=True)` |
| `C08` | `buyer-adverts` | — | GET `…url=/search/?text=<kw>`（tile 级 `advertLite`） | ✅ `extract_skus_from_page()` |

> **提案 ID（`A03M` / `A08`）**：crawler-local 的 `INDEX.md` §4 把 `p7-by-month` 和 `p1-cjm-*` 列在「⏳ 待编号」。
> 本仓为了能落库、能 join，先给了提案 ID。**crawler-local 一旦定案，只改 `ozon_endpoints.py` 里那一行的 `id`。**

### 2.1 落到 crawlee 的 PG 表怎么对齐

| 本仓产物 | 标签 | crawlee 表 / 主键 | 注意 |
|---|---|---|---|
| `collect_seller_p6.py` → `p6-local.json` | 行内 `_endpoint: "A01"` | `seller_a01_sku`（PK 含 `snapshot_date, period, sku`） | 本仓产物无 `src_category` / `sort_key`，落库置 NULL |
| `collect_seller_p8.py` → `p8-local.jsonl` | 行内 `_endpoint: "A05"` | `seller_a05_position`（PK `snapshot_date, query, sku, page`） | 本仓 `itemsPerPage=108` 一把拿完 → `page` 恒 1；`query` 取 `kw` |
| `collect_buyer.py` → json | 顶层 `endpoints` | `items` / `pdp_aspects` | 跟卖商名录（C03）不在这两张表，crawler-local 侧为 `sku_offer_snapshot` |

> `pdp_aspects` 对应 C07（属性 short + long）；C04 评价目前两边都没落 PG 表。
> `A08`（cjm）是**本店自查**，crawlee 侧无对应表，别塞进 `seller_a01_sku`。

---

## 3. 三个必须先记住的口径差异（这才是"对不上"的真因）

### 3.1 `p7` ≠ `A03`：同家族、不同端点、不同窗口

| | 本仓 `p7` | crawler-local `A03` |
|---|---|---|
| 实际路径 | `…/Stats/queries/search/**by_month**` | `…/Stats/queries/search/**v2**` |
| 时间维度 | 整月快照（参数 `month` 取 ISO，且只接受 `[now-13月, now-1月]`） | `period` 只认 `days_7` / `days_28`（免费号 `days_28` 403） |
| 本仓实例 | 玩具类目 `keyword_p7` **9,979 词**（会员号 5149811 采的） | 单种子词 → ≤50 条长尾词 |
| 分页终点 | 翻到空页 | `len(data) < limit`（`total` 封顶 10000） |

**后果**：两边的「搜索量」不能直接比。`A03` 的 `count` 是 7 天窗口，`by_month` 是整月；
crawler-local 实测过 median 倍率 **4.06 ≈ 30/7**，说明同一批词两边数值本就差 4 倍而不是数据错。
**跨源比较前先统一窗口，或只用同端点的相对排序。**

### 3.2 `p8` 的"108 位"和 crawlee 的"Top100 两页"是同一个端点

同一路径 `explanation_by_id`，差别只在 `itemsPerPage`：

- 本仓：`itemsPerPage: "108"` `pageNumber: "1"` `onlyCurSellerItems: false` → 一次拿满 108 位
  （`data/p8-master.json` 1,642 词 × 108 = 177,063 行）
- crawler-local `A05` 文档：记的是 `itemsPerPage="100"` + 第 2 页补 8 条 → Top100 两页

两个必须注意的点：

1. **join 按 `(query, sku)` / `(query, position)` 对齐，不要按行号对齐**（一边是一页 108、一边是两页 100+8）。
2. 本仓只取第 1 页 → `position > 108` 的位置**拿不到**。A05 文档记了实测 `position` 最大到 **465** 的深词，
   所以「108 位」不是接口上限，是本仓的截断口径。要做全量榜位，改成 `itemsPerPage="100"` + 翻到 `totalPagesCount` 为止。

### 3.3 金额单位两边记录不一致（待核，别混用）

- 本仓 `docs/METHODOLOGY-VALIDATION.md`：`promotionCpcRate` 实测 0.17–7.78 **₽**
- `ozon-crawlee/collector/README.md`：「A05 金额 **CNY**（不是 RUB），随汇率浮动」

同一端点的原始值是本地化字符串（`"21,96 ₽"`），crawler-local 的 A05 文档同样记 `₽`；
只有 crawlee 的采集器/表结构（`cpc_cny` / `price_cny` + `fx_note`）按 **CNY** 落。
差异来源大概率是**店铺币种视角**或金额换算，但 crawlee 侧没留可复现对照。
**在有人补齐对照实验前：不要跨仓做金额比较，也不要把两边的 cpc 直接 join 后相减。**

---

## 4. 限流口径也不一致（采集调度别照抄）

| 端点 | 本仓实测 | crawlee 侧实测 | 结论 |
|---|---|---|---|
| `A05` / `p8` | 串行 **8.9 词/分钟**（后端 2–14 s/词）；并发 ≥2 立刻静默空包（HTTP 200 + `items: []`） | `--interval 1.2`（≈50 词/分钟），每词约 1.2 s | **冲突未解**：crawlee 更快，但没有统计空包率。要提速先用对照词验空包，别直接抄 1.2 s |
| `A01` / `p6` | 并发 3–4，≈3,300 SKU/分钟；历史上 945 请求 / 7 分钟整域 403，冷却 30–60 min | 每日 ≈185 请求（8 类目 + watchlist + 扩词），量级小得多 | 按本仓限额走更安全 |
| `A03` | `limit ≤ 50`，`offset < 10000` | 同 | 一致 |
| `C01` | 50–200 SKU/s（池化 300） | Camofox 页面内 fetch ≈1 请求/1.2–1.6 s | 买家端是 IP 维度风控，**并发越高越容易踩验证码**；crawlee 的慢是有意的 |

---

## 5. 怎么用

### 5.1 代码里

```python
from ozon_endpoints import resolve, canonical, tag

resolve("p8").id        # 'A05'
resolve("A01").kit_codes        # ('p6', 'p6-data-v3', 'what_to_sell')
resolve("A03M").path           # '…/Stats/queries/search/by_month'
canonical("p7-by-month")       # 'A03M'
tag("p6")                      # {'_endpoint': 'A01', '_endpoint_path': ..., '_endpoint_status': 'official'}
```

客户端也带端点自述：

```python
c = SellerClient()
c.explainer("сквиш")     # c.last_endpoint == 'A05'
c.what_to_sell(limit=50)  # c.last_endpoint == 'A01'

b = BuyerClient()
b.sku_detail("5527434733")   # b.endpoints_used == ['C01', 'C07']（带跟卖时 + C03）
```

### 5.2 落库 / 下游 join

采集产物已经打标，**用 `_endpoint` 当分区键**就能和 crawlee 的 PG 表对上；字段级对应关系见 §2.1。

```text
data/p6-local.json    行内 _endpoint: "A01"   → seller_a01_sku
data/p8-local.jsonl   行内 _endpoint: "A05"   → seller_a05_position（含空包行：throttled / no_data）
collect_buyer.py      顶层 endpoints: ["C01","C04","C03"] → items / pdp_aspects
```

> 注意：`my_products`（`A08`）是**本店自查**，不是竞品数据；crawlee 侧没有对应表，也别塞进 `seller_a01_sku`。

### 5.3 查表

```bash
python3 ozon_endpoints.py            # markdown 表 + 全部别名
python3 ozon_endpoints.py --json     # 给下游脚本机读
python3 ozon_endpoints.py --check    # 校验本仓代码 path 与登记表一致（CI 可挂）
```

---

## 6. 已知缺口（下一步，不是本表能解决的）

1. **本仓没有 `p7` 的 HTTP 采集脚本**（`scripts/` 只有 p6/p8）。接口已通（`limit ≤ 50`、`month` ISO、免费号 403），
   但翻页循环要自己写；`by_month` 200 页 ≈ 9,979 词 / 200 请求 / 浏览器内实测 160 s。
2. `A03M` / `A08` 两个提案 ID 需要 crawler-local 侧确认（否则两边长期各叫各的）。
3. `A04` / `A04G` / `A06` / `A07` / `C06` 本仓未实现——要用就从 crawler-local 的文档抄边界，别自己试。
4. §3.3 的金额单位、§4 的 `A05` 速率，都需要一次对照实验才能定案。
