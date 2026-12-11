# -*- coding: utf-8 -*-
"""owner 2026-12-11 19:5x AskUserQuestion「加到 RM120（推荐）」. Campaign CBO daily budget RM100 → RM120 (+20%):
  MY STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · campaign 120252286111170329
     (12/10 起 ~RM208 / 9 报名, CPL ~23; 为什么我做期货 · ad 120252286118950329 RM112 / 6, CPL 19; report_watch_hourly 12/11 19:48)
Guards: exact name, campaign ACTIVE, current budget exactly RM100, no banned / 🚫 / disapproved ad ad-level ACTIVE under it.
Status is not touched. CONFIRM=true writes and reads back budget + status + each ad's delivery."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.compliance import is_banned
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
settings = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
g = graph_client(settings)
banned = list(settings.compliance.banned_creatives or [])

kid, kname, k_old, k_new = "120252286111170329", "STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207", 10000, 12000

print("APPLY" if CONFIRM else "DRY-RUN")
c = g.get_object(kid, "name,status,effective_status,daily_budget")
ads = g._get_all(f"{kid}/ads", {"fields": "id,name,status,effective_status", "limit": "100"})
act = [a for a in ads if a["status"] == "ACTIVE"]
bad = [a for a in act if "🚫" in a["name"] or a["effective_status"] == "DISAPPROVED" or is_banned(a["name"], banned)]
ok = c["name"] == kname and c["status"] == "ACTIVE" and int(c.get("daily_budget") or 0) == k_old and not bad
print(f"  {'OK' if ok else '⛔'} «{c['name']}» · campaign {kid} · {c['status']}/{c['effective_status']} · "
      f"RM{int(c.get('daily_budget') or 0) // 100} → RM{k_new // 100} · ad 层开着 {len(act)} 支"
      + (f" · ⛔ 禁跑/被拒：{[a['id'] for a in bad]}" if bad else ""))
if not ok:
    raise SystemExit("⛔ 守门没过，什么都没写")
if CONFIRM:
    g.update_daily_budget(kid, k_new)
    time.sleep(3)
    c2 = g.get_object(kid, "status,effective_status,daily_budget")
    print(f"  ✅ 回读 campaign {kid} · {c2['status']}/{c2['effective_status']} · RM{int(c2.get('daily_budget') or 0) // 100}")
    for a in g._get_all(f"{kid}/ads", {"fields": "id,name,status,effective_status,adset{name}", "limit": "100"}):
        if a["status"] == "ACTIVE":
            print(f"       {a['adset']['name']} · {a['name']} · ad {a['id']} → {a['effective_status']}")
print("RAISE NV 1-1-4 1207 DONE" + ("" if CONFIRM else " (dry-run)"))
