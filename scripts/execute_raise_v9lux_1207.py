# -*- coding: utf-8 -*-
"""owner 2026-12-07 AskUserQuestion「两个都加（推荐）」(after「还有什么要我决定的吗」). +20% on two MY budget owners
(Thursday window 12/03 → 12/07 09:45, report_watch_hourly; both spent their full budget on 12/06, META read):
  ad set  STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V9 · adset 120252236204740329
          (ad 120252236205060329, RM177 / 6, CPL 29)                                   RM50 → RM60
  campaign STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · campaign 120251390705930329 (CBO; korea / 盖电脑 / 年纪大,
          RM443 / 13, CPL 34; 12/05 RM98.91, 12/06 RM102.97)                         RM100 → RM120
Guards (both must pass or nothing is written): exact name, ACTIVE (ad set: parent campaign ACTIVE + expected campaign +
exactly one ad-level ACTIVE ad = the expected ad), current budget exactly the old amount, no banned / 🚫 / disapproved ad
ad-level ACTIVE under the owner. Status is not touched. CONFIRM=true writes and reads back budget + status + ad delivery."""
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

ADSET = ("120252236204740329", "News | MY 28+ · V9", "120252236198990329", "120252236205060329", 5000, 6000)
CAMPAIGN = ("120251390705930329", "STOCKBLOOM | LUXURY MY | 1-1-4 | 1012", 10000, 12000)


def armed(parent_id: str):
    ads = g._get_all(f"{parent_id}/ads", {"fields": "id,name,status,effective_status", "limit": "100"})
    act = [a for a in ads if a["status"] == "ACTIVE"]
    bad = [a for a in act if "🚫" in a["name"] or a["effective_status"] == "DISAPPROVED" or is_banned(a["name"], banned)]
    return act, bad


print("APPLY" if CONFIRM else "DRY-RUN")
sid, sname, cid, ad_id, s_old, s_new = ADSET
s = g.get_object(sid, "name,status,effective_status,daily_budget,campaign{id,name,status}")
s_act, s_bad = armed(sid)
camp = s.get("campaign") or {}
ok1 = (s["name"] == sname and s["status"] == "ACTIVE" and camp.get("id") == cid and camp.get("status") == "ACTIVE"
       and int(s.get("daily_budget") or 0) == s_old and [a["id"] for a in s_act] == [ad_id] and not s_bad)
print(f"  {'OK' if ok1 else '⛔'} {camp.get('name')} › {s['name']} · adset {sid} · {s['status']}/{s['effective_status']} · "
      f"RM{int(s.get('daily_budget') or 0) // 100} → RM{s_new // 100} · 在跑 ad：{', '.join(a['name'] + ' · ad ' + a['id'] for a in s_act) or '无'}"
      + (f" · ⛔ 禁跑/被拒：{[a['id'] for a in s_bad]}" if s_bad else ""))

kid, kname, k_old, k_new = CAMPAIGN
c = g.get_object(kid, "name,status,effective_status,daily_budget")
c_act, c_bad = armed(kid)
ok2 = c["name"] == kname and c["status"] == "ACTIVE" and int(c.get("daily_budget") or 0) == k_old and not c_bad
print(f"  {'OK' if ok2 else '⛔'} «{c['name']}» · campaign {kid} · {c['status']}/{c['effective_status']} · "
      f"RM{int(c.get('daily_budget') or 0) // 100} → RM{k_new // 100} · ad 层开着 {len(c_act)} 支"
      + (f" · ⛔ 禁跑/被拒：{[a['id'] for a in c_bad]}" if c_bad else ""))
if not (ok1 and ok2):
    raise SystemExit("⛔ 守门没过，什么都没写")
if CONFIRM:
    g.update_daily_budget(sid, s_new)
    g.update_daily_budget(kid, k_new)
    time.sleep(3)
    s2 = g.get_object(sid, "status,effective_status,daily_budget")
    a2 = g.get_object(ad_id, "status,effective_status")
    print(f"  ✅ 回读 adset {sid} · {s2['status']}/{s2['effective_status']} · RM{int(s2.get('daily_budget') or 0) // 100}"
          f" · ad {ad_id} {a2['status']}/{a2['effective_status']}")
    c2 = g.get_object(kid, "status,effective_status,daily_budget")
    print(f"  ✅ 回读 campaign {kid} · {c2['status']}/{c2['effective_status']} · RM{int(c2.get('daily_budget') or 0) // 100}")
    for a in g._get_all(f"{kid}/ads", {"fields": "id,name,status,effective_status,adset{name}", "limit": "100"}):
        if a["status"] == "ACTIVE":
            print(f"       {a['adset']['name']} · {a['name']} · ad {a['id']} → {a['effective_status']}")
print("RAISE V9 + LUXURY 1207 DONE" + ("" if CONFIRM else " (dry-run)"))
