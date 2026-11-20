# 字段表（端点原始字段 → 含义 / 有值率 / 可用性）

> 由 `scripts/gen_field_dictionary.py` 从 [`fields.json`](fields.json) 生成，**不要手改本文**。
> 端点编号见 [`ENDPOINT-CODE-MAP.md`](ENDPOINT-CODE-MAP.md) / [`ozon_endpoints.py`](../ozon_endpoints.py)。
> 统一字段命名（跨端点归一）见 [`field-dictionary.md`](field-dictionary.md)，两者分工不同：
> 本文是**上游原始字段**逐条释义，那边是**落库后的统一字段**口径。

## `A01` · POST `/api/site/seller-analytics/what_to_sell/data/v3`

通道 `A` · 鉴权：Seller Cookie(含 abt_data) + x-o3-company-id · 单请求上限 50

> 口径提醒：period 只认 monthly(28d)/weekly(7d)，其它值静默回落；filter.priceMin/brand 静默忽略；categories 必须是字符串数组

### items[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `sku` | SKU 标识 | string | 单个 SKU 的业务主键 | 50/50 | ✅ 真值 | 查询用 filter.sku / filter.skus；批量只返回有销量的 SKU，返回条数可能少于请求，必须按 sku 做 left join |
| `variantId` | 变体 ID | string | 变体唯一 ID | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `name` | 商品名称 | string | 商品标题 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `skuName` | SKU 名称 | string | SKU 维度名称 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `photo` | 主图 URL | string | 商品主图链接 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `link` | 商品链接 | string | 商品 PDP 链接 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `brand` | 品牌名 | string | 品牌名称 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `brandId` | 品牌 ID | string | 品牌 ID | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `article` | 货号 | string | 卖家商品货号 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `category1` | 一级类目名 | string | 一级类目名称 | 50/50 | ✅ 真值 | doc 只列了 category1 / category3 的名称，没有 category2 名称字段（只有 category2Id） |
| `category3` | 三级类目名 | string | 三级（叶子）类目名称 | 50/50 | ✅ 真值 | filter.categories 只认叶子 type_id（即三级），传一级/二级 ID 返回 0 条 |
| `category1Id` | 一级类目 ID | string | 一级类目 type_id | 50/50 | ✅ 真值 | 类目树 29 → 617 → 9144 types |
| `category2Id` | 二级类目 ID | string | 二级类目 type_id | 50/50 | ✅ 真值 | doc 未给逐字段解释，按字段名推断(E3) |
| `category3Id` | 三级类目 ID | string | 三级（叶子）类目 type_id | 50/50 | ✅ 真值 | filter.categories 唯一认可的筛选值 |
| `sellerName` | 卖家名称 | string | 卖家/店铺名称 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `salesSchema` | 发货模式 | string | 发货/销售模式（FBO/FBS/rFBS 等） | 50/50 | ✅ 真值 | filter.salesSchema 静默忽略（传了不报错、结果不变），不能用它筛 |
| `sources` | 来源标识 | string | 商品来源/渠道标识 | 50/50 | ✅ 真值 | doc 未给逐字段解释（整行仅标注有值率与“全部可直接用”），含义按字段名推断(E3) |
| `bin` | 分箱号 | string | 仓储 bin 分箱标识 | 50/50 | ✅ 真值 | doc 未给解释，按字段名推断(E3) |
| `sellerId` | 卖家 ID | string | 卖家 ID；字符串 "0" 表示 Ozon 直供(1P) | 26/50 | ⚠️ 有值但口径有坑 | **"0" = Ozon 直供(1P)**，不是普通卖家，是判断自营/三方的唯一可靠依据；1P 在 nullableCreateDate/stock/sumItemsInStock 上结构性缺失（换 period/端点都补不回来）；字符串类型 |
| `volume` | 商品体积 | unknown(E3) | 商品体积 | 49/50 | ✅ 真值 | 只有体积，**没有重量**（无重量字段） |
| `soldCount` | 销量 | string | 统计周期内销量（period 决定窗口） | 50/50 | ✅ 真值 | 字符串，参与运算前必须 int()；gmvSum ≈ soldCount × avgPrice |
| `gmvSum` | GMV 总额 | number | 周期内成交总额 | 50/50 | ✅ 真值 | gmvSum = soldCount × avgPrice（实测误差 <4₽），与 soldCount/avgPrice 冗余 |
| `soldSum` | 销售额合计 | unknown(E3) | 周期内销售额合计 | 50/50 | ✅ 真值 | doc 未给逐字段解释；与 gmvSum/soldCount/avgPrice 三者冗余 |
| `avgGmv` | 件均 GMV | unknown(E3) | 单件平均 GMV | 50/50 | ✅ 真值 | doc 未给逐字段解释，按字段名推断(E3) |
| `salesDynamics` | 销量环比 | unknown(E3) | 销量环比变化（%） | 49/50 | ✅ 真值 | 环比 %，百分数口径；doc 未给逐字段解释，按字段名推断(E3) |
| `avgGmvOnAccDays` | 日均 GMV（有货日） | unknown(E3) | 按有货天数平均的 GMV | 25/50 | ⚠️ 有值但口径有坑 | **仅第三方有值**，1P 无值 |
| `avgOrdersOnAccDays` | 日均订单（有货日） | unknown(E3) | 按有货天数平均的订单数 | 25/50 | ⚠️ 有值但口径有坑 | **仅第三方有值**，1P 无值 |
| `sumMissedGmv` | 错失 GMV | unknown(E3) | 缺货等原因错失的 GMV 合计 | 1/50 | ⬜ 恒空/null | 几乎恒空（仅 1/50）。**别把它当可用字段做功能**；sort.key 的 sum_missed_gmv_desc 仍可排序 |
| `eventsCount` | 促销事件数 | string | 参与的促销活动数量 | 45/50 | ✅ 真值 | 字符串，参与运算前必须 int() |
| `views` | 曝光数 | unknown(E3) | 商品曝光量 | 50/50 | ✅ 真值 | — |
| `qtyViewPdp` | PDP 访问量 | unknown(E3) | 商品详情页访问量 | 50/50 | ✅ 真值 | — |
| `sessionCount` | 会话数 | string | 周期内会话数 | 50/50 | ✅ 真值 | 字符串，参与运算前必须 int() |
| `sessionCountSearch` | 搜索会话数 | unknown(E3) | 来自搜索的会话数 | 50/50 | ✅ 真值 | — |
| `convToCart` | 曝光→加购转化率(%) | number | 加购类转化率 | 50/50 | ✅ 真值 | **百分数数值：0.173 表示 0.173%，不要再 ×100**；convToCart ≈ convViewToPdp × pdpToCartConversion / 100（误差<3%）；实测 p50 0.350 / max 2.970 |
| `convToCartPdp` | PDP 加购转化率(%) | number | 详情页加购类转化率 | 50/50 | ✅ 真值 | 百分数数值，不 ×100 |
| `convToCartSearch` | 搜索加购转化率(%) | number | 搜索流量加购类转化率 | 50/50 | ✅ 真值 | 百分数数值，不 ×100 |
| `pdpToCartConversion` | 详页→加购转化率(%) | number | 详情页访问转加购的比率 | 50/50 | ✅ 真值 | 百分数数值：0.250–22.150，p50 5.450；不 ×100 |
| `convViewToOrder` | 曝光→下单转化率(%) | number | 曝光转下单的比率 | 50/50 | ✅ 真值 | 百分数数值：0.006–0.672，p50 0.083；÷(soldCount/views) 中位数 99.49≈100，257/257 自证为百分数；不 ×100 |
| `convViewToPdp` | 曝光→详页转化率(%) | number | 曝光转详情页的比率 | 50/50 | ✅ 真值 | **2026-10-27 记为恒空，2026-11-04 实测已有真值**（4.595 / 11.094 / 8.912…），1P 与 3P 都有；百分数不 ×100 |
| `drr` | 推广费占 GMV 比(%) | number | 广告/推广费用占 GMV 的比例 | 42/50（自营 16/24，三方 26/26） | ✅ 真值 | 百分比数值（0.03~18.37 连续分布，7.18 表示 7.18%），**不要再 ×100**；利润公式必须用它；1P 语义是否真为广告占比待核 |
| `daysInPromo` | 促销天数 | unknown(E3) | 促销天数 | 20~21/50 | ⚠️ 有值但口径有坑 | 只对参加活动的第三方有值，1P 与未参加活动的 3P 一律占位 |
| `promoRevenueShare` | 活动收入占比 | unknown(E3) | 活动收入占比 | 20~21/50 | ⚠️ 有值但口径有坑 | 只对参加活动的第三方有值，1P 与未参加活动的 3P 一律占位 |
| `discount` | 折扣 | unknown(E3) | 折扣 | 20~21/50 | ⚠️ 有值但口径有坑 | 只对参加活动的第三方有值，1P 与未参加活动的 3P 一律占位 |
| `meanPriceDiscount` | 平均折扣价 | unknown(E3) | 平均折扣价 | 20~21/50 | ⚠️ 有值但口径有坑 | 只对参加活动的第三方有值，1P 与未参加活动的 3P 一律占位 |
| `daysWithTrafarets` | 广告在投天数 | unknown(E3) | 当天是否有「трафареты」广告在投（Ozon 付费推广）的天数 | 20~21/50 | ⚠️ 有值但口径有坑 | **不是促销天数**：是广告在投天数；实测 1–28 整数天，与 daysInPromo 各自独立（50 条里 6 条只有 traf、5 条只有 promo、仅 1 条相等）；有值率 doc 标“同上”= 20~21/50 |
| `stock` | 库存数 | string | 当前可售库存 | 26/27 三方真值；1P 恒占位 "0" | ⚠️ 有值但口径有坑 | **只有第三方有库存数**；1P 的 "0" 是占位不是真零（同一时刻 PDP 返回 isAvailable=true）；字符串，需 int() 后再用 |
| `accessibilityByDays` | 可售天数 | unknown(E3) | 按当前销量估算的可售天数 | 26/27 三方；1P 占位 | ⚠️ 有值但口径有坑 | 仅第三方真值，1P 恒占位 |
| `fbsStock` | FBS 库存 | unknown(E3) | FBS 库存（当前库存/可售状态） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `fboStock` | FBO 库存 | unknown(E3) | FBO 库存（当前库存/可售状态） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `cbStock` | 跨境库存 | unknown(E3) | 跨境库存（当前库存/可售状态） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `retailStock` | 零售库存 | unknown(E3) | 零售库存（当前库存/可售状态） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `accessibility` | 可售性 | unknown(E3) | 可售性（当前库存/可售状态） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `avgDeliveryDays` | 平均配送天数 | unknown(E3) | 平均配送时长（天） | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 字段存在但恒为占位（`0`/`-1`），**不可用** |
| `sumItemsInStock` | 库存件数合计 | string | 在库件数合计 | 0/50 真值（50/50 返回字符串 "0"） | 🚫 恒占位（0/"0"/-1） | **恒占位字符串 "0"，不是 null**；任何“可售天数”功能落不了地 |
| `daysInStock` | 在库天数 | string | 商品在库天数 | 0/50 真值（50/50 返回字符串 "0"） | 🚫 恒占位（0/"0"/-1） | **恒占位字符串 "0"，不是 null** |
| `avgDeliveryTime` | 平均配送时间 | unknown(E3) | 平均配送时间 | 0/50 真值（50/50 返回 -1） | 🚫 恒占位（0/"0"/-1） | 恒占位 `-1`，不可用 |
| `avgPrice` | 平均价格 | number | 周期内平均售价 | 50/50 | ✅ 真值 | gmvSum ≈ soldCount × avgPrice（误差<4₽） |
| `minSellerPrice` | 最低卖家价 | number | 最低卖家价 | 50/50 | ✅ 真值 | **monthly 即真值**（实测 monthly 首值 266.7 / 95.65 / 2648.2，50 条 0 个占位 `1`）——旧记录“monthly 恒占位 1、仅 weekly 真值”已被 2026-11-04 实测推翻；若仍遇 `1` 按缺值处理 |
| `rating` | 评分 | number | 商品评分（如 4.9） | 50/50 | ✅ 真值 | 1P 与 3P 都有真值；2026-10-27 曾记恒空，11-04 修正——不需要为评分走前台端点 |
| `reviews` | 评论数 | number | 累计评论数（如 131221） | 50/50 | ✅ 真值 | 1P 与 3P 都有真值；2026-10-27 曾记恒空，11-04 修正 |
| `blockedBySeller` | 卖家自屏蔽 | boolean | 是否被卖家自行屏蔽 | 25/50 | ⚠️ 有值但口径有坑 | 仅第三方有值；1P 恒 `false` |
| `nullableRedemptionRate` | 结单率(%) | number | 结单（核销）率 | 27/50 | ⚠️ 有值但口径有坑 | 结单率，**仅第三方**有值；百分数口径（p50 = 80.3 表示 80.3%），不 ×100 |
| `nullableCreateDate` | 上架时间 | string | 商品上架时间 | 27/50 | ⚠️ 有值但口径有坑 | 仅第三方有值；**1P 为 `null`**（结构性缺失，换 period/端点/出口都补不回来） |
| `promotionEnabled` | 促销开关 | boolean | 是否处于促销开启状态 | 38/50（boolean） | ✅ 真值 | 2026-11-04 新发现，旧文档漏收的**第 67 个字段** |
| `localIndex` | 本地化指数 | unknown(E3) | 本地化指数 | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 恒为占位 `0` |
| `blockedAsYourGood` | 重复铺货屏蔽 | boolean | 是否因与本店其他商品重复被屏蔽 | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 恒为占位 `false` |
| `isSuper` | 超级商品标记 | boolean | 是否超级商品 | 0/50 真值 | 🚫 恒占位（0/"0"/-1） | 恒为占位 `false` |

### root

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `totals` | 结果总数（封顶 1000） | string | 满足筛选条件的商品总数 | doc 未给（实测 46 显示 46，大类一律 1000） | ⚠️ 有值但口径有坑 | **字符串** `"1000"`，不是 int，直接比大小会出错；封顶 1000，`int(totals)==1000` 时无法区分“正好 1000”与“超过 1000 被截” |
| `updateDate` | 数据更新时间 | string | 本批数据的更新时间 | doc 未给 | ⚠️ 有值但口径有坑 | 格式 `"2026-10-29 03:34:10"`；**时区未验证**（莫斯科/UTC 待定） |

### benchmark

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `gmvSum` | 类目均值·GMV 总额 | unknown(E3) | GMV 总额 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | doc 称 benchmark 共 28 个字段，但只列名 13 个（其余以 … 省略）；§6 明确「含义未逐个验证」 |
| `salesDynamics` | 类目均值·销量环比 | unknown(E3) | 销量环比 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；百分数口径 |
| `soldCount` | 类目均值·销量 | unknown(E3) | 销量 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上 |
| `avgGmv` | 类目均值·件均 GMV | unknown(E3) | 件均 GMV 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上 |
| `sumMissedGmv` | 类目均值·错失 GMV | unknown(E3) | 错失 GMV 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；items 侧该字段几乎恒空，benchmark 侧是否有值未验证 |
| `nullableRedemptionRate` | 类目均值·结单率(%) | number | 结单率(%) 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；百分数口径 |
| `accessibility` | 类目均值·可售性 | unknown(E3) | 可售性 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；items 侧该字段恒占位，benchmark 侧是否有值未验证 |
| `avgGmvOnAccDays` | 类目均值·有货日均 GMV | unknown(E3) | 有货日均 GMV 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上 |
| `avgOrdersOnAccDays` | 类目均值·有货日均订单 | unknown(E3) | 有货日均订单 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上 |
| `avgDeliveryDays` | 类目均值·平均配送天数 | unknown(E3) | 平均配送天数 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；items 侧该字段恒占位，benchmark 侧是否有值未验证 |
| `sessionCountSearch` | 类目均值·搜索会话数 | unknown(E3) | 搜索会话数 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上 |
| `convToCartSearch` | 类目均值·搜索加购转化率(%) | number | 搜索加购转化率(%) 的类目均值 | doc 未给 | ⚠️ 有值但口径有坑 | 同上；百分数口径，不 ×100 |
| `convViewToOrder` | 类目均值·曝光→下单转化率(%) | number | 曝光→下单转化率(%) 的类目均值 | doc 未给 | ✅ 真值 | doc 明确 benchmark 类目基准直接送、不用自己算；量纲表实测 p50 = 0.0657，单位 %（百分数数值不 ×100）；用途：选品阈值宜按「高于 benchmark」判（该词池 162/257 命中） |

## `A03` / `A03M` · POST `/api/site/searchteam/Stats/queries/search/v2`

通道 `A` · 鉴权：Seller Cookie + x-o3-company-id · 单请求上限 50

> 口径提醒：count 是 7 天窗口；period 只有 days_7/days_28 生效（days_28 免费号 403）；total 封顶 10000；text 为子串匹配

### 顶层

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `data` | 词条数组 | array | 本次返回的词条数组，长度 ≤ limit。 | 100% | ✅ 真值 | data==[] 且 total==0 时「组名拼错」与「真无匹配」返回同一份 38 字节响应（sha256 e2214029ea6f…），不可区分；翻页结束的唯一判据是 len(data) < limit，而不是 data==[]。 |
| `offset` | 偏移量回显 | int | 回显请求里的 offset。 | 100% | ✅ 真值 | 请求侧 offset 硬顶 10000（10001 → 400 code 3）；offset=9999 仍能取到 1 条只代表「窗口到头」不代表数据到头；offset 与 total 同为 10000 时容易误判「已拿全」。 |
| `total` | 命中词数 | int | 当前查询命中的词数，封顶 10000。 | 100% | ⚠️ 有值但口径有坑 | 是「命中数」与「封顶值」的混合体：total==10000 只表示 ≥10000（text="антистресс" + limit=1 仍返回 10000），total<10000 才是真值；空 text 下 total 是该 group 自己的词表规模（基线 9942 → Детские товары 9975 → Электроника 9958），不能用来比大小判断过滤命中；单排序维度 offset 0–9999 最多 10000 条，真实词量远超（合并去重 36,776）。 |

### data[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `query` | 搜索查询 | string | 搜索词本身。 | 100% | ✅ 真值 | x-o3-language: zh-Hans 下响应里的 query 仍为俄文（50/50），不要期待本地化；对应请求参数 text（子串匹配）。 |
| `count` | 搜索查询热门度（搜索量） | int | 该词被搜索的次数/规模，三个占比字段的共同分母。 | 100%（50 条范围 501–46927） | ✅ 真值 | period 是假参数（days_7/week/month/days_14 四值同 sha256），窗口无法由响应自证；经 9,144 词对照月度快照定案 = 7 天独立买家数（median 倍率 4.06 ≈ 30/7）；没有同窗口就不能跨源比（B01 /v1/analytics/data、C01 展示数据），唯一可用口径是同端点同一天同一 period 值内部的相对排序。 |
| `ord` | 下单的独立买家数（实为订单数） | int | 该词带来的下单量。 | 100%（50 条范围 16–2822） | ⚠️ 有值但口径有坑 | 口径未定案（E3）：ord/count×100=6.01% 与 searchUsersToOrdUsers=4.54% 不等，50 条比值 0.999~1.589、中位 1.195（非固定倍数，排除舍入）；推断 ord 是订单数、不是下单人数；要下单人数用 count × searchUsersToOrdUsers ÷ 100。 |
| `gmv` | 根据该搜索请求已订购金额 | int | 该词带来的 GMV（₽，整数）。 | 100%（50 条范围 4557–647215） | ✅ 真值 | 单位 ₽、整数；利润/价格带计算要用 gmv/ord，不要用 avgCaRub 替代。 |
| `ca` | 添加到购物车的转化率 | float | 加购率，恒等于 uniqQueriesWCa / count × 100。 | 100%（50 条范围 12.76–49.41） | ✅ 真值 | 是百分数不是小数比例（21.93 表示 21.93%）；分子/count×100 保留 1 位小数，50 行最大偏差 0.0049、会员批 500 行 0.0050；会员批里同一个 ca 出现 19(int) 与 57.34(float)，是 float64 最短表示，落库一律按 float，禁止 isinstance(x,int) 分流或 int() 截断。 |
| `uniqQueriesWCa` | 加入购物车 | int | 有加购行为的买家数。 | 100%（50 条范围 66–10290） | ✅ 真值 | 是 ca 的分子；与 ca 的自洽关系 10290/46927×100=21.93。 |
| `searchUsersToOrdUsers` | 订单转化率 | float | 搜索→下单转化率（%）。 | 100%（50 条范围 2.23–28.55） | ⚠️ 有值但口径有坑 | 是百分数；不等于 ord/count（антистресс：4.54% vs 2822/46927=6.01%，反例已排除），不能拿 ord/count 代替；doc 未说明其精确分子，只有「下单人数 ≈ count × 该值 ÷ 100」的推算口径。 |
| `itemsViews` | 展示的商品数量 | int | 该词结果页展示的商品数量。 | 100%（50 条范围 24–96） | ✅ 真值 | — |
| `uniqSellers` | 竞争对手（涉及卖家数） | int | 该词下涉及的卖家数，用作竞争度。 | 100%（50 条范围 15–51） | ✅ 真值 | — |
| `usersWithoutInterectionCount` | 无操作查询数 | int | 搜索后无互动的次数。 | 100%（108–17366） | ✅ 真值 | 是 usersWithoutInterectionShare 的分子，同分母 count。 |
| `usersWithoutInterectionShare` | 无操作查询份额 | float | 无互动占比 %，= usersWithoutInterectionCount / count × 100。 | 100%（17.9–49.1） | ✅ 真值 | 百分数（37 表示 37%，不是 0.37）；保留 1 位小数（37.01 → 37），50 行最大偏差 0.050；小比值会被量化到 0.1 步长，阈值判断要按比例算、不能按显示值算；字段名 Interection 为源端拼写。 |
| `zrCount` | 无结果查询数 | int | 搜索后无结果的次数。 | 100%，39/50 非零 | ✅ 真值 | 11/50 为 0；是 zrShare 的分子（count 为分母）。 |
| `zrShare` | 无结果查询份额 | float | 无结果占比 %，= zrCount / count × 100。 | 100%，39/50 非零 | ✅ 真值 | 百分数：zrShare=0.4 是 0.4% 不是 40%（197/46927×100=0.42 → 0.4）；1 位小数量化（zrCount=1/count=501 → 0.2），阈值判断按比例算；11 行是 int 表示（float64 最短表示，落库按 float）。 |
| `avgCaRub` | 加购商品均价 | int | 被加购商品的平均价格（₽）。 | 100%（192–1109） | ⚠️ 有值但口径有坑 | 不是客单价：антистресс 的 avgCaRub=372 而 gmv/ord=647215/2822=229.35，会员批同样不等（сумка женская 2181 vs 1335.3）；利润/价格带必须用 gmv/ord，avgCaRub 另算一路，两者不可互换。 |
| `softQueryCount` | 具有类似结果的查询数 | int | 返回相似结果的查询次数。 | 100%，15/50 非零（0–16） | ✅ 真值 | 35/50 为 0；是 softQueryShare 的分子。 |
| `softQueryShare` | 具有类似结果的查询份额 | float | 相似结果占比 %，= softQueryCount / count × 100。 | 100%，13/50 非零（0–0.3） | ✅ 真值 | 百分数；50 行最大偏差 0.049；37 行序列化成 int、13 行 float（如 0 vs 0.1），是 float64 最短表示不是两套类型，按 float 解析。 |
| `trendForYear` | 全年趋势数组 | array | 全年趋势数组。 | 0%（50/50 恒为 []） | 🚫 恒占位（0/"0"/-1） | 恒占位空数组，不可用：免费 50 行全 []，会员 9,936 行同样全空（E2）；不要写进任何依赖链。 |
| `avgCountItems` | 平均商品数 | int | 平均商品数。 | 0%（50/50 恒为 0） | 🚫 恒占位（0/"0"/-1） | 恒占位 0，且是数字 0 不是 null（直接落库会被当成「平均商品数=0」的真空值）；免费 50 行 + 会员 9,936 行均全 0，按 SPEC 规则 1 当占位符处理，不要写进依赖链。 |
| `dynamicsIn7` | 动态 7 天内 | number | 7 天动态 %（增长/下降幅度）。 | 99.93%（9,929/9,936，2026-10-21 会员批） | ⚠️ 有值但口径有坑 | 需会员会话，免费账号该键不存在（§2b 记为「字段不存在」，不是权限报错）；是可选键：缺失时整键不出现、不是 null（会员批 pull-ca-desc.json 9973 行里 18 字段 2546 行 / 19 字段 2811 行 / 20 字段 4616 行），解析必须按键存在性逐行判断，不能按固定 20 列下标取值；doc 未声称具体数值类型，按百分数 float 处理（E3）。 |
| `dynamicsIn28` | 动态 28 天内 | number | 28 天动态 %（增长/下降幅度）。 | 99.90%（9,926/9,936，2026-10-21 会员批） | ⚠️ 有值但口径有坑 | 需会员会话，免费账号该键不存在；可选键缺失时整键不出现而非 null（逐行 18/19/20 字段变体），按存在性解析；会员批分布 涨 6,249 / 跌 3,376 / 持平 301（说明 0 是有效值）；doc 未声称具体数值类型，按百分数 float 处理（E3）。 |

## `A05` · POST `/api/search-query-analytics/v2/external/explanation_by_id`

通道 `A` · 鉴权：Seller Cookie + 先 GET /app/analytics-search/search-results/explainer 预热 · 单请求上限 108

> 口径提醒：本仓 itemsPerPage=108 一次拿满，crawlee 记的是 Top100 分两页；金额单位两边记录不一致（₽ vs CNY），跨源比较前先核

### headers[]（11 列）

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `position` | 排名位置 | string(纯数字) | 该商品卡在该搜索词榜位中的排名位置。 | 100% | ✅ 真值 | items[] 顶层没有 position 字段，只能取 items[i].values[0].values[0].label.value（"1"…"100" 纯数字字符串）；值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符再转 float；position 深词可超过 108（本地 10-30 批次 position 最大到 465）。 |
| `itemInfo` | 商品信息（图/名称/卖家/sellerId/sku） | object | 商品卡信息对象，含 pictureUrl / name / sellerName / sellerId / sku。 | 100% | ✅ 真值 | 这一列没有 label 键，直接取 .itemInfo{pictureUrl,name,sellerName,sellerId,sku}，按 label 直取会 KeyError；sku 与 items[].sku 同值。 |
| `promotionStatus` | 推广状态 | object(badge) | 商品是否处于搜索推广中，取值为 badge 对象（text/type）。 | 100% | ⚠️ 有值但口径有坑 | 取 .badge{text,type}，text 是本地化展示串（本批全为「推广中」，type=BadgeTypeNeutral），随 x-o3-language 变化，别用中文硬匹配；另 isTraforetto 全 false 但本列为「推广中」，两字段口径不同（未裁决）。 |
| `promotionCpcRate` | 平均每次点击费用（CPC 出价） | float(RUB) | 该榜位的 CPC 出价（每次点击费用）。 | 100% | ✅ 真值 | 值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符再转 float；subvalue 标出价口径（"平均每次点击费用" / "自动策略" / "目标费用"），口径不同别一律当 CPC 出价；本地 177,063 行 CSV 的 cpc_bid_rub 有值率仅 46.5%。 |
| `promotionCpoRate` | CPO 出价 | string(混合) | CPO（按订单付费）出价，关闭时显示「已关闭」，开启时 value 为百分比、subvalue 为金额。 | 100% | ⚠️ 有值但口径有坑 | 关闭时 label.value="已关闭"（占位文案，转 float 会炸）；开启时 value="6%" + subvalue="17,9 ₽"，真金额在 subvalue 里；本批 70 关闭 / 30 开启；值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符再转 float；本地 CSV cpo_bid 有值率 26.6%。 |
| `textRelevance` | 文本相关度 | float(0-100) | 商品卡标题/属性与搜索词的文本相关度得分。 | 100% | ✅ 真值 | 值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符再转 float（逗号小数 "85,30"→85.30）；0–100 量纲已用本地 177,063 行复算确认（max 100），CAPABILITY-MATRIX §4.9 旧记「0–1」已修正；小数位与上限未完全定论（本批最大 96）。 |
| `reviews` | 评分 + 评价数 | string(label.value + subvalue) | 商品评分与评价数，一格内两值：value 为评分、subvalue 为评价数。 | 100% | 🧮 需自己算 | 需自行拆分：value="4,6"、subvalue="(4 461 件)"（括号 + 空格千分位），拆成 rating / review_count 两列；本地 CSV 的 rating/review_count 有值率 80.5%；值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符、空格、括号再转 float。 |
| `price` | 价格 | float(RUB) | 该商品卡的挂牌价格。 | 100% | ✅ 真值 | 值是本地化字符串（如 "272 ₽"），要剥币符再转 float（逗号小数）；对应本地 CSV 的 listed_price_rub，是挂牌价口径。 |
| `generalPopularity` | 热度 | float(0-100) | 商品综合热度得分。 | 100% | ✅ 真值 | 值是本地化字符串（"20,50" 两位小数逗号），要剥币符再转 float；0–100 量纲经本地 177,063 行复算确认（p50 7.8 / max 100）。 |
| `salePromotions` | 参加促销 | string(是否) | 该商品是否参加促销活动。 | 100% | ⚠️ 有值但口径有坑 | 只有本地化布尔文案 value="是"/"否"（本批 77 是 / 23 否），随 x-o3-language 变，别用布尔类型直取；对应本地 CSV 的 sale_promotion。 |
| `deliveryPeriod` | 配送时效 | string(区间文本) | 该商品的配送时效区间。 | 100% | ⚠️ 有值但口径有坑 | 区间文案 value="0-1 天"/"2-3 天"/"1-2 天"/"3-4 天"/"4-5 天"/"36-182 天"（本批 83/7/4/2/2/1），带「天」单位且随语言变化，要自己解析成 min/max 天数；值是本地化字符串（"21,96 ₽" / "7%" / "85,30" 一类），要剥单位再转 float。 |

### analytics

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `curSellerItems` | 您的商品数量 | object | 自家在该搜索词榜位中的商品数量统计。 | 100%（7/7 key 齐） | ⚠️ 有值但口径有坑 | 实测 itemsInTopQnty:0 / itemsTotalQnty:108 / pagesQueried:0 / pagesResult:0 / itemsOutOfTop:[] / title:"您的商品数量"；本批该店无商品进榜，curSeller* 全 0，自家有货时的字段行为未验证。 |
| `delivery` | 配送时效分布 | object | 榜位商品的配送口径分布（自家 vs 竞品数量）。 | 100%（7/7 key 齐） | ⚠️ 有值但口径有坑 | 实测 deliveryType:"NONE_TYPE" / curSellerItemsQnty:0 / competitorsItemsQnty:108 / competitorsItemsTopSize:108；deliveryType 其他枚举值未验证，curSeller 侧因本批无进榜全 0 未验证。 |
| `promo` | 促销活动 | object | 榜位商品的促销参与数量统计。 | 100%（7/7 key 齐） | ⚠️ 有值但口径有坑 | 实测 curSellerItemsQnty:0 / competitorsItemsQnty:82 / competitorsItemsTopSize:108 / title:"促销活动"（本批 82/108 竞品参加）；curSeller 侧全 0 未验证。 |
| `itemsRating` | 评分聚合 | object | 榜位商品评分聚合（竞品均值/最小/最大 + 自家均值）。 | 100%（7/7 key 齐） | ✅ 真值 | 实测 competitorsItemsAvgRating:4.8018503（此处是真 float 点号小数，与 headers 里的逗号小数不同）/ competitorsItemsMinRating:0 / competitorsItemsMaxRating:5 / curSellerItemsAvgRating:0；curSeller 侧因无进榜为 0。 |
| `searchPromotion` | 搜索推广提升幅度 | object | 搜索推广对榜位的提升幅度统计。 | 100%（7/7 key 齐） | ⚠️ 有值但口径有坑 | 实测 competitorsItemsQnty:108 / maxCompetitorsSearchPromotion:0 / curSellerNotPromotedItems:[]；maxCompetitorsSearchPromotion 全 0 的含义（无推广位 vs 字段未落值）文档未裁决。 |
| `queryFit` | 与搜索词匹配度 | object | 榜位商品与搜索词文本匹配度聚合。 | 100%（7/7 key 齐） | ⚠️ 有值但口径有坑 | 实测 competitorsItemsMaxScore:96 / curSellerItemsMinScore:0 / title:"与搜索词匹配度"；分值量纲（是否 0–100）文档未单独声明，curSeller 侧因无进榜为 0。 |
| `sectionTitle` | 区块标题 | string | 分析区块的标题文案。 | 1/1（本批空串） | ⚠️ 有值但口径有坑 | 单样本为 ""；是否恒空未验证，无信息量，别当业务字段。 |

### 顶层元数据

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `explainId` | 解释 ID | string | 本次榜位解释请求的 ID。 | 1/1 | 🚫 恒占位（0/"0"/-1） | 单样本恒为 "0"，未见非零值，无业务含义。 |
| `status` | 任务状态 | string | 请求处理状态，"COMPLETED" 为成功判据。 | 1/1 | ✅ 真值 | 成功判据 = status:"COMPLETED" 且 items 非空且 error:null 三者同时满足。 |
| `expiredAt` | 过期时间 | string(ISO8601) | 该响应结果的过期时间。 | 1/1 | ⚠️ 有值但口径有坑 | ISO8601 且带纳秒（"2026-11-04T08:26:13.053027523Z"），Python 直接 fromisoformat 会失败，需先截断小数位或改用 dateutil。 |
| `headers` | 列定义数组 | array[11] | 有序列定义数组，items[].values[i] 按同一下标对齐。 | 11/11 | ✅ 真值 | 顺序即 position→deliveryPeriod，列名只能在 headers[].key 读，items 里没有列名；每项还带 title/subtitle/icon/hints[]/isSortable/key/filterOptions[]/group/styles{horizontalAlignment,width}/groupHints[]；isSortable:true 仅 position/textRelevance/reviews/price/generalPopularity/deliveryPeriod；group 取值 推广/由卖家设置/提升因素/null；列宽排序筛选项从 headers 驱动，不要硬编码。 |
| `items` | 榜位行数组 | array[100] | 当前页的榜位行数组，每行含 sku、业务标记与 values 列数据。 | 100/100 | ✅ 真值 | 一页只出 100 条，totalNumberOfItems 可为 108 甚至更大（深词 position 超 108），要翻页；嵌套固定三层 items[i].values[列下标].values[0].label\|itemInfo\|badge，每格 values[] 长度实测恒为 1；行内另有 sku/isCurSellerItem/isExactSku/foundWithQuery/isTraforetto/backgroundColor/hasInvalidVisibilityForScope/calculatorOpenParams(恒 null)/productBadges(恒 [])/tooltipText(恒同一句「没有符合您查询的商品」)；值是本地化字符串（"21,96 ₽" / "7%" / "85,30"），要剥币符再转 float。 |
| `analytics` | 分析卡聚合 | object | 6 块页面分析卡 + sectionTitle 的聚合对象。 | 7/7 key | ✅ 真值 | 6 块共同结构：title / metricsTexts.forSeller{metricValue,metricInfo} / metricsTexts.forCompetitor{metricValue,metricInfo} / actionButton{text,url,hintCode}；actionButton.url 直接是 seller-edu 教程或后台页面链接，可当改善建议外链。 |
| `categories` | 类目 | array | 类目列表，实测恒为空数组。 | 1/1 恒空 [] | 🚫 恒占位（0/"0"/-1） | 恒为 []，原因未验证；明确不能当 eof 判据（eof 只看 pageNumber > totalPagesCount）。 |
| `error` | 错误对象 | object|null | 错误信息对象，成功时为 null。 | 1/1 null | ✅ 真值 | 成功时 null；判 eof 必须 error 与 items 同时存在才可判定，不能单独用 items 为空判「到底了」。 |
| `totalNumberOfItems` | 榜单总数 | number | 该搜索词的榜位总数（不是本页条数）。 | 1/1 | ✅ 真值 | 本批 108，与页面「在前 108 名」一致，但一页仍只出 100 条；是否所有词都是 108 未验证 —— 本地 10-30 批次 position 最大到 465，说明深词会超过 108，position 也能超过 108。 |
| `totalPagesCount` | 总页数 | number | 该搜索词榜位按每页 100 条折算的总页数。 | 1/1 | ✅ 真值 | 本批 2（108 条 / 100 条每页 → 第 2 页 8 条）；第 2 页实际条数与翻页上限未实拉验证；eof 判据 = pageNumber > totalPagesCount。 |
| `promotionStatusFilters` | 推广状态筛选项 | array[2] | 推广状态筛选枚举，含 key 与本地化展示文案。 | 1/1（2 项） | ✅ 真值 | 实测 [{"key":"cpoCpcNotPromoted","text":"不推广"},{"key":"cpoCpcPromoted","text":"推广中"}]；用 key 做逻辑，text 是本地化展示串（随 x-o3-language 变）。 |
| `promotionTypeFilters` | 推广类型筛选项 | array | 推广类型筛选枚举列表。 | 1/1 空 [] | ⚠️ 有值但口径有坑 | 本批为空 []，是否有非空场景未验证，无信息量。 |
| `parentRequestId` | 父请求 ID | string(uuid) | 请求追踪 ID。 | 1/1 | ✅ 真值 | — |

## `A08` · POST `/api/search-query-analytics/v1/cjm/get-seller-analytics`

通道 `A` · 鉴权：Seller Cookie，body 键必须蛇形 seller_id · 单请求上限 500

> 口径提醒：只覆盖本店 SKU（自查，不可用于竞品）；指标是本地化字符串，随 x-o3-language 变；headers 走 ...-table-headers

### root

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `skus[]` | 我的商品分析行数组 | array | 本店每个 SKU 在搜索链路上的表现行，一行一个 SKU。 | doc 未给(未统计) | ✅ 真值 | kit 侧 items_per_page 默认 500，需按 totalNumberOfItems/totalPagesCount 翻页；totalNumberOfItems=False 时只回首页。 |
| `totalNumberOfItems` | 总行数 | int | 符合条件的 SKU 总数，用于算总页数。 | doc 未给(未统计) | ✅ 真值 | 仅当请求体 count_total_items=True 才回（kit 默认开）；分页计数不是本地化字符串。 |
| `totalPagesCount` | 总页数 | int | 按 items_per_page 折算的总页数。 | doc 未给(未统计) | ✅ 真值 | page_number 从 0 起（kit 写 "0"），别从 1 起跳页；items_per_page 变大后此值随之变小。 |

### skus[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `uniqueSearchUsers` | 搜索唯一用户数 | string | 该 SKU 在搜索链路上触达的去重用户数。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化字符串（如 "372 152"），必须 parse 成数值，不能直接当数字算；doc 未给逐字段解释，按字段名推断(E3)。 |
| `uniqueViewUsers` | 浏览唯一用户数 | string | 该 SKU 商品卡被浏览的去重用户数。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化字符串（如 "7 524"），必须 parse；同时是本端点默认 sort_by 的取值(METRICS_TYPE_UNIQUE_VIEW_USERS)；doc 未给逐字段解释，按字段名推断(E3)。 |
| `searchPosition` | 搜索位次 | string | 该 SKU 在搜索结果中的排名位置。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化字符串，必须 parse；位次的数值方向（1 最好 / 越大越差）与是否为多词加权平均 doc 未给，误用会反号；doc 未给逐字段解释，按字段名推断(E3)。 |
| `queryCtrInteract` | 搜索点击率 | string | 搜索曝光到商品卡交互点击的转化率。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化百分比字符串（如 "7,52%"），逗号是小数点，必须 parse 后除以 100；doc 未给逐字段解释，按字段名推断(E3)。 |
| `queryCtrOrder` | 搜索下单转化率 | string | 搜索曝光到下单的转化率。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化百分比字符串（如 "0,81%"），逗号是小数点，必须 parse 后除以 100；doc 未给逐字段解释，按字段名推断(E3)。 |
| `uniqueOrdersCount` | 下单数（去重） | string | 该 SKU 期内成交的单量。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化字符串，必须 parse；是订单件数还是去重下单人数 doc 未给，别与结算口径的 sale_amount 直接比；doc 未给逐字段解释，按字段名推断(E3)。 |
| `gmv` | 成交额 GMV | string | 该 SKU 期内搜索链路贡献的成交金额。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化金额字符串（如 "22 026 ₽"），含空格与 ₽ 符号，必须 parse 且币种按 gmvCurrency 判定；本仓其他端点金额有 ₽/CNY 混记前科，跨源别直减；doc 未给逐字段解释，按字段名推断(E3)。 |
| `visibility` | 搜索可见性 | string | 该 SKU 在搜索链路上的综合可见性指标（曝光/份额类）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化字符串，可能是百分比也可能是绝对量，需 parse 并先确认量纲再用；doc 未给逐字段解释，按字段名推断(E3)。 |
| `sku` | SKU | string | Ozon 商品 SKU（与 A01/A05/C03 的 sku 同域）。 | doc 未给(未统计) | ✅ 真值 | join 键；指标行与商品基础字段同行返回。 |
| `name` | 商品名 | string | 商品标题。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；注意卖家后台语言由会话 locale 决定，可能是机翻中文，别当俄语原名用。 |
| `article` | 卖家货号 offer_id | string | 卖家自定义货号（推断 = offer_id）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；与 B 系列官方 API 的 offer_id 是否同值未实测。 |
| `pictureUrl` | 主图 URL | string | 商品主图地址。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；CDN 链接带尺寸参数，长期有效性未测（换图即失效）。 |
| `sellStatus` | 销售状态 | string | 该 SKU 当前销售状态（在售/停售等枚举文案）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；取值是本地化文案而非稳定枚举码，筛选前要落枚举字典。 |
| `gmvCurrency` | GMV 币种 | string | gmv 字段的币种标记。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；仅作 gmv 单位声明，不可跨店混加不同币种。 |
| `badges` | 标记/徽章列表 | array | 该 SKU 上的标签（促销/推广等）数组。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3)；元素结构未登记，空数组不等于无推广（另有 B11/v-actions 口径）。 |

## `C01` · GET `/api/entrypoint-api.bx/page/json/v2?url=<站点路径>`

通道 `C` · 鉴权：匿名会话 cookie（curl_cffi 指纹）

> 口径提醒：页面即 JSON：搜索 / 类目 / PDP 82 widgets / 店铺 33 widgets；分页必须沿 nextPage（paginator_token 会话内一次性）

### widgetStates

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `tileGridDesktop` | 磁贴网格 widget | object | 店铺/类目/搜索整页的主力商品网格，items[] 是 tile 列表 | - | ✅ 真值 | key 形如 tileGridDesktop-…-default-1；搜索页/类目页加 layout_container=default 时此 widget 消失、改返回 skuGrid（字段不同形），误用会静默空采 0 行 |
| `skuGrid` | 推荐货架网格 widget | object | default 容器下返回的推荐货架（Вы смотрели 10 条 + Возможно, вам понравится 20 条），商品在 productContainer.products[] | - | ⚠️ 有值但口径有坑 | 搜索页/类目页 default 只给推荐位，与前台磁贴仅重合 2/8（Возможно, вам понравится 命中 0/8），Вы смотрели 是会话级浏览记录（搜索页与类目页 10/10 相同）；不可用于采集，仅店铺页 default 仍是 tileGridDesktop |
| `infiniteVirtualPaginator` | 无限虚拟分页器 widget | object | 给 nextPage / prevPage / size / fetchType / layoutContainer，整页首屏才有 | - | ⚠️ 有值但口径有坑 | 仅整页 p1 存在；2026-11-06 实测 p2 起该 widget 消失，widgetStates 只剩 tileGridDesktop-*-default-2 + separator-*-default-2，分页器移到响应顶层 nextPage/prevPage + pageToken——只读 widgetStates 会在 p2 误判断链 |
| `webPrice` | PDP 价格 widget | object | PDP 价格块，返回 cardPrice / price / originalPrice / isAvailable | - | ✅ 真值 | 磁贴侧没有 CARD_PRICE（0/8），绿标卡价只能从 PDP 的 webPrice 取（27/27 在售 SKU 可取到）；磁贴只有 PRICE + ORIGINAL_PRICE（8/8） |
| `separator` | 增量页分割条 widget | object | 增量页形态下随 tileGridDesktop-*-default-2 一起出现的分割条 | - | ⬜ 恒空/null | doc 只说明 p2 起 widgetStates 只剩 tileGridDesktop-*-default-2 + separator-*-default-2，未含数据字段；doc 未给解释，按字段名推断(E3) |

### infiniteVirtualPaginator

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `nextPage` | 下一页 URL | string | 服务端给的下一段完整 URL（含 page 与一次性状态） | - | ✅ 真值 | 值本身带 page=N / layout_container=default / layout_page_index=N / paginator_token / search_page_state / start_page_id；正确做法是原样请求该 URL，不要自己拼 page=N，也不要拆解重拼；分页器 token 是 7 位数字=widget id（如 3618992），会话绑定在 search_page_state |
| `prevPage` | 上一页 URL | string | 与 nextPage 同形的上一页完整 URL | - | ✅ 真值 | — |
| `size` | 每页条数 | int | 分页器每页条数，实测 size:10 | 10 | ✅ 真值 | — |
| `fetchType` | 取数方式 | string | 分页器取数方式，实测 virtualScroll | virtualScroll | ✅ 真值 | — |
| `layoutContainer` | 布局容器名 | string | 分页器所属布局容器，实测 default | default | ✅ 真值 | — |

### 顶层字段

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `nextPage` | 顶层下一页 URL | string | p2 起分页器从 widget 移到此顶层字段，服务端下发增量页完整 URL | - | ✅ 真值 | 自带 layout_container=default + layout_page_index=N，原样转发即可（实测 p3 仍返回 8 tile，不触发 default 空结果陷阱）；深翻必须兜底读它 |
| `prevPage` | 顶层上一页 URL | string | p2 起响应顶层的上一页 URL 字符串 | - | ✅ 真值 | — |
| `pageToken` | 页令牌 | unknown | p2 起响应顶层除 nextPage/prevPage 外另带的令牌 | - | ⚠️ 有值但口径有坑 | doc 只写「另有 pageToken」，未给结构与用途；doc 未给解释，按字段名推断(E3) |
| `pageInfo.pageType` | 页面类型 | string | 页面类型标识，实测 search | search | ✅ 真值 | — |
| `pageInfo.layoutId` | 布局 ID | int | 服务端选中的布局编号，搜索整页 3473 / default 3474 / 店铺整页 324530 / default 4021 | 实测见 note | ✅ 真值 | layoutId 或 layoutVersion 变化 = 解析层必须重测；default 是独立 layout 而非同一 layout 的裁剪（ruleId 也不同） |
| `pageInfo.layoutVersion` | 布局版本 | int | 布局版本号，搜索整页 ver 281 / default ver 43 | 实测见 note | ✅ 真值 | 建议落库一并记录，作为改版锚点 |
| `pageInfo.current.time` | 响应时间 | string | 服务端响应时刻，ISO8601（如 2026-11-04T04:01:26Z） | - | ✅ 真值 | — |

### tile 字段

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `items[i].id` | 商品 SKU | string | tileGridDesktop 的 items[] 内，商品 SKU | 8/8 有 | ✅ 真值 | 整页形态 SKU 在顶层 sku / id；default 形态（skuGrid）只有 skuId 且为字符串，items 不存在 |
| `items[i].sku` | 商品 SKU（顶层 sku） | string | 整页形态 tile 顶层 sku 字段 | 8/8 有 | ✅ 真值 | default 形态无此字段，只有 skuId |
| `action.link` | 商品路径 | string | tile 的跳转链接/商品路径 | - | ✅ 真值 | — |
| `mainState[].priceV2.price[].text` | 价格文案 | string | 价格显示文本（含 ₽ 符号的字符串） | 8/8 有 | ✅ 真值 | 同结构给 PRICE 与 ORIGINAL_PRICE 两个价；磁贴无 CARD_PRICE（0/8）；default 形态价格根节点换成 state[] |
| `mainState[].priceV2.price[].textStyle` | 价格样式 | string | 价格文本样式标记（区分 PRICE / ORIGINAL_PRICE） | - | ✅ 真值 | doc 以 {text,textStyle} 形式给出，未逐个枚举取值；doc 未给解释，按字段名推断(E3) |
| `mainState[].textDS(id="name")` | 商品标题 | string | 标题文本节点，用 id=name 定位 | - | ✅ 真值 | — |
| `mainState[].labelListV2.testInfo.automatizationId` | 评分标签块标识 | string | testInfo 内标签块标识，值 tile-list-rating 即评分/评价数块 | tile-list-rating | ✅ 真值 | — |
| `mainState[].labelListV2.items[].text.text` | 评分与评价数 | string | 评分/评价文本，如 ["4.9", "282 评价"] | - | ⚠️ 有值但口径有坑 | 要按 items[].type=='text' 过滤后再取，直接取 items[0] 会拿到 None（2026-11-04 实测结构为 [icon,text,icon,text]） |
| `mainState[].labelListV2.items[].type` | 标签项类型 | string | 区分 icon 项与 text 项，'text' 才是可取文案的项 | - | ✅ 真值 | icon 项无 text 字段——不经此过滤按索引取值会拿到 None |
| `multiButton.ozonButton.addToCart.quantityButton.maxItems` | 可购量(库存) | int | tile 上的可购量，等于 PDP firstButton.freeRest | 8/8 有 | ⚠️ 有值但口径有坑 | maxItems 缺失 ≠ 0（表示前台不展示可购量），落库必须区分 None 与 0；疑似 2000 封顶（8 tile 中 2 个 =2000 且恰好缺 tile-blackFridayStockbar 的 осталось 文本，未证实）；= present − reserved |
| `button.addToCartButtonWithQuantity.maxItems` | 可购量(库存, skuGrid) | int | skuGrid/default 形态下的库存路径 | 8/8 有（default 实测） | ⚠️ 有值但口径有坑 | 与整页 multiButton...quantityButton.maxItems 是两条不同路径；doc 建议对 item 子树做深度受限深搜 maxItems 而非硬编码路径；同样适用缺失≠0 与 2000 存疑 |
| `inCartQuantity` | 购物车中数量 | unknown | 同一磁贴内的购物车数量 | 8/8 = 0 | ⚠️ 有值但口径有坑 | doc 只给「实测 8/8=0」，未给口径；doc 未给解释，按字段名推断(E3) |
| `discount` | 折扣标记 | unknown | 同一磁贴内的折扣字段 | - | ⚠️ 有值但口径有坑 | doc 仅点名存在，无结构/口径说明；doc 未给解释，按字段名推断(E3) |
| `priceStyle` | 价格样式(磁贴级) | unknown | 同一磁贴内的价格样式字段 | - | ⚠️ 有值但口径有坑 | doc 仅点名存在，无结构/口径说明；doc 未给解释，按字段名推断(E3) |
| `tile-blackFridayStockbar` | 剩余库存提示条 | object | 含「осталось」文本的库存提示条，出现在 tile 内 | 6/8 有（2026-11-04） | ⚠️ 有值但口径有坑 | 8 个磁贴中 2 个缺该文本且这两个恰好 maxItems=2000，是 2000 封顶推断的依据（未证实） |
| `productContainer.products[]` | 推荐货架商品数组 | array | skuGrid 的商品容器，元素含 skuId / price[] / button | - | ⚠️ 有值但口径有坑 | 只在 default 容器的 skuGrid 出现；default 在搜索/类目页是推荐位而非搜索结果 |
| `productContainer.products[i].skuId` | 商品 SKU(skuGrid) | string | skuGrid 元素的 SKU | 8/8 有 | ✅ 真值 | 只有 skuId（字符串），无顶层 sku/id |
| `productContainer.products[i].price[]` | 价格数组(skuGrid) | array | skuGrid 元素的价格数组 | 8/8 有 | ⚠️ 有值但口径有坑 | doc 未给数组内部结构（整页形态对应 priceV2.price[{text,textStyle}]）；doc 未给解释，按字段名推断(E3) |
| `state[]` | 价格根节点(default 形态) | array | default 形态下替代 mainState[] 的价格/内容渲染树 | - | ⚠️ 有值但口径有坑 | 整页形态是 mainState[]，default 是 state[]，字段不同形；解析器按 mainState 取值在 default 下得 0 条 |

### PDP 字段

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `webPrice.cardPrice` | 绿标卡价 | string | Ozon 卡价（绿标），如 277 ₽ | 27/27 在售 SKU 可取 | ✅ 真值 | 只在 PDP 的 webPrice widget 有；磁贴侧 0/8 有卡价——要绿标走 PDP，不要指望磁贴 |
| `webPrice.price` | 售价 | string | PDP 当前售价，如 299 ₽ | 27/27 | ✅ 真值 | — |
| `webPrice.originalPrice` | 划线价 | string | PDP 划线原价，如 1 899 ₽ | 27/27 | ✅ 真值 | — |
| `webPrice.isAvailable` | 是否可购 | bool | 该 SKU 当前是否可购买，如 true | 27/27 | ✅ 真值 | — |
| `firstButton.freeRest` | PDP 可购余量 | int | 商品页首按钮上的可购余量 | - | ✅ 真值 | 磁贴 maxItems 与它逐条相等（实测 149=149、65=65）；PDP 页面没有 maxItems，库存必须走磁贴 / freeRest |

### 403 响应体

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `incidentId` | 事件 ID | string | 403 风控事件标识（fab_cp_…） | 仅 403 时 | ⚠️ 有值但口径有坑 | 403 不是 cookie 失效，而是前端挑战；靠换 cookie 无效，必须补一次 CDP 过 captchaURL |
| `captchaURL` | 验证码地址 | string | 需在浏览器内加载并执行的挑战页地址 | 仅 403 时 | ⚠️ 有值但口径有坑 | 前端把它塞进 iframe → 执行校验 → /abt/ok 则重试原请求一次，/abt/fail 则整页 block |
| `blockURL` | 封禁地址 | string | 挑战失败后的封禁落地地址 | 仅 403 时 | ⚠️ 有值但口径有坑 | — |
| `timeoutSec` | 挑战超时秒数 | int | 前端等待挑战完成的超时秒数 | 仅 403 时 | ⚠️ 有值但口径有坑 | — |

## `C03` · GET `/api/entrypoint-api.bx/page/json/v2?url=/modal/otherOffersFromSellers?product_id=<sku>&sort=price`

通道 `C` · 鉴权：匿名会话 cookie

> 口径提醒：一次返回全量跟卖商（最多 247 家）+ ОГРН/主体名；不需要翻页

### webSellerList widget

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `sellers[]` | 跟卖报价列表 | array | 该商品组所有其他卖家的报价明细，一次返回全量。 | 88.2%(425 SKU 中 375 个有他人报价) | ✅ 真值 | 一次全量不翻页：实测最多 247 条，单 SKU 只需 1 个请求；长度=跟卖家数；不含商品当前主卖家（主卖家中 0/375）。 |
| `limitShown` | 弹窗展示条数 | int | 前台弹窗一次展示多少家（展示步长）。 | 100% | 🚫 恒占位（0/"0"/-1） | 恒为 25，与 sellers[] 实际长度无关；把它当返回条数会大幅少算跟卖。 |
| `params.limitCount` | 请求侧展示上限 | int | 同 limitShown 的展示步长参数。 | 100% | 🚫 恒占位（0/"0"/-1） | 恒为 25（theme/widgetMode 同块为 default/modal）；不是分页参数。 |
| `isMoreButtonHidden` | 「更多」按钮是否隐藏 | bool | 前台是否隐藏「显示更多」按钮。 | 100% | ⚠️ 有值但口径有坑 | 纯 UI 状态，实测 true 时仍返回全量；不能反过来用它判断是否还有更多报价。 |
| `count` | 跟卖家数 | int | 该商品组的其他卖家报价条数。 | 100% | 🧮 需自己算 | kit 侧 count = len(sellers)，不是独立服务端字段；文档 §1 说它与 PDP webBestSeller.count 相等（358/358），而 PDP 文案「还有 N 个报价」不可信。 |
| `nextPage` | 下一页路径 | null | C03 不分页，响应里没有本字段。 | 0% | ⬜ 恒空/null | 文档 §1 明写「不分页，无 nextPage」；别照搬 C01 的翻页循环，否则白打请求。 |

### sellers[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `id` | 店铺 ID | string | 跟卖店铺的 seller id。 | 100% | ✅ 真值 | 与 A01 sellerId 同域，实测 418/418 一致；必须作主键（name 会重复）。 |
| `sku` | 该报价的 SKU | string | 这条报价自己对应的商品 SKU。 | 100% | ⚠️ 有值但口径有坑 | 可能是同组另一个变体，≠ 请求的 product_id；发起传播的是变体组代表，C03 是组级口径（所以 PDP 已重定向的变体仍能返回 43/82/23/40 家报价）。 |
| `name` | 店铺名 | string | 跟卖店铺名称。 | 100% | ⚠️ 有值但口径有坑 | 可重复（同名多店），不可作主键；去重/聚合一律用 id。 |
| `rating.totalScore` | 店铺评分 | float | 店铺评分 0–5。 | 22.1%(77.9% 的报价无此字段) | ⚠️ 有值但口径有坑 | float32 精度（如 4.900000095367432），落库取 1 位小数；缺失是 NULL 不是 0 分，按评分筛选要先定「无评分」归类。 |
| `rating.reviewsCount` | 店铺评价数 | int | 店铺累计评价条数。 | 22.1%(与 totalScore 同缺同有) | ⚠️ 有值但口径有坑 | 与 totalScore 同缺同有；0 与缺失含义不同，别合并。 |
| `price.cardPrice.price` | 跟卖卡价 | string | 该报价在买家前台的 Ozon 卡价（如 "161 ₽"）。 | 95.2%(4.8% 的报价无 cardPrice) | ⚠️ 有值但口径有坑 | 带空格与 ₽ 的字符串，需去空格 parse；可缺失且空≠0，MIN(price)/比价差必须先 price IS NOT NULL 过滤，否则 NULL 静默参与聚合。 |
| `advantages[].contentRs.headRs[].content` | 配送文案 | string | 该报价的配送/时效文案。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 按请求 Accept-Language 返回语言，换 locale 就换文字，不能当稳定枚举；时效天数需自己从文案里抽（derived）。 |
| `credentials[]` | 企业凭据数组 | array | 跟卖店铺的企业主体凭据（位置数组）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 位置数组：[企业名, 城市(小写), "CN, Yiwu", 工作模式文案]，位置语义靠下标，不能按字段名取；kit 把 [1] 当 reg_number(ОГРН)，与文档「[1]=城市」冲突。 |
| `credentials[0]` | 企业名 | string | 跟卖店铺所属企业主体全称。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 位置 0；中文/俄文混杂且长度不固定，摘要里可能被截断（前台展示截断），别当工商全称用。 |
| `credentials[1]` | 企业注册号(ОГРН/统一代码) 或 城市 | string | 企业凭据第 2 位，凭据代码或城市（口径冲突待验）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 文档 §2 说该位是「城市(小写)」，kit api.py:other_offers 把该位映射为 reg_number(ОГРН/统一代码) → 两处冲突，用前必须实测同一店铺两种取值核对，勿直接当 ОГРН 落库。 |
| `credentials[2]` | 国家 + 城市 | string | 形如 "CN, Yiwu" 的国家与城市合并串。 | doc 未给(未统计) | 🧮 需自己算 | 一个国家串里塞了国家码与城市，需自己按逗号 split 才能分别入库（国家/城市）。 |
| `credentials[3]` | 工作模式文案 | string | 企业工作模式（如自雇/公司）的本地化文案。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 本地化文案，随 Accept-Language 变化；做分类要先落枚举字典。 |
| `link` | 店铺链接 | string | 店铺页相对路径 `/seller/<id>/`。 | 100% | ✅ 真值 | 相对路径，需拼 https://www.ozon.ru；不含 slug。 |
| `productLink` | 该报价商品页链接 | string | 该报价商品页的绝对 URL（带 slug）。 | doc 未给(未统计) | ✅ 真值 | 可直接当变体链接用，比自拼 /product/<sku>/ 更稳（带 slug 不会被重定向）。 |
| `subtitle` | 按钮文案 | string | 跟卖卡片按钮文案（「去商店」）。 | 100% | 🚫 恒占位（0/"0"/-1） | 恒为固定按钮文案，无信息量，不要当字段用。 |
| `logoImageUrl` | 店铺 logo URL | string | 跟卖店铺头像/logo 图片地址。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | C03 文档 §2 字段表未登记，仅 kit 代码读取（ozon_buyer/api.py:248）；有值率与缺失形态未实测(E3)。 |
| `coverImage` | 封面图 | string | 跟卖卡片封面图地址。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | C03 文档 §2 字段表未登记，仅 kit 代码读取（ozon_buyer/api.py:249）；有值率未实测(E3)。 |

### root(derived)

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `min_price` | 最低跟卖价 | number | 本次返回报价中的最低卡价，需自行计算。 | 100%(按有价报价计算) | 🧮 需自己算 | kit 侧 = min(prices)，必须先剔除缺失 cardPrice 的报价（4.8%）再取 min，否则 NULL 参与聚合；分母是他人最低价，不含自己的价。 |
| `max_price` | 最高跟卖价 | number | 本次返回报价中的最高卡价，需自行计算。 | 100%(按有价报价计算) | 🧮 需自己算 | kit 侧 = max(prices)；全组报价都缺 cardPrice 时为 None，不是 0。 |
| `position` | 报价名次 | int | 该报价在 sellers[] 中的顺序（落库为 1…N）。 | 100% | 🧮 需自己算 | 顺序由请求参数 sort=price 决定，是客户端按数组下标生成的字段，不是服务端字段；换 sort 即失效。 |

## `C04` · GET `/api/entrypoint-api.bx/page/json/v2?url=/product/<sku>/reviews/?sort=<sort>`

通道 `C` · 鉴权：匿名会话 cookie · 单请求上限 30

> 口径提醒：一页 30 条，第 1 页就带完整 nextPage；score_asc 直接置顶 1 星

### webListReviews widget

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `reviews[]` | 评论列表 | array | 当前页的买家评论条目。 | 100%(有评论的商品) | ✅ 真值 | 一页固定 30 条；翻页只沿 nextPage 走，不要自拼 page=N。 |
| `nextPage` | 下一页路径 | string|null | 下一页的完整相对路径，null 表示已到底。 | 首屏即有；末页为 null | ✅ 真值 | 第 1 页就带完整 nextPage（与 C06 恒 null 相反），所以起页不用抓 HTML；只沿 nextPage 走，page 参数虽有效但不是规范做法。 |

### reviews[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `uuid` | 评论唯一键 | string | 评论的唯一标识，用于去重与更新。 | 100% | ✅ 真值 | 同一页内会出现重复 uuid（449642828 第 1 页 30 条里 01a1d921 出现 2 次），落库前必须按 uuid 页内+跨页双层去重。 |
| `publishedAt` | 发布时间 | int | 评论发布时间，Unix 秒。 | 100% | ✅ 真值 | Unix 秒，转日期一律用 UTC（莫斯科时区差需另加），按本地时区转会差 3 小时。 |

### reviews[].content

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `score` | 星级 | int | 买家打分 1~5 星。 | 100% | ✅ 真值 | 按 sort=score_asc 服务端会给 1 星在先（差评排雷），但排序不是过滤，仍要自己按 score 筛。 |
| `comment` | 评论正文 | string | 买家写的评论文字。 | doc 未给(可空) | ⚠️ 有值但口径有坑 | 可为空（只打分不写字），空串≠无评论；空正文不能当「无观点」推断。 |
| `positive` | 结构化优点 | string | 买家勾选/抽取的优点条目。 | doc 未给(可空) | ⚠️ 有值但口径有坑 | 可与 comment、negative 同时为空（只打分不写字很常见）；不是「一致好评」的证据。 |
| `negative` | 结构化缺点 | string | 买家勾选/抽取的缺点条目。 | doc 未给(可空) | ⚠️ 有值但口径有坑 | 可与 comment、positive 同时为空；空数组/空串不代表无差评，差评主体在 comment。 |

### reviews[].content.photos[]

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `url` | 买家实拍图 URL | string | 买家晒图的图片地址（只存 URL，不下载）。 | 低（实测 2 页 60 条中 5 条带图） | ✅ 真值 | 只有 URL 没有图注/尺寸；大多数评论无图，把有图率当分母要显式声明。 |

### reviews[].author

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `firstName` | 作者名 | string | 评论作者名字（文档把 first/last 合并登记为一行）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 可作为空或缺字段（匿名/只填名）；不能当唯一身份。 |
| `lastName` | 作者姓 | string | 评论作者姓氏（文档把 first/last 合并登记为一行）。 | doc 未给(未统计) | ⚠️ 有值但口径有坑 | 可与 firstName 只出现一个；姓名首字母会被前台匿名化，长度不稳定。 |

### reviews[].usefulness

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `useful` | 有用票数 | int | 该评论获得的有用（点赞）票数。 | 100% | ✅ 真值 | 默认 sort=usefulness_desc 就按此值排序，可直接当权重；0 票与缺失需区分。 |

### webListReviews widget(paging)

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `paging.total` | 评论总数 | int | 该商品评论总数（与页码无关）。 | 100% | ✅ 真值 | 实测 109,585；用它算需要翻多少页（每页 30，游标翻页），不要用 reviews[].length 当总数。 |

## `C07` · GET `/api/entrypoint-api.bx/page/json/v2?url=/product/<sku>/?layout_container=pdpPage2column&layout_page_index=2`

通道 `C` · 鉴权：匿名会话 cookie

> 口径提醒：short + long 合计 = totalCount；旧解析器只读 short 会少几条（本仓 sku_detail(include_pdp2=True) 已覆盖）

### 路由与 widget

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `webCharacteristics-<id>-pdpPage2column-2` | PDP2 属性 widget | object | PDP 第二屏属性块，characteristics[].short + long，含 totalCount | - | ✅ 真值 | 首选路由 /product/<sku>/?layout_container=pdpPage2column&layout_page_index=2；与描述/话题标签同一请求；totalCount = len(short)+len(long)，6/6 精确相等 |
| `webCharacteristics-<id>-default-1` | features 路由属性 widget | object | /product/<sku>/features/ 的 webCharacteristics 属性块，short/long 与 PDP2 同内容 | - | ✅ 真值 | 等价备用路由；同页还有第二个 widget 给固定 5 条首屏属性且无 totalCount（冗余）；PDP2 与 features 的 widget id 不同但内容一致，若不一致以 totalCount 校验（data_status=partial）为准 |
| `webShortCharacteristics-<id>` | 首屏属性块(非全量) | object | /product/<sku>/characteristics/ 的 5 组平面属性（values[]） | 5 组 | ⚠️ 有值但口径有坑 | 无 totalCount，不是全量；src/ozon.mjs 读的就是它，本来拿不到全量，不适合作为属性来源 |

### 属性

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `characteristics[]` | 属性容器数组 | array | webCharacteristics 下唯一的属性容器，元素内含 short 与 long | - | ✅ 真值 | 结构为 [{short:[...], long:[...]}]，要取全量必须把两者合并 |
| `characteristics[].short[]` | 短属性组 | array | 首屏展示的短属性条目 | 样本 6~18 条 | ✅ 真值 | 只读 short 是旧解析器漏读 long 的原因（totalCount 会小于 totalCount 声称值） |
| `characteristics[].long[]` | 长属性组 | array | 展开后的长属性条目，元素带 isLong:true | 样本 0~4 条 | ✅ 真值 | ozon_buyer/detail.py::parse_pdp2 只遍历 short → 改法是在 for x in g["short"] 后追加 g.get("long") or []；6 SKU 中 4 个 long=0，别用单个 SKU 判断口径 |
| `short[].key` | 属性 ID | string | 属性键，如 Type_0 | 33/33 (100%) | ✅ 真值 | 是属性 id（Type_0 这类），不是展示名 |
| `short[].name` | 属性名 | string | 属性俄文名，如 Тип | 33/33 (100%) | ✅ 真值 | 文案是俄文，随 x-o3-language 可能变，跨语言采集要先固定语言头 |
| `short[].values[]` | 属性值数组 | array | 该属性的值列表（可多值） | 33/33 (100%)，0 条空值 | ✅ 真值 | 属性可多值（Вид техники 一条能带 13 个值），别假设单值 |
| `short[].values[].text` | 属性值文案 | string | 值的展示文案，如 Герметик | 33/33 有值 | ✅ 真值 | 是展示文案不是 id；要做属性对齐得另找 id 来源 |
| `short[].copyText` | 值复制文本 | unknown | 属性值的可复制文本（样本中出现） | - | ⚠️ 有值但口径有坑 | doc 只在结构样例里出现 copyText: ...，无解释与取值规则；doc 未给解释，按字段名推断(E3) |
| `long[].key` | 长属性 ID | string | 长属性键 | 33/33 (100%) | ✅ 真值 | — |
| `long[].name` | 长属性名 | string | 长属性俄文名，如 Область применения | 33/33 (100%) | ✅ 真值 | — |
| `long[].values[]` | 长属性值数组 | array | 长属性的值列表（可多值） | - | ✅ 真值 | — |
| `long[].values[].text` | 长属性值文案 | string | 长属性值的展示文案，如 Двигатель | - | ✅ 真值 | — |
| `long[].isLong` | 长属性标记 | bool | 标记该条目属于 long 段；short 元素没有这个键 | 字段恒存在；true 5 条，其余 false | ✅ 真值 | 落库字段名 is_long；短属性侧缺该键，解析时要用 get 默认 false |
| `totalCount` | 属性总数 | int | short + long 的条目总数，如 16 | 3/3 有值且与 attribute_count 相等 | ✅ 真值 | totalCount = len(short)+len(long)，6/6 精确相等；等号不成立即 data_status=partial（退出码 2）；totalCount 只等于 short 条数不成立，是旧解析器漏读 long 造成的错觉 |
| `productTitle` | 商品标题 | string | 属性块附带的商品标题 | - | ✅ 真值 | — |
| `link` | features 页链接 | string | 属性块回链到 features 页的 URL（https://www.ozon.ru/product/<slug>-<sku>/features/） | - | ✅ 真值 | — |

## `C08` · GET `/api/entrypoint-api.bx/page/json/v2?url=/search/?text=<kw> 或 /category/<path>/`

通道 `C` · 鉴权：匿名会话 cookie

> 口径提醒：tile 级 advertLite 令牌（令牌不可解，存在≠付费）；本仓 extract_skus_from_page 已带 ad 标记

### tile 字段

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `trackingInfo.click.custom.advertLite` | 广告位令牌(click) | string | 点击动作追踪串里的广告位令牌，存在即该 tile 带广告标记 | 主网格 32/32 全带 | ⚠️ 有值但口径有坑 | 约 63 字节 base64url 不透明串（如 AG4EhRdkDACDcZOd…），按 protobuf 线格式首字段 field=0（非法）→ 不是明文 protobuf，不写解码器；解不出位号/出价/广告类型；令牌存在 ≠ 付费 |
| `trackingInfo.aux_click.custom.advertLite` | 广告位令牌(aux_click) | string | 辅助点击动作里的同一令牌 | 与 click 同值 | ⚠️ 有值但口径有坑 | click / aux_click / right_click 三处同值，取一处即可 |
| `trackingInfo.right_click.custom.advertLite` | 广告位令牌(right_click) | string | 右键（新窗口）点击动作里的同一令牌 | 与 click 同值 | ⚠️ 有值但口径有坑 | 同上，三处同值 |
| `trackingInfo.view` | 曝光动作节点 | object | 曝光动作节点，只有 key，不带 custom | - | ⚠️ 有值但口径有坑 | view 动作没有 custom，所以取不到 advertLite——按 view 判广告位会恒空 |
| `trackingInfo.click.key` | 点击归因键 | string | 点击追踪键，与 link 里的 ?at= 同值，可做点击归因 | - | ✅ 真值 | at= 是归因键，不要当商品 id 用 |

### 广告位判定

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `is_advert` | 是否带广告令牌 | bool | bool(advertLite)，即该 tile 是否带广告位令牌 | 主网格 32/32 真 | ⚠️ 有值但口径有坑 | 主网格恒真（4 页 × 8 tile 全带），不能单独当「这个 tile 是付费广告」的证据；对照 horizontalMenu-* 9 条 0 个带 |
| `advert_token` | 令牌原文 | string | 从三处 trackingInfo 取到的令牌原文，用于对账/去重 | 32/32 | ✅ 真值 | 唯一 token 8/8（同一页 8 tile 各不同）；不透明不可解 |
| `advert_actions` | 带令牌的动作列表 | array | 该 tile 上哪些动作带令牌（click / aux_click / right_click） | - | ✅ 真值 | — |
| `widget` | 所在 widget key | string | 该 tile 所属 widget 键，如 tileGridDesktop-3669724-default-1 | 17 tile | ✅ 真值 | 用于按块聚合 block_ad_share；horizontalMenu-7302642-default-1 实测 share=0.00 |
| `position` | widget 内位置 | int | 该 tile 在 widget 内的 0 基位置 | - | ✅ 真值 | 0 基；实测「tile 17 / 带令牌 8 / 唯一 token 8」为跨块累计口径 |
| `block_ad_share` | 块级广告覆盖率 | float | 带令牌 tile 数 / 该 widget tile 数，=1.0 即整块都是广告位 | 主网格 1.00 / 横向菜单 0.00 | ✅ 真值 | 这是唯一可用判据（widget 级覆盖率），不是 tile 级布尔；判定口径不能反推到单 tile 是否付费 |

### 记录字段

| 字段 | 中文 | 类型 | 含义 | 有值率 | 可用性 | 说明 |
|---|---|---|---|---|---|---|
| `sku` | 商品 SKU | string | 该 tile 的商品 SKU | - | ✅ 真值 | — |
| `title` | 商品标题 | string | 该 tile 的商品标题 | - | ✅ 真值 | — |
| `price_text` | 价格文案 | string | 该 tile 的价格显示文本 | - | ✅ 真值 | — |
| `link` | 商品链接 | string | 该 tile 的商品链接（含 ?at= 归因参数） | - | ✅ 真值 | at= 与 click_key 同值，是归因键不是商品 id |
| `view_key` | 曝光键 | string | trackingInfo.view 里的 key | - | ✅ 真值 | view 无 custom，只此一个键可落 |
| `click_key` | 点击键 | string | trackingInfo.click.key，与 link 的 ?at= 同值 | - | ✅ 真值 | — |
| `page_url` | 来源页 URL | string | 该条记录的来源列表页 URL | - | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3) |
| `page_type` | 页型 | string | 来源页类型（搜索/类目等） | - | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3) |
| `snapshot_date` | 快照日期 | string | 该批采集的日期 | - | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3) |
| `run_id` | 批次 ID | string | 该批采集的 run 标识 | - | ⚠️ 有值但口径有坑 | doc 未给解释，按字段名推断(E3) |
