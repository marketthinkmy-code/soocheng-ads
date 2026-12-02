# -*- coding: utf-8 -*-
"""owner 2026-12-02 15:xx「星期四 0:00 重开这些关掉的广告」→ Thursday 12/03 00:00 MYT reopen, at the CAMPAIGN layer only,
the 8 campaigns the monitor CAP-PAUSED on 12/02 13:40 MYT (monitor log runs 46818804663 / 46818809553 + activity log
13:40 STOCKBLOOM-ADS ×8):
  MY  BROAD MY | 1-1-5 | 1017 · 120251454704570329          SG  CBO · LAL INVEST LUX | 1-3-3 | 1120 · 120250705919180521
      BEST CPA · Broad | 1-1-3 | 1120 · 120251993979260329      CBO · BO NEWS BEER | 1-3-3 | 1126 · 120250808660410521
      LOW CPL · Broad | 1-1-3 | 1120 · 120251993985380329
      CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · 120251995650640329
      CBO · BO | 1-1-3 | 1130 · 120252152142080329
      CBO · NEWS | 1-1-3 | 1130 · 120252152143790329

Ad sets / ads are never switched on (anything PAUSED there was closed by the monitor or the owner = 定案).
EXCLUDE_ADS (owner's word only): those ads are paused at the AD layer first, so they don't go live with their campaign;
a campaign left with 0 deliverable ads is not opened.
Per campaign it refuses when: name / account / (Webinarkit) prefix don't match; any banned / 🚫 / DISAPPROVED / WITH_ISSUES ad
is ad-level ACTIVE (上膛); no ad set + ad left ACTIVE. Refuses everything if a spend-cap window is open and already at its stop
line. Refuses writes before 12/03 00:00 MYT. Reads back every ad's effective_status (owner 11/18「你要确保有开到」).
CONFIRM=true writes + reads back; otherwise dry-run."""
from __future__ import annotations

import datetime as dt
import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.monitor_cpl import spend_cap_status
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
NOT_BEFORE = dt.datetime(2026, 12, 3, 0, 0)
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")
TARGETS = [  # (config, campaign id, name must contain)
    ("config.my5.yaml", "120251454704570329", "BROAD MY | 1-1-5 | 1017"),
    ("config.my5.yaml", "120251993979260329", "BEST CPA · Broad | 1-1-3 | 1120"),
    ("config.my5.yaml", "120251993985380329", "LOW CPL · Broad | 1-1-3 | 1120"),
    ("config.my5.yaml", "120251995650640329", "CBO · LUX BEER OMAKASE | 1-3-3 | 1120"),
    ("config.my5.yaml", "120252152142080329", "CBO · BO | 1-1-3 | 1130"),
    ("config.my5.yaml", "120252152143790329", "CBO · NEWS | 1-1-3 | 1130"),
    ("config.sg.yaml", "120250705919180521", "CBO · LAL INVEST LUX | 1-3-3 | 1120"),
    ("config.sg.yaml", "120250808660410521", "CBO · BO NEWS BEER | 1-3-3 | 1126"),
]
EXCLUDE_ADS: dict[str, str] = {}  # ad id -> reason; filled only on the owner's word

now = dt.datetime.utcnow() + dt.timedelta(hours=8)
print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · 周四 00:00 重开 12/02 13:40 被上限关的 8 个 campaign")
if CONFIRM:
    assert now >= NOT_BEFORE, f"scheduled for {NOT_BEFORE:%m-%d %H:%M} MYT — refusing earlier"

s_my = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
cap = s_my.spend_cap
print(f"spend_cap 设定：start {cap.start} · end {cap.end} · cap RM{cap.cap_myr:,.0f} / 缓冲 RM{cap.buffer_myr:,.0f}")
st = spend_cap_status(graph_client(s_my), s_my, now)  # Meta refuses a future time_range → only query once the window is open
if st:
    total, line = st
    print(f"周期花费 RM{total:,.2f} / 关停线 RM{line:,.0f}")
    assert total < line, "spend cap already reached — monitor would re-pause; refusing"
elif now < NOT_BEFORE:
    print(f"（dry-run 在 {NOT_BEFORE:%m-%d %H:%M} 之前：上限窗口还没开，正式执行时会查周期花费）")
else:
    print(f"⚠️ {now:%m-%d %H:%M} 时没有任何上限窗口在生效 → 开了之后没有花费上限，只有 CPL / CPA 规则")


def bad(a, s) -> bool:
    return compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"] or a["effective_status"] in BAD_EFF


plan = []
for cfg, cid, must in TARGETS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    c = g.get_object(cid, "name,status,effective_status,daily_budget,account_id")
    cb = int(c.get("daily_budget") or 0) // 100
    print(f"\n■ {c['name']} · campaign {cid} · {c['status']} → 实际 {c['effective_status']} · " + (f"CBO RM{cb}" if cb else "ABO"))
    assert must in c["name"], (cid, c["name"])
    assert c["name"].lower().startswith("(webinarkit)"), ("not a Webinarkit campaign", c["name"])
    assert s.meta.account_path == "act_" + str(c["account_id"]), (cfg, c["account_id"])
    ads = g._get_all(cid + "/ads", {"fields": "name,status,effective_status,adset{id,name,status,daily_budget}", "limit": "200"})
    armed_bad = [a for a in ads if bad(a, s) and a["status"] == "ACTIVE"]
    excl = [a for a in ads if a["id"] in EXCLUDE_ADS and a["status"] == "ACTIVE"]
    live = [a for a in ads if a["status"] == "ACTIVE" and a["adset"]["status"] == "ACTIVE" and not bad(a, s) and a["id"] not in EXCLUDE_ADS]
    for a in ads:
        if a["status"] != "ACTIVE" or a["adset"]["status"] != "ACTIVE":
            continue  # closed ads (monitor / owner) — not listed, never touched
        tag = "⛔ 禁跑/被拒" if bad(a, s) else ("⏸ owner 说不开 → 先在 ad 层关" if a["id"] in EXCLUDE_ADS else "会投放")
        print(f"   {a['adset']['name']} · {a['name']} · ad {a['id']} → {tag}")
    if armed_bad:
        print("   ⛔ 有禁跑 / 被拒的 ad 在 ad 层开着 → 这个 campaign 不开")
        continue
    if not live:
        print("   ⛔ 没有会投放的 ad → 不开" + ("（EXCLUDE 的 ad 也照样先在 ad 层关）" if excl else ""))
    plan.append((s, g, cid, c, excl, live))
    if not CONFIRM and live:
        print(f"   (dry-run) 会在 campaign 层开回，{len(live)} 支 ad 会投放" + (f"；先在 ad 层关 {len(excl)} 支" if excl else ""))

if CONFIRM:
    for s, g, cid, c, excl, live in plan:
        for a in excl:
            g.update_status(a["id"], "PAUSED")
            r = g.get_object(a["id"], "name,status")
            print(f"   {'✅' if r['status'] == 'PAUSED' else '⚠️'} ad 层关 {r['name']} · ad {a['id']} → {r['status']}（{EXCLUDE_ADS[a['id']]}）")
        if live and c["status"] != "ACTIVE":
            g.update_status(cid, "ACTIVE")
            time.sleep(3)
    for s, g, cid, c, excl, live in plan:
        if not live:
            continue
        rows = []
        for _ in range(8):
            time.sleep(6)
            rows = [g.get_object(a["id"], "name,status,effective_status,adset{status},campaign{status,name}") for a in live]
            if all(r["effective_status"] == "ACTIVE" for r in rows):
                break
        for r in rows:
            ok = r["effective_status"] == "ACTIVE"
            print(f"   {'✅' if ok else '⚠️ 还没在投放'} {r['campaign']['name']} · {r['name']} · ad {r['id']} — campaign {r['campaign']['status']}"
                  f" / ad set {r['adset']['status']} / ad {r['status']} → 实际 {r['effective_status']}")

print("\n-- 两个账户开着的 campaign：")
tot = {}
for lab, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s2 = load_settings(REPO_ROOT / "config" / cfg)
    rows = graph_client(s2)._get_all(s2.meta.account_path + "/campaigns", {"fields": "name,effective_status,daily_budget", "limit": "500",
                                                                           "effective_status": '["ACTIVE"]'})
    print(f"   {lab}: {len(rows)} 个")
    for r in rows:
        cb = int(r.get("daily_budget") or 0) // 100
        tot[(lab, r["id"])] = cb
        print(f"   {'✅' if r['name'].lower().startswith('(webinarkit)') else '❌ 不是 Webinarkit'} {r['name']} · {r['id']}" + (f" · CBO RM{cb}" if cb else " · ABO"))
my = sum(v for (lab, _), v in tot.items() if lab == "MY")
sg = sum(v for (lab, _), v in tot.items() if lab == "SG")
print(f"开着的 CBO 日预算合计 RM{my + sg:,}（MY {my} / SG {sg}；ABO 另计）")
print("REOPEN CAP8 1203 DONE" + ("" if CONFIRM else " (dry-run)"))
