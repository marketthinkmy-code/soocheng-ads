# -*- coding: utf-8 -*-
"""owner 2026-12-14 11:5x AskUserQuestion「加到 RM86（推荐）」. Ad-set daily budget RM72 → RM86 (+20%):
  MY (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V10 · adset 120252220796780329
     (ad 120252220799650329, 12/10 起 RM331 / 13, CPL 25; report_watch_hourly 12/14 11:48)
Guards: exact ad set name, ad set ACTIVE, parent campaign ACTIVE and the expected campaign, current budget exactly RM72,
the ad set holds exactly one ad-level ACTIVE ad = the expected ad id. CONFIRM=true writes and reads back."""

from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
OLD, NEW = 7200, 8600
JOBS = [
    ("120252220796780329", "News | MY 28+ · V10", "120252220777470329", "120252220799650329"),
]

print("APPLY" if CONFIRM else "DRY-RUN")
g = graph_client(load_settings(REPO_ROOT / "config" / "config.my5.yaml"))
plan = []
for sid, name, cid, ad_id in JOBS:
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
    plan.append((sid, ad_id, ok))
if not all(p[2] for p in plan):
    raise SystemExit("⛔ 守门没过，什么都没写")
for sid, ad_id, _ in plan:
    if CONFIRM:
        g.update_daily_budget(sid, NEW)
        time.sleep(3)
        s = g.get_object(sid, "status,effective_status,daily_budget")
        a = g.get_object(ad_id, "status,effective_status")
        print(f"  ✅ 回读 adset {sid} · {s['status']}/{s['effective_status']} · RM{int(s.get('daily_budget') or 0) // 100}"
              f" · ad {ad_id} {a['status']}/{a['effective_status']}")
print("RAISE MY 1203 V10 → 86 DONE" + ("" if CONFIRM else " (dry-run)"))
