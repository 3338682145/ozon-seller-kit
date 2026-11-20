#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把浏览器导出的 cookies JSON（Cookie-Editor / EditThisCookie 格式）转成卖家端 cookie jar。

用法:
    python3 jar2cookie.py cookies.json [--ua "Mozilla/5.0 ..."]

产物（覆盖 ~/.config/ozon-seller/）:
    cookie.txt   name=value; name=value ...（含 .ozon.ru 与 .seller.ozon.ru 两个域）
    cookie.ua    UA（与签发它的浏览器一致，否则 307）
    meta.json    company_id / uuid / 来源
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DIR = Path.home() / ".config" / "ozon-seller"
DEFAULT_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("jar", help="cookies JSON 数组")
    ap.add_argument("--ua", default="", help="签发 cookie 的浏览器 UA")
    ap.add_argument("--uuid", default="", help="p8 explainer 用的 uuid（p6 不需要）")
    a = ap.parse_args()

    raw = json.loads(Path(a.jar).read_text(encoding="utf-8"))
    doms = {}
    for c in raw:
        doms.setdefault(c.get("domain", ""), []).append(c)

    cookie = "; ".join(f"{c['name']}={c['value']}" for c in raw if c.get("name"))
    DIR.mkdir(parents=True, exist_ok=True)

    meta = {}
    mp = DIR / "meta.json"
    if mp.exists():
        try:
            meta = json.loads(mp.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            meta = {}
    company = next((c["value"] for c in raw if c["name"] == "sc_company_id"), "")
    meta.update({
        "company_id": company,
        "uuid": a.uuid or meta.get("uuid"),
        "cookie_names": [c["name"] for c in raw],
        "minted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "browser-jar",
        "domains": {d: len(v) for d, v in doms.items()},
    })

    (DIR / "cookie.txt").write_text(cookie, encoding="utf-8")
    (DIR / "cookie.txt").chmod(0o600)
    (DIR / "cookie.ua").write_text(a.ua or DEFAULT_UA, encoding="utf-8")
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"写入 {DIR/'cookie.txt'} | cookies {len(raw)} | company_id {company}")
    print("关键:", " ".join(f"{n}={'Y' if any(c['name']==n for c in raw) else '-'}"
                            for n in ("__Secure-token", "__Secure-product-user-id",
                                      "sc_company_id", "abt_data", "__Secure-ETC")))
    if not company:
        print("✗ 缺 sc_company_id → 卖家端未登录", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
