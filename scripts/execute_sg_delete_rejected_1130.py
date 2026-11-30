# -*- coding: utf-8 -*-
"""owner 2026-11-30 08:5x「删」— DELETE the 3 SG「用我的方法」ads Meta rejected 11/29 17:16–17:25 in
(Webinarkit) [SG] STOCKBLOOM | CBO · BO NEWS BEER | 1-3-3 | 1126 · campaign 120250808660410521 (no appeal).
Only these 3 ads are deleted; the campaign / ad sets / other ads are not touched (campaign stays ACTIVE with its 6 other ads).
Each ad is asserted: exact name, effective_status DISAPPROVED, expected campaign + ad set. CONFIRM=true writes, then reads back
DELETED and lists the campaign's remaining ads with their effective_status."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
CAMP = "120250808660410521"
NAME = "Video：用我的方法"
ADS = {"120250808662680521": "Business Owner | SG 28+",
       "120250808669380521": "Beer | SG 28+",
       "120250808667530521": "News | SG 28+"}
g = graph_client(load_settings(REPO_ROOT / "config" / "config.sg.yaml"))
for aid, adset in ADS.items():
    a = g.get_object(aid, "name,status,effective_status,campaign{id,name,status},adset{name,status}")
    assert a["name"] == NAME and a["effective_status"] == "DISAPPROVED" and a["campaign"]["id"] == CAMP \
        and a["adset"]["name"] == adset, f"{aid}: {a}"
    print(f"  DELETE {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {aid} · "
          f"campaign {a['campaign']['status']} / ad set {a['adset']['status']} / ad {a['status']} → {a['effective_status']}")
    if CONFIRM:
        g._request("POST", aid, data={"status": "DELETED"}); time.sleep(1)
        print(f"    ✅ 回读 {g.get_object(aid, 'status')['status']}")
print("\n-- campaign 里其余的 ad:")
for r in g._get_all(CAMP + "/ads", {"fields": "name,status,effective_status,adset{name}", "limit": "100"}):
    print(f"   {r['adset']['name']} · {r['name']} · ad {r['id']} — ad {r['status']} → {r['effective_status']}")
print("SG DELETE REJECTED 1130 DONE" + ("" if CONFIRM else " (dry-run)"))
