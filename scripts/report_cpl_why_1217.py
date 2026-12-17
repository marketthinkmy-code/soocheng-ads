# -*- coding: utf-8 -*-
"""READ-ONLY (owner 2026-12-17「为什么那么贵啊 cpl」).
Same elapsed window in each cycle — Thursday 00:00 → Thursday HH:00 MYT (HH = now) — for the cycles starting 12/03, 12/10, 12/17.
① Funnel per account per cycle: spend · CPM · link CTR · cost per link click · LPV · cost per LPV · LPV→报名 · Meta 报名 · CPL.
   报名 = each campaign's own bucket (same as report_watch_hourly / monitor): (Webinarkit) → old custom conversion, the two (LIVE) 1203
   → /thank-you custom conversion, everything else → pixel CompleteRegistration.
② Register (报名表) rows on each Thursday with a STOCKBLOOM ad UTM, bots removed, split MY / SG (whole day, by created date).
③ This cycle per campaign: spend · CPM · CTR · LPV · LPV→报名 · 报名 · CPL · frequency.
④ This cycle by hour block (00–06 / 06–12 / 12–18 / 18–24) per account.  ⑤ This cycle placements per account.
No personal data printed."""
import datetime as dt
import json
from collections import Counter, defaultdict

from adbot import cpa
from adbot.clients.sheets import SheetsClient
from adbot.commands import graph_client
from adbot.monitor_cpl import extract_results
from adbot.settings import REPO_ROOT, load_settings

NOW = dt.datetime.utcnow() + dt.timedelta(hours=8)
H = NOW.hour
STARTS = [dt.date(2026, 12, 3), dt.date(2026, 12, 10), dt.date(2026, 12, 17)]
ACCTS = (("MY", "config.my5.yaml", "1048291251556714"), ("SG", "config.sg.yaml", "1614065190214320"))
LIVE_CC_BY_CAMPAIGN = {"120252220777470329": "1743307477365180", "120250907821230521": "1030018549410749"}
f = lambda r, k: float(r.get(k) or 0)
tr = lambda a, b: json.dumps({"since": a.isoformat(), "until": b.isoformat()})


def reg_token(camp_id, camp, cc_old):
    if str(camp_id or "") in LIVE_CC_BY_CAMPAIGN:
        return f"offsite_conversion.custom.{LIVE_CC_BY_CAMPAIGN[str(camp_id)]}"
    if (camp or "").lower().startswith("(webinarkit)"):
        return f"offsite_conversion.custom.{cc_old}"
    return "offsite_conversion.fb_pixel_complete_registration"


print(f"现在 {NOW:%m-%d %H:%M} MYT · 只读 · 每期都取「周四 00:00 → 周四 {H:02d}:00」")

# ② Register
s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)
reg = sc.read_tab(s0.cpa.spreadsheet_id, s0.cpa.register_tab)
keys, rows = cpa._named_table(reg, "utmcampaign")
cell = lambda row, i: row[i] if 0 <= i < len(row) else ""
rd, rc = cpa._col(keys, "createddate", "date"), cpa._col(keys, "utmcampaign")
rn, rx = (keys.index("name") if "name" in keys else -1), cpa._col(keys, "experience")
regc = defaultdict(Counter)
for row in rows:
    d = cpa.parse_date(cell(row, rd))
    if d not in STARTS:
        continue
    camp = cpa.norm(cell(row, rc))
    if rn >= 0 and rx >= 0 and cpa.is_bot_registration(cell(row, rn), cell(row, rx)):
        regc[d]["机器人"] += 1
    elif "stockbloom" in camp:
        regc[d]["SG" if "[sg]" in camp else "MY"] += 1
    else:
        regc[d]["其它"] += 1

fun = {}
for lab, cfg, cc in ACCTS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    acct = s.meta.account_path
    print(f"\n################ {lab} ① 漏斗（同样经过时间，Meta）")
    print("   期          花费    CPM   CTR   每点击  LPV  每LPV  LPV→报名  报名   CPL | 报名表(全天)")
    for st in STARTS:
        t = defaultdict(float)
        for r in g._get_all(acct + "/insights", {"fields": "campaign_id,campaign_name,spend,impressions,inline_link_clicks,actions",
                                                "level": "campaign", "limit": "500",
                                                "breakdowns": "hourly_stats_aggregated_by_advertiser_time_zone", "time_range": tr(st, st)}):
            if int(r["hourly_stats_aggregated_by_advertiser_time_zone"][:2]) >= H:
                continue
            t["sp"] += f(r, "spend"); t["im"] += f(r, "impressions"); t["cl"] += f(r, "inline_link_clicks")
            t["lpv"] += extract_results(r.get("actions"), "landing_page_view")
            t["rg"] += extract_results(r.get("actions"), reg_token(r.get("campaign_id"), r.get("campaign_name"), cc))
        fun[(lab, st)] = t
        sp, im, cl, lpv, rg = t["sp"], t["im"], t["cl"], t["lpv"], t["rg"]
        print(f"   {st:%m/%d} 起  RM{sp:6.0f}  {sp / im * 1000 if im else 0:4.0f}  {cl / im * 100 if im else 0:4.2f}%  RM{sp / cl if cl else 0:4.2f}"
              f"  {lpv:4.0f}  RM{sp / lpv if lpv else 0:5.2f}  {rg / lpv * 100 if lpv else 0:5.1f}%  {rg:4.0f}  {sp / rg if rg else 0:5.0f} | {regc[st][lab]}")

    st = STARTS[-1]
    print(f"   ③ 这一期每个 campaign（{st:%m/%d} 起）")
    for r in sorted(g._get_all(acct + "/insights", {"fields": "campaign_id,campaign_name,spend,impressions,reach,frequency,inline_link_clicks,actions",
                                                   "level": "campaign", "limit": "200", "time_range": tr(st, NOW.date())}),
                    key=lambda x: -f(x, "spend")):
        sp, im, cl = f(r, "spend"), f(r, "impressions"), f(r, "inline_link_clicks")
        if sp < 3:
            continue
        lpv = extract_results(r.get("actions"), "landing_page_view")
        rg = extract_results(r.get("actions"), reg_token(r.get("campaign_id"), r.get("campaign_name"), cc))
        print(f"     RM{sp:5.0f} · CPM {sp / im * 1000 if im else 0:4.0f} · CTR {cl / im * 100 if im else 0:4.2f}% · LPV {lpv:3.0f}"
              f" · LPV→报名 {rg / lpv * 100 if lpv else 0:4.1f}% · 报名 {rg:2.0f}" + (f" · CPL {sp / rg:4.0f}" if rg else " · CPL   ∞")
              + f" · 频次 {f(r, 'frequency'):.2f} | {r['campaign_name']} · {r['campaign_id']}")

    print(f"   ④ 这一期按钟点（{st:%m/%d}）")
    blk = defaultdict(lambda: defaultdict(float))
    for r in g._get_all(acct + "/insights", {"fields": "campaign_id,campaign_name,spend,actions", "level": "campaign", "limit": "500",
                                            "breakdowns": "hourly_stats_aggregated_by_advertiser_time_zone", "time_range": tr(st, st)}):
        hh = int(r["hourly_stats_aggregated_by_advertiser_time_zone"][:2])
        b = f"{hh // 6 * 6:02d}–{hh // 6 * 6 + 6:02d}"
        blk[b]["sp"] += f(r, "spend"); blk[b]["lpv"] += extract_results(r.get("actions"), "landing_page_view")
        blk[b]["rg"] += extract_results(r.get("actions"), reg_token(r.get("campaign_id"), r.get("campaign_name"), cc))
    for b in sorted(blk):
        x = blk[b]
        print(f"     {b} 时  RM{x['sp']:5.0f} · LPV {x['lpv']:3.0f} · 报名 {x['rg']:2.0f}" + (f" · CPL {x['sp'] / x['rg']:4.0f}" if x["rg"] else ""))

    print(f"   ⑤ 这一期版位（{st:%m/%d}，账户层，报名只算 Webinarkit 转化）")
    tok = f"offsite_conversion.custom.{cc}"
    pl = g._get_all(acct + "/insights", {"fields": "spend,impressions,inline_link_clicks,actions", "level": "account", "limit": "200",
                                         "breakdowns": "publisher_platform,platform_position", "time_range": tr(st, NOW.date())})
    tot = sum(f(x, "spend") for x in pl) or 1
    for r in sorted(pl, key=lambda x: -f(x, "spend"))[:7]:
        sp, im = f(r, "spend"), f(r, "impressions")
        lpv, rg = extract_results(r.get("actions"), "landing_page_view"), extract_results(r.get("actions"), tok)
        print(f"     {r['publisher_platform']}/{r['platform_position']:<26} {sp / tot * 100:3.0f}% · RM{sp:4.0f} · CPM {sp / im * 1000 if im else 0:4.0f}"
              f" · LPV {lpv:3.0f} · 报名 {rg:2.0f}" + (f" · CPL {sp / rg:4.0f}" if rg else ""))

print("\n################ 合计（两账户，同样经过时间，Meta）")
for st in STARTS:
    sp = sum(fun[(lab, st)]["sp"] for lab, _, _ in ACCTS)
    rg = sum(fun[(lab, st)]["rg"] for lab, _, _ in ACCTS)
    lpv = sum(fun[(lab, st)]["lpv"] for lab, _, _ in ACCTS)
    print(f"   {st:%m/%d} 起: RM{sp:,.0f} / {rg:.0f} 报名 → CPL {sp / rg if rg else 0:.0f} · LPV {lpv:.0f} · LPV→报名 {rg / lpv * 100 if lpv else 0:.1f}%"
          f" · 报名表全天 MY {regc[st]['MY']} / SG {regc[st]['SG']} / 机器人 {regc[st]['机器人']}")
print("\nCPL WHY 1217 DONE (read-only)")
