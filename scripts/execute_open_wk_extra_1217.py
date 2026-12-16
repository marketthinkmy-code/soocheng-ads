# -*- coding: utf-8 -*-
"""owner 2026-12-16 ~16:4x「两个都照建议做」(plan 1) — runs right after execute_open_wk8_1217.py at 12/17 00:00 MYT.
Reopen 12 closed (Webinarkit) ads that had a sale (owner 11/25 rule) or cheap CPL, from report_wk_candidates_1217.py (10/29 → 12/16):
  MY  NEW VIDEO · Broad 1110 › V2 炒了五年 · 120251840432100329     NEW VIDEO · News 1110 › V4 · 120251840059300329 / V5 · 120251840063080329
      BEST CPA 1120 › 盖电脑 · 120251993984490329                     LUX BEER OMAKASE 1120 › Luxury 决定变少 · 120251995655320329
      NEW VIDEO · Luxury 1110 › V4 · 120251840364150329                DAY TRADING 1017 › korea · 120251455974450329
  SG  TRAVEL SG 1030 › 年纪大 · 120250144816380521                      BROAD SG 1030 › 年纪大 · 120250144813480521
      LAL INVEST LUX 1120 › Luxury 决定变少 · 120250705935790521        BO NEWS BEER 1126 › BO 决定变少 · 120250808665630521
      NEW VIDEO · Broad 1110 › V4 · 120250544546540521
Per ad: ad → ACTIVE, its ad set → ACTIVE, its campaign → ACTIVE. Budget (owner「预算都先放 RM50」): a CBO campaign NOT in the 8
of execute_open_wk8_1217 → RM50; an ABO ad set → RM50. Guards: (Webinarkit) prefix, not banned / 🚫 / DISAPPROVED / WITH_ISSUES;
when a campaign is opened, no OTHER ad under it may become deliverable (ad ACTIVE + ad set ACTIVE) except the 8's own 24 ads and
these targets — else that campaign is refused. Refuses writes before 12/17 00:00 MYT. Reads back every target ad's 3 layers +
effective_status. CONFIRM=true writes; otherwise dry-run."""
from __future__ import annotations

import datetime as dt
import os
import time
from collections import defaultdict

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
NOT_BEFORE = dt.datetime(2026, 12, 17, 0, 0)
RM50 = 5000
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")
OPEN8 = {"120251454704570329", "120251993979260329", "120251993985380329", "120251995650640329", "120252152142080329",
         "120252152143790329", "120250705919180521", "120250808660410521"}
TARGETS = {
    "config.my5.yaml": ["120251840432100329", "120251840059300329", "120251840063080329", "120251993984490329",
                        "120251995655320329", "120251840364150329", "120251455974450329"],
    "config.sg.yaml": ["120250144816380521", "120250144813480521", "120250705935790521", "120250808665630521",
                       "120250544546540521"],
}

now = dt.datetime.utcnow() + dt.timedelta(hours=8)
print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · 12/17 00:00 加开 12 支有成绩的 Webinarkit 广告 · 预算 RM50")
if CONFIRM:
    assert now >= NOT_BEFORE, f"scheduled for {NOT_BEFORE:%m-%d %H:%M} MYT — refusing earlier"

work = []
for cfg, ids in TARGETS.items():
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    bad = lambda a: compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"] or a["effective_status"] in BAD_EFF
    by_camp = defaultdict(list)
    for aid in ids:
        a = g.get_object(aid, "name,status,effective_status,adset{id,name,status,daily_budget},campaign{id,name,status,daily_budget}")
        assert a["campaign"]["name"].lower().startswith("(webinarkit)"), (aid, a["campaign"]["name"])
        assert not bad(a), ("banned / rejected", aid, a["name"], a["effective_status"])
        by_camp[a["campaign"]["id"]].append(a)
    for cid, ads in by_camp.items():
        c = ads[0]["campaign"]
        cb = int(c.get("daily_budget") or 0)
        tgt = {a["id"] for a in ads}
        tgt_sets = {a["adset"]["id"] for a in ads}
        others = g._get_all(cid + "/ads", {"fields": "name,status,effective_status,adset{id,status}", "limit": "200"})
        # after the change: target ads + their ad sets ACTIVE → anything else ad-ACTIVE in those or other ACTIVE ad sets would deliver
        extra = [o for o in others if o["id"] not in tgt and o["status"] == "ACTIVE"
                 and (o["adset"]["status"] == "ACTIVE" or o["adset"]["id"] in tgt_sets)]
        if cid in OPEN8:
            extra = [o for o in extra if bad(o)]  # the 8's own deliverable ads are expected; only armed banned ones block
        print(f"\n■ {c['name']} · campaign {cid} · {c['status']} · " + (f"CBO RM{cb // 100}" + ("" if cid in OPEN8 else f" → RM{RM50 // 100}") if cb else "ABO"))
        for a in ads:
            ab = int(a["adset"].get("daily_budget") or 0)
            print(f"   开：{a['adset']['name']} · {a['name']} · ad {a['id']} · ad {a['status']} / ad set {a['adset']['status']}"
                  + (f" · ad set RM{ab // 100} → RM{RM50 // 100}" if ab else ""))
        if extra:
            for o in extra:
                print(f"   ⛔ 会跟着上线的其他 ad：{o['name']} · ad {o['id']} · {o['effective_status']}")
            print("   ⛔ 这个 campaign 不动")
            continue
        work.append((g, cid, c, ads))

print(f"\n合计 {sum(len(w[3]) for w in work)} 支 ad · {len(work)} 个 campaign")
if CONFIRM:
    for g, cid, c, ads in work:
        for a in ads:
            if int(a["adset"].get("daily_budget") or 0) and int(a["adset"]["daily_budget"]) != RM50:
                g.update_daily_budget(a["adset"]["id"], RM50)
            if a["adset"]["status"] != "ACTIVE":
                g.update_status(a["adset"]["id"], "ACTIVE")
            if a["status"] != "ACTIVE":
                g.update_status(a["id"], "ACTIVE")
        if cid not in OPEN8 and int(c.get("daily_budget") or 0) and int(c["daily_budget"]) != RM50:
            g.update_daily_budget(cid, RM50)
        if c["status"] != "ACTIVE":
            g.update_status(cid, "ACTIVE")
        time.sleep(2)
    for g, cid, c, ads in work:
        c2 = g.get_object(cid, "name,status,effective_status,daily_budget")
        cb = int(c2.get("daily_budget") or 0)
        print(f"\n{'✅' if c2['status'] == 'ACTIVE' else '⚠️'} 回读 {c2['name']} · campaign {cid} → {c2['status']} / 实际 {c2['effective_status']}"
              + (f" · CBO RM{cb // 100}" if cb else " · ABO"))
        rows = []
        for _ in range(10):
            time.sleep(6)
            rows = [g.get_object(a["id"], "name,status,effective_status,adset{name,status,daily_budget},campaign{status}") for a in ads]
            if all(r["effective_status"] == "ACTIVE" for r in rows):
                break
        for r in rows:
            ok = (r["campaign"]["status"], r["adset"]["status"], r["status"]) == ("ACTIVE",) * 3
            ab = int(r["adset"].get("daily_budget") or 0)
            print(f"   {'✅' if ok and r['effective_status'] == 'ACTIVE' else '⚠️'} {r['adset']['name']} · {r['name']} · ad {r['id']}"
                  f" — campaign {r['campaign']['status']} / ad set {r['adset']['status']} / ad {r['status']} → 实际 {r['effective_status']}"
                  + (f" · ad set RM{ab // 100}" if ab else ""))
print("\nOPEN WK EXTRA 1217 DONE" + ("" if CONFIRM else " (dry-run)"))
