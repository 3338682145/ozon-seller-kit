#!/usr/bin/env python3
import argparse, json, os, sys, datetime

CFG_SKU = {}

def load_cfg(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)

def load_items(paths):
    items, seen, words = [], {}, []
    for p in paths:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        for w in d.get('data') or []:
            if isinstance(w, dict) and w.get('query') is not None:
                words.append(w)
        for it in d.get('items') or []:
            sku = str(it.get('sku') or '')
            if not sku or sku in seen:
                continue
            seen[sku] = 1
            it['_src'] = os.path.basename(p)
            items.append(it)
    return items, words

def word_gates(w, g):
    bad = []
    c, iv = fnum(w.get('count')), fnum(w.get('itemsViews'))
    if iv <= 0 or c / iv < g['buy_sell_ratio_min']: bad.append('买卖比')
    us = fnum(w.get('uniqSellers'))
    if iv > 0 and us / iv > g['seller_density_max']: bad.append('卖家密度')
    if fnum(w.get('usersWithoutInterectionShare')) > g['no_interaction_share_max'] * 100: bad.append('无操作')
    if fnum(w.get('softQueryShare')) > g['soft_share_max'] * 100: bad.append('长尾分散')
    if fnum(w.get('ca')) < g['ca_min'] * 100: bad.append('加购低')
    return bad

def word_bonus(w, g):
    return '蓝海zr' if fnum(w.get('zrShare')) >= g['zr_share_min'] * 100 else ''

def print_words(words, g):
    print('## 词层过闸（%d 词，按 GMV 排）\n' % len(words))
    print('| 词 | count | 展示位 | 买卖比 | 卖家 | ca% | zr% | 无操作% | GMV ₽ | 结论 |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for w in sorted(words, key=lambda x: -fnum(x.get('gmv')))[:40]:
        bad = word_gates(w, g)
        bonus = word_bonus(w, g)
        iv = fnum(w.get('itemsViews'))
        ratio = fnum(w.get('count')) / iv if iv else 0
        print('| %s | %d | %d | %.1f | %d | %.1f | %.1f | %.1f | %.0f | %s |'
              % (w.get('query'), fnum(w.get('count')), iv, ratio, fnum(w.get('uniqSellers')),
                 fnum(w.get('ca')), fnum(w.get('zrShare')), fnum(w.get('usersWithoutInterectionShare')),
                 fnum(w.get('gmv')),
                 ('过' + ('(' + bonus + ')' if bonus else '')) if not bad else '否:' + ','.join(bad)))


def fnum(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d

def pct(rank, n):
    return 0.0 if n <= 1 else rank / (n - 1)

def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    for r, i in enumerate(order):
        out[i] = r
    return out

def is_new(it, days):
    s = it.get('nullableCreateDate') or ''
    if not s:
        return False
    try:
        dt = datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
    except ValueError:
        return False
    return (datetime.datetime.now(datetime.timezone.utc) - dt).days <= days

def structure(items, g):
    gmv = [fnum(i.get('gmvSum')) for i in items]
    total = sum(gmv) or 1.0
    by_brand, fbs, fbo_only = {}, 0.0, 0.0
    for i in items:
        b = (i.get('brand') or 'без бренда').strip().lower()
        by_brand[b] = by_brand.get(b, 0.0) + fnum(i.get('gmvSum'))
        srcs = str(i.get('sources') or '')
        if 'fbs' in srcs:
            fbs += fnum(i.get('gmvSum'))
        if 'fbs' not in srcs and 'fbo' in srcs:
            fbo_only += fnum(i.get('gmvSum'))
    brands = sorted(by_brand.items(), key=lambda x: -x[1])
    cr3 = sum(v for _, v in brands[:3]) / total
    new_share = sum(1 for i in items if is_new(i, g['new_sku_days'])) / max(len(items), 1)
    return {'top4_gmv_share': sum(sorted(gmv, reverse=True)[:4]) / total, 'brand_cr3': cr3,
            'brands': brands[:5], 'fbs_share': fbs / total, 'fbo_only_gmv': fbo_only / total,
            'new_sku_share': new_share, 'n': len(items), 'gmv': total}

def hard_gates(it, g):
    bad = []
    if fnum(it.get('volume')) > g['volume_max']: bad.append('体积>%.1fL' % g['volume_max'])
    if fnum(it.get('reviews')) > g['reviews_over'] and fnum(it.get('soldCount')) < g['sold_under']: bad.append('评论倒挂')
    if fnum(it.get('drr')) > g['drr_max']: bad.append('drr>%g' % g['drr_max'])
    if fnum(it.get('promoRevenueShare')) > g['promo_share_max']: bad.append('促销>%g%%' % g['promo_share_max'])
    return bad

def tier_of(gmv, tier, local):
    a = tier['a_gmv_local'] if local else tier['a_gmv_cross']
    if gmv >= a: return 'A'
    if gmv >= a * tier['b_ratio']: return 'B'
    return 'C'

def structure_gates(st, g, relax):
    bad = []
    if st['top4_gmv_share'] > g['top4_gmv_share_max']: bad.append('头部垄断')
    if 'brand_cr3' not in relax and st['brand_cr3'] > g['brand_cr3_max']: bad.append('品牌垄断')
    if st['fbs_share'] < g['fbs_share_min']: bad.append('自发货太少')
    if st['fbo_only_gmv'] > g['fbo_only_gmv_max']: bad.append('FBO独占过高')
    return bad

def score_items(items, w, cost, mcfg, tier, local):
    pool_gmv = [fnum(i.get('gmvSum')) for i in items if fnum(i.get('gmvSum')) > 0]
    pool_top4 = sum(sorted(pool_gmv, reverse=True)[:4]) / (sum(pool_gmv) or 1.0)
    kept = [i for i in items if not hard_gates(i, CFG_SKU)]
    n = len(kept)
    if not n:
        return [], {}
    gmv = [fnum(i.get('gmvSum')) for i in kept]
    conv = [fnum(i.get('pdpToCartConversion')) for i in kept]
    fr = []
    for i in kept:
        sold = fnum(i.get('soldCount'))
        fr.append(1.0 - min(1.0, fnum(i.get('reviews')) / sold) if sold > 0 else 0.0)
    rg, rc, rf = ranks(gmv), ranks(conv), ranks(fr)
    rm, margins = None, None
    if cost is not None:
        margins = []
        for i in kept:
            price = fnum(i.get('avgPrice'))
            net = price * (1 - mcfg['commission']) - cost - (mcfg['local_logistics_rub'] if local else mcfg['cross_border_logistics_rub'])
            margins.append(net / price if price > 0 else 0.0)
        rm = ranks(margins)
    top4 = pool_top4
    ww = {'gmv': w['gmv'], 'concentration': w['concentration'], 'conv': w['conv'], 'review_friction': w['review_friction']}
    if rm is not None:
        ww['margin'] = w['margin']
    tot = sum(ww.values())
    rows = []
    for idx, i in enumerate(kept):
        s = (ww['gmv'] * pct(rg[idx], n) + ww['concentration'] * (1 - top4)
             + ww['conv'] * pct(rc[idx], n) + ww['review_friction'] * pct(rf[idx], n))
        if rm is not None:
            s += ww['margin'] * pct(rm[idx], n)
        s /= tot or 1.0
        rows.append((s, i, margins[idx] if margins else None,
                     tier_of(fnum(i.get('gmvSum')), tier, local),
                     fnum(i.get('stock')) < CFG_SKU['stock_warn_min']))
    rows.sort(key=lambda x: ('ABC'.index(x[3]), -x[0]))
    return rows, {'top4_gmv_share': top4}

def main():
    global CFG_SKU
    ap = argparse.ArgumentParser(prog='quickpick.py')
    ap.add_argument('kwjson', nargs='+')
    ap.add_argument('--mode', default='fast', choices=['fast', 'standard', 'deep'])
    ap.add_argument('--config', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'configs', 'pick_default.json'))
    ap.add_argument('--cost', type=float, help='到岸成本（₽/件），给了才启用净利分')
    ap.add_argument('--local', action='store_true', help='本土备货口径（A 档 50 万）')
    ap.add_argument('--relax', default='', help='额外放宽的结构闸门，逗号分隔：brand_cr3,fbs_share')
    ap.add_argument('--volume-max', type=float, help='覆盖体积阈值（升），服装类建议 3.0')
    ap.add_argument('--top', type=int)
    ap.add_argument('--out')
    a = ap.parse_args()

    cfg = load_cfg(a.config)
    mode = cfg['modes'][a.mode]
    CFG_SKU = dict(cfg['gates']['sku'])
    if a.volume_max is not None:
        CFG_SKU['volume_max'] = a.volume_max
    g = cfg['gates']['structure']
    tier = cfg['gates']['tier']
    relax = list(mode.get('relax') or []) + [x for x in a.relax.split(',') if x]

    items, words = load_items(a.kwjson)
    if not items:
        if words:
            print_words(words, cfg['gates']['word'])
            print('\n挑 3–5 个「过」的词，逐个 `wts.py --keyword "<词>" --pages 2 --via page --top 20` 拉 SKU 池')
            return 0
        print('没有读到 items 或 data'); return 2
    if words:
        print_words(words, cfg['gates']['word'])
        print()

    st = structure(items, g)
    sg = structure_gates(st, g, relax)
    print('## 池子结构（%d SKU，月度 GMV %.0f₽）\n' % (st['n'], st['gmv']))
    print('| 指标 | 值 | 判读 |')
    print('|---|---|---|')
    print('| 头部 4 SKU GMV 占比 | %.1f%% | %s |' % (st['top4_gmv_share'] * 100, '过' if st['top4_gmv_share'] <= g['top4_gmv_share_max'] else '偏垄断'))
    cr3_relaxed = 'brand_cr3' in relax
    print('| 品牌 CR3 | %.1f%% | %s |' % (st['brand_cr3'] * 100,
          ('放宽' if cr3_relaxed else '过') if st['brand_cr3'] <= g['brand_cr3_max'] or cr3_relaxed else '品牌集中'))
    print('| 含 FBS GMV 份额 | %.1f%% | %s |' % (st['fbs_share'] * 100, '生态开放' if st['fbs_share'] >= g['fbs_share_min'] else '自发货太少'))
    print('| FBO 独占 GMV | %.1f%% | %s |' % (st['fbo_only_gmv'] * 100, '过' if st['fbo_only_gmv'] <= g['fbo_only_gmv_max'] else '平台仓垄断'))
    print('| 新品（%d 天内）占比 | %.1f%% | %s |' % (g['new_sku_days'], st['new_sku_share'] * 100, '有新血' if st['new_sku_share'] >= g['new_sku_share_min'] else '老链接固化'))
    print('\nTop 品牌：' + '、'.join('%s %.1f%%' % (b, v / (st['gmv'] or 1) * 100) for b, v in st['brands']))
    if sg:
        print('\n**结构闸门未过：%s**（可 `--relax %s` 或换词）' % ('、'.join(sg), ','.join(sg)))

    rows, meta = score_items(items, cfg['score'], a.cost, cfg['margin'], tier, a.local)
    if not rows:
        print('\n没有 SKU 通过硬闸门'); return 1
    a_gmv = tier['a_gmv_local'] if a.local else tier['a_gmv_cross']
    dist = {t: sum(1 for r in rows if r[3] == t) for t in 'ABC'}
    reasons = {}
    for i in items:
        for r in hard_gates(i, CFG_SKU):
            reasons[r] = reasons.get(r, 0) + 1
    why = ('（%s）' % '、'.join('%s %d' % (k, v) for k, v in sorted(reasons.items(), key=lambda x: -x[1]))) if reasons else ''
    print('\n## 坑产分档（A≥%.0f₽ / B≥%.0f₽）: A %d、B %d、C %d，硬闸门淘汰 %d%s\n'
          % (a_gmv, a_gmv * tier['b_ratio'], dist['A'], dist['B'], dist['C'], len(items) - len(rows), why))
    n_show = a.top or mode['show']
    print('## 候选榜（Top %d / 过闸 %d）\n' % (min(n_show, len(rows)), len(rows)))
    print('| # | 档 | SKU | 品牌 | 价 ₽ | 销量 | GMV ₽ | 评论 | 加购率 | 履约 | 库存 | 分 |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    out = []
    for k, (s, i, mn, t, low_stock) in enumerate(rows[:n_show], 1):
        print('| %d | %s | %s | %s | %.0f | %d | %.0f | %d | %.1f%% | %s | %.0f%s | %.3f |'
              % (k, t, i['sku'], (i.get('brand') or '')[:14], fnum(i.get('avgPrice')), fnum(i.get('soldCount')),
                 fnum(i.get('gmvSum')), fnum(i.get('reviews')), fnum(i.get('pdpToCartConversion')),
                 i.get('salesSchema') or '-', fnum(i.get('stock')), '⚠' if low_stock else '', s))
        out.append({'rank': k, 'tier': t, 'sku': i['sku'], 'score': round(s, 4), 'name': i.get('name'),
                    'brand': i.get('brand'), 'price': fnum(i.get('avgPrice')), 'sold': fnum(i.get('soldCount')),
                    'gmv': fnum(i.get('gmvSum')), 'reviews': fnum(i.get('reviews')),
                    'conv': fnum(i.get('pdpToCartConversion')), 'schema': i.get('salesSchema'),
                    'seller': i.get('sellerName'), 'stock': fnum(i.get('stock')), 'low_stock': low_stock,
                    'net_margin': mn})
    print('\n深筛建议：A 档前 %d 个跑 `ozon.py detail --offers <sku>` + `seller_identity.py` + `ugc.py --sku <sku> --fast`'
          % mode['deep_candidates'])
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump({'mode': a.mode, 'structure': st, 'structure_gates': sg, 'tiers': dist,
                       'candidates': out}, f, ensure_ascii=False, indent=2)
        print('>> %s' % a.out)
    return 0

if __name__ == '__main__':
    sys.exit(main())
