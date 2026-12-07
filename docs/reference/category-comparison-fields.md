# 类目对比（what-to-sell / categories-comparison）字段对应表与端点契约

> 实测时间：2026-12-07（macOS，卖家 5149811，`seller.ozon.ru` 中文界面）
> 页面：`/app/analytics/what-to-sell/categories-comparison?category=3_17027488_17028980_97886&period=week&group=group_seller`
> 证据口径：**列名取自页面 SSR 渲染的 `<th>` 原文**；**取值取自接口 JSON 与页面同屏数值逐条比对**。
> 凡未经比对验证的，本文一律标注「推断」或「未验证」，不做演绎命名。

---

## 0. ⚠️ 会员 / 权限门槛（先看这节，2026-12-07 实测）

| 项 | 门槛 | 实测表现 |
|---|---|---|
| 请求体 `is_premium: true` | **必须带**（不带/给 false 会退化） | `is_premium:false`：`group_seller` 只回 **2 行**、`group_brand` 只回 **2 行**；`true`：seller **10 行**、brand **69 行**。→ 默认一律 `true` |
| 分页 `offset` / `limit` | **premium pro 会员专属** | 普通账号传任一 → `400 {"code":3,"message":"limit and offset allowed only in seller grouping with premium pro"}`；各 group 固定条数、`has_more` 恒 `false` |
| 页面本身（A04/A04G/A09） | **不需要** `premiumContent` 订阅 | 本店 `premium/status` = `current:"NONE"`，本页三接口仍 **200 全量**（与 `/app/analytics-search/*` 需订阅不同） |
| 卖家 tab「卖家热门搜索查询」列 | 无独立端点 | 8 个候选路径全 404，要这列只能走 A05/A03 |

## 1. 端点清单（本页数据只由 3 个端点提供）

| 编号 | 方法 · 路径 | 作用 | 鉴权 | 已验证 |
|---|---|---|---|---|
| `A04` | POST `/api/site/exar-api/v2/gb/seller/metrics` | 表格本体：按 group 聚合的行集合（6 个 tab 全部来自此端点） | Seller Cookie + `x-o3-company-id` | ✅ 200 |
| `A04G` | POST `/api/site/exar-api/v2/gb/seller/graph` | 选中行的时间序列（折线图，逐日/逐月） | 同上 | ✅ 200 |
| `A09` | GET `/api/site/exar-api/v2/get_seller_tree?is_own=false&is_premium=true` | 全站类目树（页面左上「类目」下拉的选项来源） | 同上 | ✅ 200，约 1.89 MB |

公共 Host：`https://seller.ozon.ru`
必带请求头：`cookie`（**UA 必须与签发它的浏览器一致**，否则 307）、`x-o3-company-id: <公司ID>`、`x-o3-app-name: seller-ui`、`content-type: application/json`

### 1.1 已排除的候选（探测为 404，勿再猜）

`/gb/seller/filters`、`price_boundaries`、`filter_values`、`brands`、`sellers`、`clusters`、`filter_options`、`filters_meta`、
`seller_queries`、`popular_queries`、`top_queries`、`seller_search_queries`、`query_stats`、`search_queries`、`cluster_queries`、
`seller_queries_table`、`what_to_sell` → 全部 `ResourceNotFound`。

> **重要结论**：品牌下拉、卖家下拉、价格段下拉**没有独立端点**——选项直接由 `A04` 各 `group` 的行返回（`key`+`label`）。
> 卖家 tab 最后一列「卖家热门搜索查询」在 `A04` 响应里**没有对应字段**，也未找到独立端点（8 个候选名全 404）；
> 需要该信息应走搜索词链路（`A03` / `A05`），不要在 A04 上等它。

---

## 2. A04 请求契约

```jsonc
POST /api/site/exar-api/v2/gb/seller/metrics
{
  "filter": {
    "sex": [],                                   // 性别筛选，页面默认空
    "brand_ids": [],                             // 品牌过滤；实测 ["100871632"] 生效（返回该品牌的价格段行）
    "seller_ids": [],                            // 卖家过滤
    "category": {"category_type": "category3",   // category1 | category2 | category3
                 "id": 97886,                    // 注意：数字，不是 "3_17027488_..."那串
                 "is_own": false},               // true = 只看本店口径
    "price_segment": {},                         // 价格段过滤，见 2.2
    "seller_country": ""                         // 卖家国家（跨境筛选）；空串=不限
  },
  "group": "group_seller",                       // 见 2.1，决定 tab
  "period": "period_week",                       // period_week | period_month | period_quarter | period_year
  "period_slice": "slice_day",                   // 必须与 period 匹配，见 2.3
  "sort": {"direction": "direction_desc", "metric": "metric_gmv"},
  "is_premium": true
}
```

响应：`{"items":[{...15 个键...}], "has_more": false}`
（缺 `sort` 会 400，**sort 必填**。）

### 2.1 `group` 取值 ↔ 页面 tab（8 个值全部实测 200）

| `group` | 页面 tab | 实测条数（类目 97886 / week） |
|---|---|---|
| `group_category1` | 类目（一级） | 1（filter 已指定具体 category，故只回选中行） |
| `group_category2` | 类目（二级） | 1 |
| `group_category3` | 类目（三级，页面默认） | 1 |
| `group_brand` | 品牌 | 69 |
| `group_seller` | 卖家 | 10 |
| `group_price_boundary` | 价格阶段 | 30 |
| `group_source` | 销售模式 | 2（`fbs` / `fbo`） |
| `group_cluster` | 地理范围（配送集群） | 29 |

### 2.2 `filter.price_segment` 的真实形状（易踩）

* 传**金额**而不是段 key → `400 boundary from: unknown price boundary key`（实测报错原文）。
  `from`/`to` 必须是**价格段行的 `key` 字符串**。
* `key` 是按**价格升序**的段序号（本类目实测：`"1"` = 0–199 ₽、`"2"` = 200–299 ₽、`"3"` = 300–399 ₽、…、`"30"` = >100 000 ₽），
  可按整数排序，共 30 段。
* **`from` 的 key 必须 ≤ `to` 的 key**，反向 → `400 price boundary 'from' cannot be greater than 'to'`。
  注意接口默认按 `metric_gmv` 降序返回，**行顺序不是价格顺序**，先按 `int(key)` 排序再取边界。
* 区间**含两端**，且可跨多段：实测 `{from:"4", to:"9"}` 覆盖 400–1999 ₽ 共 6 段，
  `group_price_boundary` 回 6 行、`group_brand` 回 39 行，两者 `metric_gmv` 求和同为 4,554,855.35（一致，说明过滤口径正常）。
* 单段下钻（`{from:"4", to:"5"}`）时 GMV = 第 4 段 3,109,625.83 + 第 5 段 3,056,564.39 = 6,166,190.22，与两行之和吻合。

### 2.3 `period` × `period_slice` 合法组合（实测）

| `period` | 合法 `period_slice` | 实测返回 |
|---|---|---|
| `period_week` | `slice_day` | 7 个日桶 |
| `period_month` | `slice_day` | **28 个日桶** |
| `period_quarter` | `slice_week` | 周桶；`slice_day`/`slice_month` 均 400 |
| `period_year` | `slice_month` | **12 个月桶**；`slice_week` 400 |

非法组合报错原文：`{"code":3,"message":"invalid period_slice: 'slice_day' for period 'period_quarter'"}`

### 2.4 分页限制（如实记录）

`offset` / `limit` 只允许在**卖家分组 + premium pro** 使用，否则
`400 limit and offset allowed only in seller grouping with premium pro`。
本账号（5149811，`is_premium:true`）**不是 premium pro** → 各 group 只返回固定条数（见 2.1），
`has_more` 恒为 `false`；**不要假设能翻页拿全量**。需要更多卖家 → 下钻子类目。

---

## 3. 字段对应表（`items[]` 内 15 个键，全 group 通用）

> 「页面列名」= 该列出现的 tab；「含义」只写能被页面列名或数值比对支持的说法。

| API 键 | 页面列名（出现的 tab） | 类型 | 含义（有据） | 采集价值 | 数据性质 |
|---|---|---|---|---|---|
| `key` | —（行主键，不显示） | string | 该行实体 ID：类目=类目 id、品牌=品牌 id、卖家=sellerId、价格段=段序号、销售模式=fbo/fbs、集群=集群 id | join 用主键（唯一稳定键） | 来源键 |
| `label` | 类目 / 品牌 / 卖家 / 工作模式 / 商品价格 / 配送集群 | string | 该行显示名（类目名/品牌名/店铺名/价格段文案/FBS·FBO/集群名）；品牌行可为 `Бренд отсутствует`（无品牌） | 人读名；跨语言不稳定，join 只用 `key` | 观测 |
| `metric_gmv` | 订购金额（**全部 6 个 tab**） | float | 窗口内**订购金额**（₽）。实测 4746.23 ↔ 页面「4 746 ₽」 | 类目规模第一指标 | 平台统计 |
| `metric_gmv_growth` | 订单金额动态（**全部 6 个 tab**） | float | 订购金额相对上一同长窗口的**增长率 %**。实测 193.97 ↔ 页面「194%」 | 判类目冷热；新类目基数小会虚高 | 平台统计 |
| `metric_items` | 订购商品数量（**全部 6 个 tab**） | **string** | 窗口内**有订购的商品数（SKU 数）**，如 `"8175"`；需自行转 int | 供给广度；÷`metric_gmv` ≈ 单 SKU 产出 | 平台统计 |
| `metric_aiv` | 平均价格（**全部 6 个 tab**） | float | **平均价格**（₽）。实测 100.98 ↔ 页面「101 ₽」 | 价格带定位核心；是平台口径均值，不等于任一卖家成交价 | 平台统计 |
| `metric_aiv_growth` | 平均价格动态（类目 tab 有该列；其余 tab 不显示但字段存在） | float | 平均价格相对上一同长窗口的**增长率 %** | 涨价/降价趋势 | 平台统计 |
| `metric_sellers` | 卖家数量（类目/品牌/价格段/地理/销售模式 tab） | **string** | 该行范围内**卖家数**。卖家 tab 自身为 `"0"`（该分组下无意义） | 竞争密度 | 平台统计 |
| `metric_brands` | 品牌数量（类目/卖家/价格段 tab） | **string** | 该行范围内**品牌数** | 品牌集中度 | 平台统计 |
| `metric_clusters` | 集群数量（品牌/卖家 tab） | **string** | 该行涉及**配送集群数量** | 物流覆盖广度 | 平台统计 |
| `metric_buyout` | 认购份额（类目/品牌/卖家/价格段 tab） | float | **认购份额 %**（下单后实际付款提货占比）。实测 80.85 ↔ 页面「80.9%」 | 质量指标：低认购＝高退货/弃单风险 | 平台统计 |
| `metric_category_share` | 类目占比（品牌/卖家/价格段/销售模式/地理 tab） | float | 该行**占所属类目该指标的百分比**。销售模式 tab：FBS 81.36 / FBO 18.64（合计 100） | 结构占比：FBS 份额、品牌份额、价格段份额都靠它 | 平台统计 |
| `metric_leader_share` | 前 5 名卖家的份额（**仅类目 tab**） | float | 该类目**前 5 名卖家份额 %**（集中度）。实测类目行 30.24；品牌/卖家/集群/价格段/销售模式行均为 0 | 垄断度；>50% 说明头部通吃 | 平台统计 |
| `rating` | 排名位置（**仅卖家 tab**） | **string** | 卖家在该类目 GMV 榜的**排名位置**。实测 Boleqi shop `"1"` 且 `max_rating:"1638"` | 卖家实力分层 | 平台统计 |
| `max_rating` | —（不单独成列，是「排名位置」的基数） | **string** | 参与排名的**卖家总数**（分母）。非卖家分组恒为 `"0"` | 结合 `rating` 算百分位 | 平台统计 |

### 3.1 各 tab 的列 ↔ 键一一对应（页面 `<th>` 原文顺序）

| tab（`group`） | 页面列名顺序 | 对应键 |
|---|---|---|
| 类目（`group_category3`） | 类目 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 平均价格动态 · 卖家数量 · 品牌数量 · 认购份额 · 前 5 名卖家的份额 | `label` · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_aiv_growth` · `metric_sellers` · `metric_brands` · `metric_buyout` · `metric_leader_share` |
| 品牌（`group_brand`） | 品牌 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 卖家数量 · 集群数量 · 认购份额 · 类目占比 | `label` · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_sellers` · `metric_clusters` · `metric_buyout` · `metric_category_share` |
| 卖家（`group_seller`） | 卖家 · 排名位置 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 品牌数量 · 集群数量 · 认购份额 · 类目占比 · 卖家热门搜索查询 | `label` · `rating`(+`max_rating`) · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_brands` · `metric_clusters` · `metric_buyout` · `metric_category_share` · **无对应字段** |
| 价格阶段（`group_price_boundary`） | 商品价格 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 卖家数量 · 品牌数量 · 认购份额 · 类目占比 | `label` · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_sellers` · `metric_brands` · `metric_buyout` · `metric_category_share` |
| 销售模式（`group_source`） | 工作模式 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 卖家数量 · 类目占比 | `label` · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_sellers` · `metric_category_share` |
| 地理范围（`group_cluster`） | 配送集群 · 订购金额 · 订单金额动态 · 订购商品数量 · 平均价格 · 卖家数量 · 类目占比 | `label` · `metric_gmv` · `metric_gmv_growth` · `metric_items` · `metric_aiv` · `metric_sellers` · `metric_category_share` |

> 表里没出现的键（如类目 tab 无「类目占比」列）在 JSON 里**仍然存在**，只是值为 0 或不显示；
> **不要用"键是否存在"判断 tab 支持哪些列，要用本表**。

### 3.2 销售模式 tab 与 rFBS（对「FBS 份额≈跨境卖家」的准确回答）

* `group_source` 实测**只返回 2 行**：`key=fbs`（FBS）、`key=fbo`（FBO），`metric_category_share` 81.36 / 18.64。
* 页面「更多筛选条件」里的「工作模式」选项同样只有 FBO / FBS 两项。
* 因此：**该页面不下发 rFBS 单独口径**。FBS 行业务上涵盖 realFBS，但 API **无法拆分**两者；
  「FBS 份额高 ⇒ 跨境卖家多」只能作**方向性推断**，不能作为 rFBS 占比的计量结论（写报告必须标注）。

---

## 4. A04G 请求契约与响应

```jsonc
POST /api/site/exar-api/v2/gb/seller/graph
{
  "filter": { ...与 A04 相同，另加 "keys": ["97886"] },   // keys = 选中的行 key（必须在 filter 范围内）
  "metric": "metric_gmv",                                  // 同上表任一 metric_* 键
  "period": "period_week",
  "period_slice": "slice_day",
  "exclude_date_grouping": false
}
```

响应：`{"groupedMetrics":[{"key":"97886","items":[{"value":"2873290.02","date":"2026-11-30"}, ...]}]}`

* `value` 是**字符串**，需自行 float；`date` 为 `YYYY-MM-DD`（月桶为月首日）。
* `keys` 用了不在 `filter.category` 范围内的 id → 200 但 `groupedMetrics: []`（静默空包，别误判为无数据）。
* 报错 `filter_category_keys cannot be empty` 说明 `keys` 放错层级（必须在 `filter` 里，不能放顶层）。

---

## 5. A09 类目树

`GET /api/site/exar-api/v2/get_seller_tree?is_own=false&is_premium=true`

响应 `{"result":{"descriptionCategoryId":..,"Name":..,"descriptionTypeId":..,"nodes":[ ...递归... ]}}`，约 1.89 MB。
用途：批量类目分析时用它把 `category3` 名称 ↔ 数字 id 对上，避免手工拼 `3_17027488_17028980_97886` 这类路径串。

---

## 6. 前置类目分析建议取数组合（按优先级）

1. **类目规模+趋势**：`group_category3` 的 `metric_gmv` / `metric_gmv_growth`（+ `A04G` 日曲线看是否尖峰/季节性）。
2. **价格带机会**：`group_price_boundary` 的 `metric_category_share` + `metric_aiv` + `metric_buyout`，
   找「份额不低且认购率高」的空档段；再用 `filter.price_segment={from,to}` 下钻。
3. **品牌集中度**：`group_brand` 的 `metric_category_share` + `metric_brands`。
4. **跨境结构**：`group_source` 的 FBS/FBO `metric_category_share`（口径警告见 3.2）。
5. **竞争强度**：`group_category3` 的 `metric_leader_share`（前 5 份额）+ `metric_sellers`。
6. **履约质量**：`metric_buyout`（认购份额）。
7. **地理**：`group_cluster` 的 `metric_gmv`/`metric_category_share` → 决定 FBO 备货仓。

## 7. 采集实现位置

* 客户端：`ozon_seller/category_comparison.py`（`CategoryComparisonClient`，复用 `ozon_seller/api.py` 的鉴权/post 链路）
* 脚本：`scripts/collect_category_comparison.py`
* 端点登记：`ozon_endpoints.py` → `A04` / `A04G` / `A09`
