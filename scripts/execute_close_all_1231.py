# -*- coding: utf-8 -*-
"""owner 2026-12-31 ~02:0x「广告先暂时关掉」(12/31 → 1/6 live cycle, opened 00:02). Copy of execute_close_all_1223.py with the time rule removed: closes now.
Closes, at the CAMPAIGN layer only, every campaign whose own status is ACTIVE in BOTH accounts (MY 5.0 + SG) as soon as
EITHER condition holds:
  the owner said so (cycle spend 12/31 00:00 → now is printed for the record only).
Ad sets / ads are never touched (same as the monitor's CAP-PAUSE) so the owner can reopen the campaigns himself next cycle.
Refuses to write on any day other than 12/31 (a late run must not close campaigns reopened later).
Reads back every campaign (PAUSED) and every ad in both accounts that is still actually delivering (expected 0).
CONFIRM=true writes only when ① or ② holds; otherwise (or without CONFIRM) it is a dry-run that lists what would close."""
from __future__ import annotations

import datetime as dt
import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
START = dt.date(2026, 12, 31)
DAY = dt.date(2026, 12, 31)
CLOSE_AT = dt.datetime(2026, 12, 31, 0, 0)  # owner 12/31 ~02:0x: close now
SPEND_LINE = float("inf")
ACCTS = (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml"))

now = dt.datetime.utcnow() + dt.timedelta(hours=8)
print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · owner「先暂时关掉」→ campaign 层全关")

clients = {}
total = 0.0
for lab, cfg in ACCTS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    clients[lab] = (s, g)
    sp = sum(float(r.get("spend") or 0) for r in g.account_insights(
        s.meta.account_path, level="account", fields="spend", time_range={"since": START.isoformat(), "until": now.date().isoformat()}))
    total += sp
    print(f"{lab} 周期花费（{START:%m/%d} 起）RM{sp:,.2f}")
print(f"合计 RM{total:,.2f}（12/31 起，关停线 RM9,950 由 monitor 管）")

time_hit = now >= CLOSE_AT
spend_hit = total >= SPEND_LINE
print(f"条件：owner 已下令 = {'是' if time_hit else '否'}")

plan = []
for lab, (s, g) in clients.items():
    rows = g._get_all(s.meta.account_path + "/campaigns", {"fields": "name,status,effective_status,daily_budget", "limit": "500",
                                                          "effective_status": '["ACTIVE","IN_PROCESS","PENDING_REVIEW","WITH_ISSUES"]'})
    live = [r for r in rows if r["status"] == "ACTIVE"]
    print(f"\n■ {lab}：开着的 campaign {len(live)} 个")
    for r in live:
        cb = int(r.get("daily_budget") or 0) // 100
        print(f"   {r['name']} · campaign {r['id']} · 实际 {r['effective_status']} · " + (f"CBO RM{cb}" if cb else "ABO"))
        plan.append((lab, g, r))

if not CONFIRM:
    print(f"\n(dry-run) 条件到了会在 campaign 层关 {len(plan)} 个 campaign；ad set / ad 不动")
elif now.date() != DAY:
    print(f"\n⛔ 今天是 {now:%m-%d}，不是 12/31 → 不写")
elif not (time_hit or spend_hit):
    print(f"\n⏸ 条件不满足 → 这次不关")
else:
    why = "owner 下令先关"
    print(f"\n▶ {why} → 在 campaign 层关 {len(plan)} 个")
    for lab, g, r in plan:
        g.update_status(r["id"], "PAUSED")
    time.sleep(5)
    for lab, g, r in plan:
        b = g.get_object(r["id"], "name,status,effective_status")
        ok = b["status"] == "PAUSED"
        print(f"   {'✅ 回读' if ok else '⚠️'} {lab} {b['name']} · campaign {r['id']} → {b['status']} / 实际 {b['effective_status']}")

print("\n-- 读回：两个账户还在投放的 ad")
left = 0
for lab, (s, g) in clients.items():
    ads = g._get_all(s.meta.account_path + "/ads", {"fields": "name,effective_status,campaign{name}", "limit": "500",
                                                   "effective_status": '["ACTIVE"]'})
    left += len(ads)
    print(f"   {lab}: {len(ads)} 支")
    if CONFIRM and (time_hit or spend_hit) and now.date() == DAY:
        for a in ads:
            print(f"   ⚠️ 还在投放 {a['campaign']['name']} · {a['name']} · ad {a['id']}")
print(f"合计 {left} 支在投放")
print("CLOSE ALL 1231 DONE" + ("" if CONFIRM else " (dry-run)"))
