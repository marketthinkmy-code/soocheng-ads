# -*- coding: utf-8 -*-
"""owner 2026-12-13 11:5x AskUserQuestion「周一 00:05 有条件加（推荐）」: Monday 12/14 00:05 MYT raise
  [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 · campaign 120251063995290521 (CBO) RM100 → RM120 (+20%)
ONLY if its Sat+Sun (12/12–12/13) CPL is ≤ RM30 with ≥1 报名 (Meta pixel CompleteRegistration, campaign level).
Basis (12/12 12:24 open → 12/13 11:48, report_watch_hourly): 1 分钟说服你 · ad 120251063996360521 RM92 / 5 (CPL 18),
怕的其实是「不懂」 · ad 120251063996530521 RM32 / 1, other 2 ads RM16 / 0 → campaign ≈ RM140 / 6 ≈ CPL 23.
Mon–Wed registrants attend better (11/11: 30% vs Thu–Sun 4%).
Guards: exact name, campaign ACTIVE, budget exactly RM100 (someone changed it → don't touch), no banned / 🚫 /
disapproved ad ad-level ACTIVE under it, refuses writes before 2026-12-14 00:00 MYT. Status is not touched.
CONFIRM=true writes and reads back budget + each ad's delivery; otherwise dry-run."""
from __future__ import annotations

import datetime as dt
import json
import os
import time

from adbot.commands import graph_client
from adbot.compliance import is_banned
from adbot.monitor_cpl import extract_results
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
NOW = dt.datetime.utcnow() + dt.timedelta(hours=8)
GO = dt.datetime(2026, 12, 14, 0, 0)
D0, D1, MAXCPL = dt.date(2026, 12, 12), dt.date(2026, 12, 13), 30.0
TOK = "offsite_conversion.fb_pixel_complete_registration"
CID, CNAME, OLD, NEW = "120251063995290521", "[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212", 10000, 12000

s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
g = graph_client(s)
banned = list(s.compliance.banned_creatives or [])
print(f"现在 {NOW:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · 判断窗口 {D0:%m/%d}–{D1:%m/%d}（周六+周日）")
if CONFIRM:
    assert NOW >= GO, "owner said Monday 00:05 — refusing before 2026-12-14 00:00 MYT"

c = g.get_object(CID, "name,status,effective_status,daily_budget")
rows = g._get_all(CID + "/insights", {"fields": "spend,actions", "time_range": json.dumps({"since": D0.isoformat(), "until": D1.isoformat()})})
sp = sum(float(r.get("spend") or 0) for r in rows)
rg = sum(extract_results(r.get("actions"), TOK) for r in rows)
cpl = sp / rg if rg else float("inf")
ads = g._get_all(f"{CID}/ads", {"fields": "id,name,status,effective_status,adset{name,status}", "limit": "100"})
act = [a for a in ads if a["status"] == "ACTIVE"]
bad = [a for a in act if "🚫" in a["name"] or a["effective_status"] == "DISAPPROVED" or is_banned(a["name"], banned)]
cur = int(c.get("daily_budget") or 0)
print(f"  «{c['name']}» · campaign {CID} · {c['status']}/{c['effective_status']} · RM{cur / 100:g}")
print(f"  周六+周日 RM{sp:.2f} / {rg:.0f} 报名 · CPL {cpl:.1f}")
for a in act:
    print(f"    {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['effective_status']}")
why = []
if NOW < GO:
    why.append("还没到周一 00:00，周日还没过完")
if not (rg >= 1 and cpl <= MAXCPL):
    why.append(f"周六+周日不稳（{rg:.0f} 报名，CPL {cpl:.1f}，要 ≥1 报名且 ≤{MAXCPL:.0f}）")
if c["name"] != CNAME:
    why.append(f"名字不对：{c['name']}")
if c["status"] != "ACTIVE":
    why.append("campaign 不是 ACTIVE（有人关了？）")
if cur != OLD:
    why.append(f"预算现在是 RM{cur / 100:g}，不是 RM{OLD / 100:g}（有人改过）→ 不动")
if bad:
    why.append(f"底下有禁跑 / 被拒 ad 开着：{[a['id'] for a in bad]}")
if why:
    print("  ⏸ 不加：" + "；".join(why))
else:
    print(f"  ✅ 稳 → campaign {CID} RM{OLD / 100:g} → RM{NEW / 100:g}")
    if CONFIRM:
        g.update_daily_budget(CID, NEW)
        time.sleep(3)
        c2 = g.get_object(CID, "status,effective_status,daily_budget")
        print(f"  ✅ 回读 campaign {CID} · {c2['status']}/{c2['effective_status']} · RM{int(c2.get('daily_budget') or 0) / 100:g}")
        for a in g._get_all(f"{CID}/ads", {"fields": "id,name,status,effective_status,adset{name}", "limit": "100"}):
            if a["status"] == "ACTIVE":
                print(f"       {a['adset']['name']} · {a['name']} · ad {a['id']} → {a['effective_status']}")
print("RAISE SG BROAD 1212 → 1214 DONE" + ("" if CONFIRM else " (dry-run)"))
