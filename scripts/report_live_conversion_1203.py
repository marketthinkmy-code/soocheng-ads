# -*- coding: utf-8 -*-
"""READ-ONLY: owner 2026-12-02 22:4x「先暂停，全部换去 http://soochenginvesting.com/ 下一场换老师直播」→ 范围「只有 9 支新视频」.
The new page (soochenginvesting.com → /register-page or /1-page-187152, form redirectUrl https://soochenginvesting.com/thank-you)
is not Webinarkit, so the current Webinarkit custom conversion (rule «webinarkit-thankyou») would never fire for it.
Lists every custom conversion (pixels 1338380974889410 / 2602956993413536) in MY 5.0 + SG (id, name, rule, archived, last fired) and the
pixel's last-7-day PageView URLs containing «thank» — to see whether a /thank-you conversion already exists and fires.
Nothing is written."""
from __future__ import annotations

import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

PIXELS = ("1338380974889410", "2602956993413536")  # conversions live on 1338…; ad sets' pixel_id field is 2602…
for cfg in ("config.sg.yaml", "config.my5.yaml"):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    rows = g._get_all(s.meta.account_path + "/customconversions",
                      {"fields": "id,name,rule,is_archived,last_fired_time,creation_time,custom_event_type,pixel{id}", "limit": "200"})
    print(f"\n=== {cfg} {s.meta.account_path}: {len(rows)} custom conversions")
    for r in rows:
        print(f"  {r['id']} «{r.get('name')}» pixel {(r.get('pixel') or {}).get('id')} · {r.get('custom_event_type')} · archived {r.get('is_archived')}"
              f" · created {str(r.get('creation_time'))[:10]} · last fired {r.get('last_fired_time')}\n      rule {r.get('rule')}")
g = graph_client(load_settings(REPO_ROOT / "config" / "config.sg.yaml"))
now = int(time.time())
for PIXEL, agg in [(px, a) for px in PIXELS for a in ("url", "event")]:
    try:
        st = g._get_all(f"{PIXEL}/stats", {"aggregation": agg, "start_time": str(now - 7 * 86400), "end_time": str(now)})
    except Exception as e:                                                   # noqa: BLE001
        print(f"\npixel stats {agg}: 读不到 {str(e)[:160]}"); continue
    tot = {}
    for b in st:
        for d in b.get("data") or []:
            k = d.get("value")
            tot[k] = tot.get(k, 0) + int(d.get("count") or 0)
    keep = {k: v for k, v in tot.items() if agg == "event" or "thank" in str(k).lower()}
    print(f"\npixel {PIXEL} 最近 7 天 {agg}（{len(st)} 个时段）:")
    for k, v in sorted(keep.items(), key=lambda x: -x[1])[:25]:
        print(f"  {v:>6}  {k}")
print("\nLIVE CONVERSION 1203 DONE (read-only)")
