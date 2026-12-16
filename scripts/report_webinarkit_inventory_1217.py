# -*- coding: utf-8 -*-
"""Read-only. owner 2026-12-16「然后 00:00 帮我开 （webinarkit） 的广告 / 你先 plan 给我看」.
Lists every (Webinarkit) campaign in MY 5.0 + SG: status, budget, ad sets / ads, which ads would deliver if the campaign
layer were opened (ad ACTIVE + ad set ACTIVE), banned / 🚫 / rejected ads armed at ad level, each ad set's 报名转化,
and 10/29 → 12/16 spend / registrations per campaign (Meta, custom conversion of that ad set)."""
from __future__ import annotations

import json
from collections import defaultdict

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")
SINCE, UNTIL = "2026-10-29", "2026-12-16"

for lab, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    camps = g._get_all(s.meta.account_path + "/campaigns", {"fields": "name,status,effective_status,daily_budget,created_time", "limit": "500"})
    wk = [c for c in camps if c["name"].lower().startswith("(webinarkit)")]
    ins = g._get_all(s.meta.account_path + "/insights", {"level": "campaign", "fields": "campaign_id,spend,actions",
                                                          "time_range": json.dumps({"since": SINCE, "until": UNTIL}), "limit": "500"})
    by_c = {r["campaign_id"]: r for r in ins}
    print(f"\n======== {lab} · (Webinarkit) campaign {len(wk)} 个 ========")
    for c in sorted(wk, key=lambda x: x["created_time"]):
        cb = int(c.get("daily_budget") or 0) // 100
        ads = g._get_all(c["id"] + "/ads", {"fields": "name,status,effective_status,adset{id,name,status,daily_budget,promoted_object}", "limit": "200"})
        live, armed_bad, convs = [], [], set()
        for a in ads:
            po = a["adset"].get("promoted_object") or {}
            convs.add(po.get("custom_conversion_id") or po.get("custom_event_type") or "?")
            bad = compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"] or a["effective_status"] in BAD_EFF
            if a["status"] == "ACTIVE" and bad:
                armed_bad.append(a)
            elif a["status"] == "ACTIVE" and a["adset"]["status"] == "ACTIVE":
                live.append(a)
        r = by_c.get(c["id"], {})
        sp = float(r.get("spend") or 0)
        regs = 0
        for act in r.get("actions") or []:
            t = act["action_type"]
            if any(t == f"offsite_conversion.custom.{cv}" for cv in convs):
                regs += int(float(act["value"]))
        cpl = f"CPL {sp / regs:.0f}" if regs else "0 报名"
        abs_b = sum(int(a["adset"].get("daily_budget") or 0) // 100 for a in {x["adset"]["id"]: x for x in live}.values())
        bud = f"CBO RM{cb}" if cb else f"ABO 在跑组合计 RM{abs_b}"
        print(f"\n■ {c['name']} · campaign {c['id']} · {c['status']} / 实际 {c['effective_status']} · {bud}")
        print(f"  10/29–12/16：RM{sp:,.0f} / {regs} 报名 · {cpl} · 报名转化 {', '.join(sorted(convs))}")
        for a in live:
            print(f"   会投放：{a['adset']['name']} · {a['name']} · ad {a['id']}")
        for a in armed_bad:
            print(f"   ⛔ ad 层开着的禁跑/被拒：{a['adset']['name']} · {a['name']} · ad {a['id']} · {a['effective_status']}")
        if not live:
            print("   （campaign 层开了也 0 支投放）")
print("\nWEBINARKIT INVENTORY DONE (read-only)")
