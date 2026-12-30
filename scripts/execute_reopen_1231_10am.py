# -*- coding: utf-8 -*-
"""owner 2026-12-31 ~02:0x「广告先暂时关掉，明天早上 10am 才开」+「12/31 早上 10:00 开」— reopen at 10:00 MYT the same 16 campaigns
(closed 12/31 02:0x by execute_close_all_1231.py). Copy of execute_open_live_1231.py; only the open time / day guard changed.
Original: owner 2026-12-29「开回 12 个加新建 4 个」— 12/31 (Thu) 00:00 MYT live cycle (直播, link https://soochenginvesting.com/).
Opens, at the CAMPAIGN layer only, 16 campaigns:
  REOPEN (closed 12/16 15:00 by execute_close_all_1216.py; ad + ad set still ACTIVE; report_live_reopen_1231.py 12/29 10:26):
    MY (LIVE) NEW VIDEO · News 1203 · NEW VIDEO · Broad 1-1-4 1207 · NEW VIDEO · Broad 1-1-5 1207 · NEW VIDEO · Business Owner 1212 ·
       财富 · Wealth 1214 · LUXURY MY 1012
    SG (LIVE) NEW VIDEO · Broad 1203 · NEW VIDEO · Broad 1212 · NEW VIDEO · Broad 1204 · NEW VIDEO · Purchase LAL 1212 ·
       NEW VIDEO · Travel 1-1-4 1207 · 财富 · Wealth 1214
  NEW (built 12/29 by execute_build_winners_{my,sg}_1231.py, PAUSED): the 4 WINNERS 1-1-6 1231 campaigns.
Ad sets / ads are never switched on (monitor-closed / owner-closed ads stay closed). Guards: correct name + account; live prefix
(not (Webinarkit)); no banned / 🚫 / rejected ad armed at ad layer; ≥1 deliverable ad; NEW campaigns must have explicit placements
without Audience Network (owner sets them in Ads Manager — we never write placements); REOPEN placements are printed only;
spend cap (if a window is active) not reached; refuses to write before 12/31 00:00 MYT. Reads back every ad's effective_status.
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
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")
OPEN_AT = dt.datetime(2026, 12, 31, 10, 0)
MY, SG = "config.my5.yaml", "config.sg.yaml"
TARGETS = [  # (config, campaign id, name must contain, kind)
    (MY, "120252220777470329", "NEW VIDEO · News | 1-9-1 | 1203", "reopen"),
    (MY, "120252286111170329", "NEW VIDEO · Broad | 1-1-4 | 1207", "reopen"),
    (MY, "120252286122600329", "NEW VIDEO · Broad | 1-1-5 | 1207", "reopen"),
    (MY, "120252378174180329", "NEW VIDEO · Business Owner | 1-1-4 | 1212", "reopen"),
    (MY, "120252403138370329", "财富 · Wealth | 1-1-5 | 1214", "reopen"),
    (MY, "120251390705930329", "LUXURY MY | 1-1-4 | 1012", "reopen"),
    (MY, "120252600452160329", "WINNERS · Broad | 1-1-6 | 1231", "new"),
    (MY, "120252600578440329", "WINNERS · Business Owner | 1-1-6 | 1231", "new"),
    (SG, "120250907821230521", "NEW VIDEO · Broad | 1-9-1 | 1203", "reopen"),
    (SG, "120251063995290521", "NEW VIDEO · Broad | 1-1-4 | 1212", "reopen"),
    (SG, "120250930263150521", "NEW VIDEO · Broad | 1-9-1 | 1204", "reopen"),
    (SG, "120251063997520521", "NEW VIDEO · Purchase LAL | 1-1-4 | 1212", "reopen"),
    (SG, "120250976087440521", "NEW VIDEO · Travel | 1-1-4 | 1207", "reopen"),
    (SG, "120251085604640521", "财富 · Wealth | 1-1-5 | 1214", "reopen"),
    (SG, "120251279579130521", "WINNERS · Broad | 1-1-6 | 1231", "new"),
    (SG, "120251279587450521", "WINNERS · Purchase LAL | 1-1-6 | 1231", "new"),
]
LIVE_PREFIXES = ("stockbloom", "[sg] stockbloom", "(live) stockbloom", "(live) [sg] stockbloom")


def pp_issue(adset):
    pp = (adset.get("targeting") or {}).get("publisher_platforms")
    if not pp:
        return "未指定版位 = 自动版位（含 Audience Network）"
    if "audience_network" in pp:
        return f"版位含 Audience Network（{'+'.join(pp)}）"
    return None


def bad(a, s):
    return compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"] or a["effective_status"] in BAD_EFF


now = dt.datetime.utcnow() + dt.timedelta(hours=8)
print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · 12/31 10:00 开回 02:0x 暂停的 16 个")
if CONFIRM:
    assert now >= OPEN_AT, f"not before 12/31 10:00 MYT (now {now:%m-%d %H:%M})"
    assert now.date() == OPEN_AT.date(), f"only on 12/31 (now {now:%m-%d %H:%M}) — a late run must not reopen what the owner closed later"
else:
    print(f"（dry-run；正式执行要 12/31 10:00 后，现在 {'已到' if now >= OPEN_AT else '还没到'}）")

s_my = load_settings(REPO_ROOT / "config" / MY)
cap = s_my.spend_cap
print(f"spend_cap 设定：start {cap.start} · end {cap.end} · cap RM{cap.cap_myr:,.0f}")
st = spend_cap_status(graph_client(s_my), s_my, now)
if st:
    total, line = st
    print(f"周期花费 RM{total:,.2f} / 关停线 RM{line:,.0f}")
    if CONFIRM:
        assert total < line, "spend cap already reached — monitor would re-pause; refusing"
else:
    print("没有上限窗口在生效 → 开了之后只有 CPL / CPA 规则")

plan, refused, budget = [], [], {"MY": 0, "SG": 0}
for cfg, cid, must, kind in TARGETS:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    lab = "MY" if cfg == MY else "SG"
    c = g.get_object(cid, "name,status,effective_status,daily_budget,account_id")
    cb = int(c.get("daily_budget") or 0) // 100
    print(f"\n■ [{lab} · {'新建' if kind == 'new' else '开回'}] {c['name']} · campaign {cid} · {c['status']} → 实际 {c['effective_status']} · "
          + (f"CBO RM{cb}" if cb else "ABO"))
    assert must in c["name"], (cid, c["name"])
    assert c["name"].lower().startswith(LIVE_PREFIXES), ("not a live-cycle campaign", c["name"])
    assert s.meta.account_path == "act_" + str(c["account_id"]), (cfg, c["account_id"])
    ads = g._get_all(cid + "/ads", {"fields": "name,status,effective_status,adset{id,name,status,daily_budget,targeting}", "limit": "200"})
    armed_bad = [a for a in ads if bad(a, s) and a["status"] == "ACTIVE"]
    live = [a for a in ads if a["status"] == "ACTIVE" and a["adset"]["status"] == "ACTIVE" and not bad(a, s)]
    sets = {a["adset"]["id"]: a["adset"] for a in live}
    why = []
    for sid, x in sets.items():
        iss = pp_issue(x)
        pp = (x.get("targeting") or {}).get("publisher_platforms") or []
        print(f"   ad set «{x['name']}» {sid} · " + (f"ABO RM{int(x.get('daily_budget') or 0) // 100} · " if not cb else "")
              + (f"⚠️ {iss}" if iss else f"版位 {'+'.join(pp)} ✅ 无 AN"))
        if iss and kind == "new":
            why.append(f"«{x['name']}» {iss}")
    for a in live:
        print(f"     › {a['name']} · ad {a['id']} · 现在 {a['effective_status']}")
    for a in armed_bad:
        print(f"     ⛔ 禁跑 / 被拒在 ad 层开着：{a['name']} · ad {a['id']} · {a['effective_status']}")
    if armed_bad:
        why.append("有禁跑 / 被拒 ad 上膛")
    if not live:
        why.append("没有会投放的 ad")
    if why:
        refused.append((c["name"], why))
        print("   ⛔ 不开：" + "；".join(why))
        continue
    abo = sum(int(x.get("daily_budget") or 0) // 100 for x in sets.values())
    budget[lab] += cb or abo
    plan.append((g, cid, c, live))
    print(f"   {'(dry-run) 会' if not CONFIRM else ''}在 campaign 层开 · {len(live)} 支 ad 会投放 · 日预算 RM{cb or abo}")

print(f"\n合计会开 {len(plan)} 个 campaign · 日预算 MY RM{budget['MY']:,} / SG RM{budget['SG']:,} = RM{budget['MY'] + budget['SG']:,}")
for n, w in refused:
    print(f"  ⛔ 不开 {n}：{'；'.join(w)}")
if CONFIRM:
    for g, cid, c, live in plan:
        if c["status"] != "ACTIVE":
            g.update_status(cid, "ACTIVE")
            time.sleep(3)
    for g, cid, c, live in plan:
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
print("REOPEN 1231 10AM DONE" + ("" if CONFIRM else " (dry-run)"))
