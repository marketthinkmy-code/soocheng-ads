# -*- coding: utf-8 -*-
"""READ-ONLY (2026-12-18, Webinarkit cycle: WED WEBINARKIT REGISTER custom conversions): Register rows created TODAY vs Meta's own registration count per ad, both accounts.
New funnel (soochenginvesting.com) — the old 1008/1012 campaigns optimise the pixel CompleteRegistration standard event,
the (LIVE) NEW VIDEO campaigns a /thank-you custom conversion. No PII printed (only time, UTM names, placement, bot flag)."""
from __future__ import annotations

import datetime as dt
from collections import Counter, defaultdict

from adbot import cpa
from adbot.clients.sheets import SheetsClient
from adbot.commands import graph_client
from adbot.monitor_cpl import extract_results
from adbot.settings import REPO_ROOT, load_settings

NOW = dt.datetime.utcnow() + dt.timedelta(hours=8)
TODAY = NOW.date()
STD = "offsite_conversion.fb_pixel_complete_registration"
ACCTS = (("MY", "config.my5.yaml", "1048291251556714"), ("SG", "config.sg.yaml", "1614065190214320"))
n = lambda x: cpa.norm(x or "")

s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
reg = SheetsClient(s0.secrets.google_sa_json).read_tab(s0.cpa.spreadsheet_id, s0.cpa.register_tab)
keys, rows = cpa._named_table(reg, "utmcampaign")
cell = lambda row, i: row[i] if 0 <= i < len(row) else ""
rd, rc = cpa._col(keys, "createddate", "date"), cpa._col(keys, "utmcampaign")
rs, ra = cpa._col(keys, "utmadsset"), cpa._col(keys, "utmadsname")
rp, rsrc = cpa._col(keys, "utmplacement"), cpa._col(keys, "source")
rn, rx = (keys.index("name") if "name" in keys else -1), cpa._col(keys, "experience")

print(f"现在 {NOW:%m-%d %H:%M} MYT · 只读 · 报名表今天（{TODAY}）每一笔：")
reg_by = Counter()
for row in rows:
    if cpa.parse_date(cell(row, rd)) != TODAY:
        continue
    raw = cell(row, rd).strip()
    t = raw.split(" ", 1)[1] if " " in raw else "?"
    bot = rn >= 0 and rx >= 0 and cpa.is_bot_registration(cell(row, rn), cell(row, rx))
    c, a = cell(row, rc).strip(), cell(row, ra).strip()
    print(f"   {t:<10} {cell(row, rsrc)[:16]:<16} {'BOT ' if bot else ''}{c[:55] or '（无 UTM）'} › {cell(row, rs)[:28]} · {a[:40]} · {cell(row, rp)[:24]}")
    if not bot and c:
        reg_by[(n(c), n(a))] += 1

print("\nMeta 今天每支 ad（有花费或有报名的）vs 报名表同 campaign + 同 ad 名：")
seen = set()
for lab, cfg, cc in ACCTS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    ins = g._get_all(s.meta.account_path + "/insights", {
        "level": "ad", "fields": "campaign_name,adset_name,ad_name,ad_id,spend,actions", "date_preset": "today", "limit": 500})
    tot = defaultdict(float)
    for r in sorted(ins, key=lambda r: -float(r.get("spend") or 0)):
        sp = float(r.get("spend") or 0)
        std = extract_results(r.get("actions"), STD)
        cus = extract_results(r.get("actions"), f"offsite_conversion.custom.{cc}")
        k = (n(r.get("campaign_name")), n(r.get("ad_name")))
        rg = reg_by.get(k, 0)
        seen.add(k)
        tot["sp"] += sp; tot["std"] += std; tot["cus"] += cus; tot["reg"] += rg
        if sp >= 1 or std or cus or rg:
            print(f"   {lab} {r.get('campaign_name', '')[:52]} › {r.get('adset_name', '')[:22]} · {r.get('ad_name', '')[:30]} · ad {r.get('ad_id')}"
                  f"  RM{sp:.2f} · Meta 标准报名 {std:.0f} · Meta 自订转化 {cus:.0f} · 报名表 {rg}")
    print(f"   {lab} 合计：RM{tot['sp']:.2f} · Meta 标准 {tot['std']:.0f} · Meta 自订 {tot['cus']:.0f} · 报名表对上 {tot['reg']:.0f}\n")

left = {k: v for k, v in reg_by.items() if k not in seen}
if left:
    print("报名表今天有、但对不上 Meta 今天任何 ad（campaign + ad 名）的：")
    for (c, a), v in left.items():
        print(f"   {v}  {c[:60]} · {a[:40]}")
print("REGS TODAY 1218 DONE (read-only)")
