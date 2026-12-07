# -*- coding: utf-8 -*-
"""owner 2026-12-07 AskUserQuestion「3 支 + SG H1 一起加」(after「ok good, 如果要加广告 / 调整，你告诉我」).
Ad-set daily budget RM50 → RM60 (+20%) on the 4 lowest-CPL ad sets (Thursday window 12/03 → 12/07 08:22,
report_watch_hourly; all spent their full RM50 on 12/05 and 12/06):
  MY (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V9  · adset 120252220791070329 (ad 120252220794210329, RM211 / 8, CPL 26)
  MY (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V10 · adset 120252220796780329 (ad 120252220799650329, RM207 / 8, CPL 26)
  MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · H1 · adset 120252236201800329 (ad 120252236202740329, RM152 / 6, CPL 25)
  SG (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · H1 · adset 120250907874940521 (ad 120250907876290521, RM238 / 7, CPL 34)
Guards (all four must pass or nothing is written): exact ad set name, ad set ACTIVE, parent campaign ACTIVE and the expected
campaign, current budget exactly RM50, the ad set holds exactly one ad-level ACTIVE ad = the expected ad id.
Status is not touched. CONFIRM=true writes and reads back budget + status + effective_status of the ad set and its ad."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
OLD, NEW = 5000, 6000
JOBS = {
    "config.my5.yaml": [
        ("120252220791070329", "News | MY 28+ · V9", "120252220777470329", "120252220794210329"),
        ("120252220796780329", "News | MY 28+ · V10", "120252220777470329", "120252220799650329"),
        ("120252236201800329", "News | MY 28+ · H1", "120252236198990329", "120252236202740329"),
    ],
    "config.sg.yaml": [
        ("120250907874940521", "Broad | SG 28+ · H1", "120250907821230521", "120250907876290521"),
    ],
}

print("APPLY" if CONFIRM else "DRY-RUN")
plan = []
for cfg, jobs in JOBS.items():
    g = graph_client(load_settings(REPO_ROOT / "config" / cfg))
    print(f"######## {cfg}")
    for sid, name, cid, ad_id in jobs:
        s = g.get_object(sid, "name,status,effective_status,daily_budget,campaign{id,name,status}")
        ads = g._get_all(f"{sid}/ads", {"fields": "id,name,status,effective_status", "limit": "50"})
        active = [a for a in ads if a["status"] == "ACTIVE"]
        camp = s.get("campaign") or {}
        budget = int(s.get("daily_budget") or 0)
        ok = (s["name"] == name and s["status"] == "ACTIVE" and camp.get("id") == cid
              and camp.get("status") == "ACTIVE" and budget == OLD
              and [a["id"] for a in active] == [ad_id])
        print(f"  {'OK' if ok else '⛔'} {camp.get('name')} › {s['name']} · adset {sid} · "
              f"{s['status']}/{s['effective_status']} · RM{budget // 100} → RM{NEW // 100} · "
              f"在跑 ad：{', '.join(a['name'] + ' · ad ' + a['id'] for a in active) or '无'}")
        plan.append((g, sid, ad_id, ok))
if not all(p[3] for p in plan):
    raise SystemExit("⛔ 守门没过，什么都没写")
for g, sid, ad_id, _ in plan:
    if CONFIRM:
        g.update_daily_budget(sid, NEW)
        time.sleep(3)
        s = g.get_object(sid, "status,effective_status,daily_budget")
        a = g.get_object(ad_id, "status,effective_status")
        print(f"  ✅ 回读 adset {sid} · {s['status']}/{s['effective_status']} · RM{int(s.get('daily_budget') or 0) // 100}"
              f" · ad {ad_id} {a['status']}/{a['effective_status']}")
print("RAISE 4 ADSETS 1207 DONE" + ("" if CONFIRM else " (dry-run)"))
