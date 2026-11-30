# -*- coding: utf-8 -*-
"""owner 2026-11-30「两个都加」(asked「有需要加预算的吗」). Campaign-level (CBO) daily budget RM100 → RM120 (+20%):
  MY (Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017 · campaign 120251454704570329 (Thu-now RM474 / 17, CPL 28, 1 sale)
  MY (Webinarkit) STOCKBLOOM | LOW CPL · Broad | 1-1-3 | 1120 · campaign 120251993985380329 (Thu-now RM484 / 18, CPL 27, 1 sale)
Guards: exact name, campaign ACTIVE, current budget exactly RM100 (anything else → nothing written). Status not touched.
CONFIRM=true writes and reads back budget + status + effective_status of the campaign and its delivering ads."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
JOBS = [("120251454704570329", "(Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017"),
        ("120251993985380329", "(Webinarkit) STOCKBLOOM | LOW CPL · Broad | 1-1-3 | 1120")]
OLD, NEW = 10000, 12000
g = graph_client(load_settings(REPO_ROOT / "config" / "config.my5.yaml"))
print("APPLY" if CONFIRM else "DRY-RUN")
rows = []
for cid, name in JOBS:
    c = g.get_object(cid, "name,status,effective_status,daily_budget")
    ok = c["name"] == name and c["status"] == "ACTIVE" and int(c.get("daily_budget") or 0) == OLD
    print(f"  {'OK' if ok else '⛔'} «{c['name']}» · campaign {cid} · {c['status']}/{c['effective_status']} · "
          f"RM{int(c.get('daily_budget') or 0) // 100} → RM{NEW // 100}")
    rows.append((cid, ok))
if not all(ok for _, ok in rows):
    raise SystemExit("⛔ 守门没过，什么都没写")
for cid, _ in rows:
    if CONFIRM:
        g.update_daily_budget(cid, NEW)
        time.sleep(3)
        b = g.get_object(cid, "status,effective_status,daily_budget")
        print(f"     ✅ 回读 campaign {cid} · {b['status']}/{b['effective_status']} · RM{int(b.get('daily_budget') or 0) // 100}")
    ads = g._get_all(f"{cid}/ads", {"fields": "name,status,effective_status,adset{name}", "limit": "100"})
    for a in ads:
        if a["status"] == "ACTIVE":
            print(f"       {a['adset']['name']} · {a['name']} · ad {a['id']} → {a['effective_status']}")
print("RAISE 2 1130 DONE" + ("" if CONFIRM else " (dry-run)"))
