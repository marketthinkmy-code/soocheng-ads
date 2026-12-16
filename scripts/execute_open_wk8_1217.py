# -*- coding: utf-8 -*-
"""owner 2026-12-16「照计划，但是要确保 ad set & ad 都有开到。00:00 开这 8 个，不设上限。预算 都先放 RM50，再慢慢加 20%」.
Thursday 12/17 00:00 MYT (12/23 Wednesday Webinarkit replay cycle). The 8 (Webinarkit) campaigns of the 12/02 cycle:
  MY  BROAD MY | 1-1-5 | 1017 · 120251454704570329          SG  CBO · LAL INVEST LUX | 1-3-3 | 1120 · 120250705919180521
      BEST CPA · Broad | 1-1-3 | 1120 · 120251993979260329      CBO · BO NEWS BEER | 1-3-3 | 1126 · 120250808660410521
      LOW CPL · Broad | 1-1-3 | 1120 · 120251993985380329
      CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · 120251995650640329
      CBO · BO | 1-1-3 | 1130 · 120252152142080329
      CBO · NEWS | 1-1-3 | 1130 · 120252152143790329
Per campaign: CBO daily budget → RM50, then campaign → ACTIVE. Ads that will deliver = ad ACTIVE + ad set ACTIVE (24 at the
12/16 inventory, MY 15 / SG 9); their ad set / ad are not touched (already ACTIVE). Ads PAUSED inside (closed by the monitor
or the owner) stay closed. Refuses a campaign when: name / account / (Webinarkit) prefix mismatch, not CBO, a banned / 🚫 /
DISAPPROVED / WITH_ISSUES ad is ad-level ACTIVE, or 0 deliverable ads. Refuses writes before 12/17 00:00 MYT. No spend cap
(cap_myr 0). Reads back campaign budget + every deliverable ad's campaign / ad set / ad status and effective_status.
CONFIRM=true writes; otherwise dry-run."""
from __future__ import annotations

import datetime as dt
import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
NOT_BEFORE = dt.datetime(2026, 12, 17, 0, 0)
NEW_BUDGET = 5000  # RM50 in cents
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")
TARGETS = [
    ("config.my5.yaml", "120251454704570329", "BROAD MY | 1-1-5 | 1017"),
    ("config.my5.yaml", "120251993979260329", "BEST CPA · Broad | 1-1-3 | 1120"),
    ("config.my5.yaml", "120251993985380329", "LOW CPL · Broad | 1-1-3 | 1120"),
    ("config.my5.yaml", "120251995650640329", "CBO · LUX BEER OMAKASE | 1-3-3 | 1120"),
    ("config.my5.yaml", "120252152142080329", "CBO · BO | 1-1-3 | 1130"),
    ("config.my5.yaml", "120252152143790329", "CBO · NEWS | 1-1-3 | 1130"),
    ("config.sg.yaml", "120250705919180521", "CBO · LAL INVEST LUX | 1-3-3 | 1120"),
    ("config.sg.yaml", "120250808660410521", "CBO · BO NEWS BEER | 1-3-3 | 1126"),
]

now = dt.datetime.utcnow() + dt.timedelta(hours=8)
print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · 12/17 00:00 开 8 个 Webinarkit campaign · 预算各 RM50 · 无上限")
if CONFIRM:
    assert now >= NOT_BEFORE, f"scheduled for {NOT_BEFORE:%m-%d %H:%M} MYT — refusing earlier"

plan = []
for cfg, cid, must in TARGETS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    c = g.get_object(cid, "name,status,effective_status,daily_budget,account_id")
    cb = int(c.get("daily_budget") or 0)
    print(f"\n■ {c['name']} · campaign {cid} · {c['status']} → 实际 {c['effective_status']} · CBO RM{cb // 100} → RM{NEW_BUDGET // 100}")
    assert must in c["name"], (cid, c["name"])
    assert c["name"].lower().startswith("(webinarkit)"), ("not a Webinarkit campaign", c["name"])
    assert s.meta.account_path == "act_" + str(c["account_id"]), (cfg, c["account_id"])
    assert cb > 0, ("not CBO", cid)
    ads = g._get_all(cid + "/ads", {"fields": "name,status,effective_status,adset{id,name,status}", "limit": "200"})
    bad = lambda a: compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"] or a["effective_status"] in BAD_EFF
    armed_bad = [a for a in ads if a["status"] == "ACTIVE" and bad(a)]
    live = [a for a in ads if a["status"] == "ACTIVE" and a["adset"]["status"] == "ACTIVE" and not bad(a)]
    for a in live:
        print(f"   会投放：{a['adset']['name']} · {a['name']} · ad {a['id']}（ad set {a['adset']['status']} / ad {a['status']}）")
    if armed_bad:
        for a in armed_bad:
            print(f"   ⛔ 禁跑/被拒 ad 层开着：{a['name']} · ad {a['id']} · {a['effective_status']}")
        print("   ⛔ 这个 campaign 不开")
        continue
    if not live:
        print("   ⛔ 没有会投放的 ad → 不开")
        continue
    plan.append((s, g, cid, c, live))

print(f"\n合计：{len(plan)} 个 campaign · {sum(len(p[4]) for p in plan)} 支会投放 · 日预算 RM{len(plan) * NEW_BUDGET // 100}")
if CONFIRM:
    for s, g, cid, c, live in plan:
        if int(c.get("daily_budget") or 0) != NEW_BUDGET:
            g.update_daily_budget(cid, NEW_BUDGET)
        if c["status"] != "ACTIVE":
            g.update_status(cid, "ACTIVE")
        time.sleep(2)
    for s, g, cid, c, live in plan:
        c2 = g.get_object(cid, "name,status,effective_status,daily_budget")
        print(f"\n{'✅' if c2['status'] == 'ACTIVE' and int(c2.get('daily_budget') or 0) == NEW_BUDGET else '⚠️'} 回读 {c2['name']} · campaign {cid}"
              f" → {c2['status']} / 实际 {c2['effective_status']} · RM{int(c2.get('daily_budget') or 0) // 100}")
        rows = []
        for _ in range(10):
            time.sleep(6)
            rows = [g.get_object(a["id"], "name,status,effective_status,adset{name,status},campaign{status}") for a in live]
            if all(r["effective_status"] == "ACTIVE" for r in rows):
                break
        for r in rows:
            ok = (r["campaign"]["status"], r["adset"]["status"], r["status"]) == ("ACTIVE",) * 3
            print(f"   {'✅' if ok and r['effective_status'] == 'ACTIVE' else '⚠️'} {r['adset']['name']} · {r['name']} · ad {r['id']}"
                  f" — campaign {r['campaign']['status']} / ad set {r['adset']['status']} / ad {r['status']} → 实际 {r['effective_status']}")
print("\nOPEN WK8 1217 DONE" + ("" if CONFIRM else " (dry-run)"))
