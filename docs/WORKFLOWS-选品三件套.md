# 选品三件套（ozon-seller 技能口径版 v2）

> 只认技能已有的三条通道和字段，不另造数据源：
> - **词维 `A11`**：`task keywords` → `POST /api/site/searchteam/Stats/queries/search/v2`（判读见 `references/14-keyword-queries.md`）
> - **SKU 维 `A01`**：`wts.py --keyword` → `data/v3`，落 `~/.ozon-seller/kw_<词>.json`
> - **前台 `C01/C03/C04`**：`pdp_attrs.py` / `ozon.py detail --offers` / `ugc.py`，加 `seller_identity.py` 判本土跨境
>
> 替代 v1：v1 里用 `C01.pageInfo.total` 当在售分母、用 `salesSchema` 找独立 `rFBS` 值域，两处都不成立（rFBS 已被平台并入 FBS；total 与 A11 `itemsViews` 也不是一个东西）。

---

## 1. 两套口径必须分开用，禁止跨口径换算

| 层 | 端点 | 量级 | 能做什么 | 不能做什么 |
|---|---|---|---|---|
| 词 | `A11` | 相对值（窗口内） | 同接口内横向比词、看结构（供给/竞争/错配/缺口） | 不能和 `A01` 的 gmvSum 相加或换算 |
| SKU | `A01` | 真值（月度） | 坑产、价格带、利润、集中度 | 只能覆盖「窗口内有成交」的 SKU，不含零销量 |

实测反例：关键词 `сквиш банка` 在 `A11` 里 `gmv=7 499₽`、`count=181`；同一词在 `A01` 池子里 128 个 SKU 月度 GMV **2 779 288₽**。两者差两个数量级，说明 A11 是抽样/子集口径，**任何「A11 gmv ÷ A01 gmv」都无意义**。所以：

- 词层闸门只用**比率**（买卖比、zrShare、softQueryShare、noInterectionShare、uniqSellers/itemsViews）
- SKU 层闸门只用**A01 绝对值**（gmvSum、soldCount、avgPrice、volume、drr）

---

## 2. 命令映射（照抄即可跑）

| 步骤 | 命令 | 落盘 |
|---|---|---|
| 验会话 | `ozon.py probe` | — |
| 全站词表 | `ozon.py --account lotmi task keywords --pages 200` | `records` 表，`task='keywords'` |
| 词根扫描 | `task keywords` 加 `text=<词根>`，`sort_by=gmv` | 同上 |
| 词 → SKU | `wts.py --keyword "<词>" --pages N --via page --top 20` | `kw_<词>.json` |
| SKU 补维 | `ozon.py detail --offers <sku>` | `detail.json` |
| 卖家身份 | `seller_identity.py --from-json kw_<词>.json --out` | `seller_identity.json` |
| 前台属性 | `pdp_attrs.py --only-sales --limit 30` | `pdp_attrs.json` |
| 口碑 | `ugc.py --sku <sku> --kind both --fast` | `records` / `fe_*` |

---

## 3. W-M 词层闸门（`A11`，全部用比率）

| 闸门 | 公式 | 阈值 | 字段 |
|---|---|---|---|
| 买卖比 | `count ÷ itemsViews` | ≥2 | count, itemsViews |
| 竞争密度 | `uniqSellers ÷ itemsViews` | ≤0.7 优先（越接近 1 越挤） | uniqSellers, itemsViews |
| 供给缺口 | `zrShare` | ≥3% 加分，≥10% 优先捡漏 | zrShare |
| 需求错配 | `usersWithoutInterectionShare` | ≤50%（>50% 说明主图/价格打不动人） | usersWithoutInterectionShare |
| 同质化 | `softQueryShare` | ≤30%（高 = 做差异化难） | softQueryShare |
| 品牌词 | 命中品牌表 → out | — | query |
| 加购转化 | `ca` | ≥20% 才算健康池 | ca |
| 伪需求 | `uniqSellers` | <3 且 count 大 = 单卖家霸屏/伪需求 | uniqSellers |

> 不要在 A11 上用「月搜索量 ≥1000」这类绝对值门槛——窗口长度接口没声明（`period` 实测无效），只能同批数据内比较。

> **闸门是「淘汰明显不可做」，不是「排序工具」**：实测 `сквиш` 词根 50 个长尾词**全部**过比率闸门（宽类目常态：`itemsViews` 只有 20–79，`count` 几千，买卖比天然 50–900）。所以词层全过时不要在闸门上纠结，直接按 `gmv` 取前 5 词进 SKU 层——真正的区分发生在 §4。

**实测样例（2026-12-07，company 6215104）**

| 词 | count | itemsViews | 买卖比 | uniqSellers | ca | zrShare | noInt |
|---|---|---|---|---|---|---|---|
| сквиш банка | 181 | 31 | 5.8 | 20 | 44.8% | 0.6% | 21.0% |
| сквиш медуза | 192 | 22 | 8.7 | 15 | 46.9% | 1.0% | 20.3% |
| сквиш банка газировка | 36 | 23 | 1.6 | 18 | 25.0% | 5.6% | 41.7% |

两个主词都过买卖比，但 `сквиш банка` 的 `itemsViews=31` 与 `A01` 池子 128 个 SKU 明显对不上——进一步证明 itemsViews 是「结果页展示位」不是「全站在售数」，只能当**分母的相对刻度**。

---

## 4. W-S SKU 层（`A01`，绝对值 + 一票否决）

**4.1 池子构造**：`wts.py --keyword` 拉 8 条/页 × N 页，`data/v3` 补销量；`items` 只含有成交的 SKU（零销量不在里面）。

**4.2 一票否决（先砍，再打分）**

| 否决项 | 判据 | 字段 |
|---|---|---|
| 价格带越界 | 超出目标带（如 200–250₽ 之外且无套装逻辑） | avgPrice |
| 体积 | `volume > 0.5L`（跨境头程杀手） | volume |
| 评论沉淀 | `reviews > 200` 且 `soldCount < 50` | reviews, soldCount |
| 断货 | `stock < 30` | stock |
| 付费依赖 | `drr > 15`（广告费占销售额） | drr |
| 坑产不足 | `gmvSum < 100 000`（跨境）/ `< 500 000`（本土备货） | gmvSum + `salesSchema`（FBS 池≈跨境机会，见 §4.2.1） |
| 促销稀释 | `promoRevenueShare > 50%` 且 `avgPrice` 环比下滑 | promoRevenueShare |

**4.2.1 履约结构只做粗估**：rFBS 在平台侧已并入 FBS，同一字段无法区分「中国直发」与「俄本地自发货」，所以这里不设精确闸门，只用三个粗指标交叉看：

| 指标 | 算法 | 判读 |
|---|---|---|
| FBO 独占 GMV 份额 | 仅 `FBO` 的 gmvSum ÷ 池内 gmvSum | ≥50% 放弃，≤20% 加分（份额高 = 平台仓大卖垄断） |
| 含 FBS 的 GMV 份额 | `salesSchema` 含 FBS 的 gmvSum ÷ 总 GMV | ≥60% 视为开放生态，自发货还有位置 |
| 纯 FBS 占比 | `salesSchema == 'FBS'` 的 SKU 占比 | 30–40% = 小卖家盘有厚度但非主流 |

实测（`сквиш банка` 池 128 SKU）：含 FBS 模式 124 个（96.9%）、GMV 82.2%；**纯 FBS 只有 46 个（35.9%）但只吃 4.2% GMV**；FBO 独占 17.8%。含义：自发货玩家数量多、吃量少，可以切；大单仍在 FBO 双模式卖家手里。需要精确跨境名单时才跑 `seller_identity.py`，只跑 Top10 卖家，不整池跑。

**4.3 打分**（无量纲，全部用池内分位）

```
score = 0.30·gmvSum 分位
      + 0.25·(1 − 头部 CR4)
      + 0.20·净利/件（按 SOP 8.1 公式，avgPrice 每周重算）
      + 0.15·pdpToCartConversion 分位
      + 0.10·(1 − reviews/sold 比值)
```

**4.4 渗透率不可算，别硬编**：`data/v3` 只返回窗口内有成交的 SKU，所以「成交 SKU ÷ 在售 SKU」的分子分母都拿不到全站口径。A11 `itemsViews` 不是全站在售数（见 §3）。要么补采前台搜索 total，要么放弃这道闸门。

---

## 5. W-C 竞对（`C01/C03/C04` + 身份）

1. `pdp_attrs.py --only-sales --limit 30` → 真实标题、属性、国家、图集。
2. `ozon.py detail --offers <sku>` → 同 SKU 有多少卖家、价差、谁在跟卖。
3. `ugc.py --sku <sku> --kind both --fast` → 差评关键词 + QA 高频疑问（`--fast` 只抓前 3 页）。
4. `seller_identity.py` → 本土（ИП/ООО）vs 跨境（香港/离岸），与 `gmvSum` 合成份额。
5. 输出「3 个可复制点 + 2 个必须避开的坑」，每条都带 SKU 与链接。

---

## 6. 判读坑（来自 `14-keyword-queries.md`，必须遵守）

1. `period` 参数**全部无效**，主指标是固定窗口累计；要趋势只能定期重采差分。
2. 带 `text` 时 `total` 封顶 `10000`，命中数用逐页累计，不用 total。
3. `total` 随 `sort_by` 变（gmv→9939），不是 bug。
4. lotmi 上 `/app/analytics/search-queries` 白屏，用 `/app/analytics/what-to-sell/all-queries` 或纯 HTTP。
5. 缺 `x-o3-company-id` → 403 `Failed to get company ID`，不是掉登录。
6. `salesSchema` 只有 FBO / FBS / 组合，**rFBS 已被平台并入 FBS**，跨境占比只能靠「纯 FBS 占比 + `seller_identity.py`」粗估，不要追求精确比例。

---

## 7. 节奏

- 周：A11 全量刷一次 → 词层闸门过筛 → 对 3–5 个词跑 `wts.py` → SKU 层否决 + 打分 → 主推池前 5 进 W-C。
- 日：只重采自己链接（soldCount / 排名 / 评论增量）。
- 每周必须重算 `avgPrice` 与净利：实付价会随促销漂移，利润模型不能复用上周。

---

## 8. W-Q 快速选品（默认口径，可调参）

目标：**已锁定类目或词根**时，15 分钟出 3 个候选，不用从头翻类目树。

### 8.1 五步（照顺序跑，每步只做一件事）

| 步 | 时长 | 做什么 | 命令 |
|---|---|---|---|
| 0 定词根 | 2 min | 拿同族长尾词，不凭空想词 | `ozon.py --account lotmi task keywords --text "<词根>" --pages 1 --limit 50 --sort gmv --out kw_roots.json`（`sort_dir` 模板里已是 desc） |
| 1 词层过闸 | 3 min | 按 §3 比率闸门留 3–5 个词（买卖比、卖家密度、zr、noInt、soft、ca） | `quickpick.py kw_roots.json --mode fast` 只看结构段 |
| 2 拉 SKU 池 | 5 min | 每个候选词跑一次，落 `kw_<词>.json` | `wts.py --keyword "<词>" --pages 2 --via page --top 20` |
| 3 结构 + 打分 | 2 min | 头部 4 占比、品牌 CR3、FBS 份额、FBO 独占、新品 90 天占比；SKU 分 A/B/C 档 | `quickpick.py ~/.ozon-seller/kw_<词>.json --mode fast --cost <到岸成本₽> --top 12` |
| 4 深筛 A 档前 3 | 5 min | 跟卖数、卖家身份、评论痛点、利润 | `ozon.py detail --offers <sku>`；`seller_identity.py`；`ugc.py --sku <sku> --kind both --fast` |

### 8.2 一眼要看的 4 个数字（其余都是辅助）

1. **坑产档位**：A 档（跨境 ≥10 万₽/月、本土 ≥50 万）才算能养活链接；B 档（≥3 万）可试但要投流；C 档放弃。
2. **评论/销量比**：`reviews ÷ soldCount`，值越低越好切；评论倒挂（评论 >200 而月销 <50）直接否决。
3. **头部 4 SKU 的 GMV 占比**：>60% 说明流量已被 4 条老链接锁死，新品只能捡漏。
4. **含 FBS 的 GMV 份额**：<30% 说明自发货没位置（rFBS 已并入 FBS，这里就是「非平台仓」的总量）。

### 8.3 默认参数在哪、怎么改

全部在 `configs/pick_default.json`，改文件即改默认，脚本不用动：

| 想改什么 | 字段 | 现在 | 什么时候调 |
|---|---|---|---|
| 坑产门槛 | `gates.tier.a_gmv_cross / a_gmv_local` | 10 万 / 50 万 | 低价品类（客单 <300₽）可降到 6 万；高客单反而要上调 |
| B 档比例 | `gates.tier.b_ratio` | 0.3 | 想放宽试款池就调到 0.5 |
| 硬否决 | `gates.sku.*` | 体积 0.5L、drr 15、促销 50% | 家居大件把 `volume_max` 调到 2；新品期允许促销就调 `promo_share_max` |
| 结构闸门 | `gates.structure.*` | 头部 4 ≤60%、CR3 ≤50%、FBS ≥30% | `fast` 模式默认放宽 CR3（无品牌品类会被误杀），`standard`/`deep` 不放宽 |
| 打分权重 | `score.*` | gmv .30 / 集中度 .25 / 净利 .20 / 加购 .15 / 评论摩擦 .10 | 做现金流优先就把 gmv 提到 .40；做利润优先就加净利权重（需传 `--cost`） |
| 模式 | `modes.fast/standard/deep` | 15 / 30 / 60 条候选 | 新类目用 standard，下单前用 deep |

单次覆盖不动文件：`--mode deep`、`--cost 45`、`--local`（本土口径）、`--relax brand_cr3,fbs_share`。

### 8.4 与三件套的关系

W-Q 是 §3（词层）+ §4（SKU 层）的**串联快捷版**：它不新增口径，只把「词 → SKU → 结构 → 打分」压进一条命令流；W-C 竞对仍然是 §5，四条命令不变。结构读数（品牌/FBS/新品）来自 SKU 池内的 `brand`、`sources`、`nullableCreateDate`，和 WTS 页面同源。
