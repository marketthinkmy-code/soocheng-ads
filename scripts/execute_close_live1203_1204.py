# -*- coding: utf-8 -*-
"""owner 2026-12-04「MY SG 的全部都要重新建。关掉旧的，你昨天建的。」
Campaign-layer PAUSE of exactly the two (LIVE) NEW VIDEO 1203 campaigns built on the wrong pixel (1338380974889410 + custom
conversion), now replaced by the 1204 rebuilds on the owner's original pixel 2602956993413536 COMPLETE_REGISTRATION:
  MY 5.0  (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · campaign 120252220777470329
  SG      (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · campaign 120250907821230521
Ad sets / ads are not touched. Asserts the 1204 replacements exist first. Reads back the campaign and every ad's delivery.
Owner-closed = final. CONFIRM=true writes; otherwise dry-run."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
TARGETS = (("MY", "config.my5.yaml", "120252220777470329", "(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203",
            "120252236198990329", "(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204"),
           ("SG", "config.sg.yaml", "120250907821230521", "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203",
            "120250930263150521", "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204"))
print("APPLY" if CONFIRM else "DRY-RUN")
for lab, cfg, cid, name, new_id, new_name in TARGETS:
    g = graph_client(load_settings(REPO_ROOT / "config" / cfg))
    n = g.get_object(new_id, "name,status")
    assert n["name"] == new_name, n
    c = g.get_object(cid, "name,status,effective_status")
    assert c["name"] == name, c
    ads = g._get_all(cid + "/ads", {"fields": "name,effective_status", "limit": "100"})
    live = [a for a in ads if a["effective_status"] == "ACTIVE"]
    print(f"  {lab} 旧 «{c['name']}» · campaign {cid} · 现在 {c['status']}/{c['effective_status']} · 在投放的 ad {len(live)}"
          f" · 新的 «{n['name']}» {new_id} = {n['status']}")
    if CONFIRM and c["status"] != "PAUSED":
        g.update_status(cid, "PAUSED")
        time.sleep(5)
    if CONFIRM:
        b = g.get_object(cid, "status,effective_status")
        still = [a for a in g._get_all(cid + "/ads", {"fields": "name,effective_status", "limit": "100"}) if a["effective_status"] == "ACTIVE"]
        print(f"  ✅ {lab} 回读 campaign {b['status']}/{b['effective_status']} · 还在投放的 ad {len(still)}")
        assert b["status"] == "PAUSED" and not still, (b, still)
print("CLOSE LIVE 1203 DONE" + ("" if CONFIRM else " (dry-run)"))
