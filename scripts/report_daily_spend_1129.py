# -*- coding: utf-8 -*-
"""Read-only (owner 11/29「SG 呢」): actual daily spend vs daily budget this cycle (11/26 起), both accounts, + SG per-campaign by day.
Used to check how fast spend runs vs budget before recommending any SG add (cap RM6,200)."""
from __future__ import annotations

import datetime as dt
import json

from adbot.commands import graph_client
from adbot.monitor_cpl import extract_results, result_action_type
from adbot.settings import REPO_ROOT, load_settings

now = dt.datetime.utcnow() + dt.timedelta(hours=8)
tr = json.dumps({"since": "2026-11-26", "until": now.date().isoformat()})
print(f"现在 {now:%m-%d %H:%M} MYT · 只读 · 11/26 起每日实际花费")
for lab, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    tok = result_action_type(s.meta.conversion_event)
    print(f"\n######## {lab} 账户每日")
    for r in g._get_all(s.meta.account_path + "/insights", {"level": "account", "fields": "spend,actions", "time_increment": 1,
                                                           "time_range": tr, "limit": 50}):
        sp = float(r.get("spend") or 0); rg = extract_results(r.get("actions"), tok)
        print(f"  {r['date_start']}  RM{sp:>6.0f}  报名 {rg:>3.0f}  " + (f"CPL {sp/rg:.0f}" if rg else "0 报名"))
    if lab == "SG":
        print("\n######## SG 每个 campaign 每日")
        rows = g._get_all(s.meta.account_path + "/insights", {"level": "campaign", "fields": "campaign_id,campaign_name,spend,actions",
                                                             "time_increment": 1, "time_range": tr, "limit": 200})
        for r in sorted(rows, key=lambda x: (x["campaign_name"], x["date_start"])):
            sp = float(r.get("spend") or 0); rg = extract_results(r.get("actions"), tok)
            if sp >= 1:
                print(f"  {r['date_start']}  RM{sp:>6.0f} / {rg:.0f}  {r['campaign_name'].replace('STOCKBLOOM | ', '')} · campaign {r['campaign_id']}")
        print("\n######## SG 今天每小时（account）")
        hrs = g._get_all(s.meta.account_path + "/insights", {"level": "account", "fields": "spend,actions",
                                                            "breakdowns": "hourly_stats_aggregated_by_advertiser_time_zone",
                                                            "time_range": json.dumps({"since": now.date().isoformat(), "until": now.date().isoformat()}),
                                                            "limit": 50})
        for r in hrs:
            sp = float(r.get("spend") or 0); rg = extract_results(r.get("actions"), tok)
            print(f"  {r['hourly_stats_aggregated_by_advertiser_time_zone'][:5]}  RM{sp:>5.0f}  报名 {rg:.0f}")
print("\nDAILY SPEND DONE (read-only)")
