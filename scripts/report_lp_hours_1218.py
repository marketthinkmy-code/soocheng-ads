# -*- coding: utf-8 -*-
"""READ-ONLY: 12/18 WK changed the Webinarkit landing page in the evening.
Per account (MY, SG), hour by hour (MYT) for 12/17 and 12/18 up to the last complete hour:
spend, landing-page views, Webinarkit registrations (custom conversion), CPL, LPV->reg %."""
import datetime as dt
import json
from collections import defaultdict

from adbot.commands import graph_client
from adbot.monitor_cpl import extract_results
from adbot.settings import REPO_ROOT, load_settings

NOW = dt.datetime.utcnow() + dt.timedelta(hours=8)
f = lambda r, k: float(r.get(k) or 0)
HK = "hourly_stats_aggregated_by_advertiser_time_zone"


def hours(g, acct, tok, d, art):
    t = defaultdict(lambda: [0.0, 0.0, 0.0])
    for r in g._get_all(acct + "/insights", {"fields": "spend,actions", "level": "account", "limit": "100", "breakdowns": HK,
                                             "time_range": json.dumps({"since": d.isoformat(), "until": d.isoformat()}),
                                             "action_report_time": art}):
        h = int(r[HK][:2])
        t[h][0] += f(r, "spend"); t[h][1] += extract_results(r.get("actions"), "landing_page_view")
        t[h][2] += extract_results(r.get("actions"), tok)
    return t


def line(sp, lpv, rg):
    cpl = ("RM%.0f" % (sp / rg)) if rg else "—"
    cr = ("%.0f%%" % (100 * rg / lpv)) if lpv else "—"
    return f"RM{sp:6.1f} · LPV {lpv:3.0f} · 报名 {rg:2.0f} · CPL {cpl:>5} · 落地页→报名 {cr:>4}"


print(f"现在 {NOW:%m-%d %H:%M} MYT · 只读")
today = NOW.date(); yday = today - dt.timedelta(days=1)
for lab, cfg, cc in (("MY", "config.my5.yaml", "1048291251556714"), ("SG", "config.sg.yaml", "1614065190214320")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    acct = s.meta.account_path
    tok = f"offsite_conversion.custom.{cc}"
    print(f"\n################ {lab}")
    for art in ("impression", "conversion"):
        ty, tt = hours(g, acct, tok, yday, art), hours(g, acct, tok, today, art)
        print(f"  -- 报名按{'曝光' if art == 'impression' else '报名'}时间计 --")
        for h in range(24):
            a, b = ty.get(h, [0, 0, 0]), tt.get(h, [0, 0, 0])
            if not any(a) and not any(b):
                continue
            print(f"  {h:02d} 时 | {yday:%m/%d} {line(*a)} || {today:%m/%d} {line(*b)}")
        for lo, hi in ((0, 12), (12, 17), (17, 24)):
            A = [sum(v[i] for k, v in ty.items() if lo <= k < hi) for i in range(3)]
            B = [sum(v[i] for k, v in tt.items() if lo <= k < hi) for i in range(3)]
            print(f"  {lo:02d}–{hi:02d} 时合计 | {yday:%m/%d} {line(*A)} || {today:%m/%d} {line(*B)}")
        A = [sum(v[i] for v in ty.values()) for i in range(3)]; B = [sum(v[i] for v in tt.values()) for i in range(3)]
        print(f"  全天 | {yday:%m/%d} {line(*A)} || {today:%m/%d} 到现在 {line(*B)}")
print("\nLP HOURS 1218 DONE (read-only)")
