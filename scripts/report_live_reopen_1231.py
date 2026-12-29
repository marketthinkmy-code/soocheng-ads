# -*- coding: utf-8 -*-
"""READ-ONLY. owner 2026-12-29「那些曾经被关的，直播的广告，也都安排 31/12 00:00 开回去的话，有哪些可以被开？开了预估多少钱？每个国家。」
Every ad in non-(Webinarkit) campaigns (STOCKBLOOM / [SG] STOCKBLOOM / (LIVE)) that spent 12/03–12/16 (the two live cycles),
MY 5.0 + SG: 3-layer status · who last changed the ad's run status (activity log since 12/03; STOCKBLOOM-ADS = monitor / our
scripts) · live-cycle spend + Meta 报名 (ad set's own conversion) · sales since 10/29 (owner 11/25 rule) · monitor 60-day CPA ·
daily budget (CBO = campaign, ABO = ad set) · creative link. Never prints PII."""
from __future__ import annotations

import datetime as dt
import json
import re
from collections import defaultdict

from adbot import compliance, cpa
from adbot.clients.sheets import SheetsClient
from adbot.commands import graph_client
from adbot.monitor_cpl import _mkey, build_cpa_context, position_sales
from adbot.settings import REPO_ROOT, load_settings

TODAY = (dt.datetime.utcnow() + dt.timedelta(hours=8)).date()
U0 = dt.date(2026, 10, 29)
L0, L1 = dt.date(2026, 12, 3), dt.date(2026, 12, 16)
loose = lambda a: re.sub(r"[\W_]+", "", re.sub(r"^(?:video|image)\s*\d*\s*[：:]\s*", "", cpa.norm(a)))
s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)


def table(tab, must):
    v = sc.read_tab(s0.cpa.spreadsheet_id, tab)
    hi = next(i for i, r in enumerate(v[:10]) if must in r)
    return v[hi], [dict(zip(v[hi], r)) for r in v[hi + 1:]]


rh, reg = table("Register", "Email")
_, paid = table(s0.cpa.sales_tab, "UTM Campaign")
ad_col = next((h for h in rh if cpa._hkey(h) in ("utmadsname", "utmadname")), "UTM Ads Name")
who = lambda r: cpa.contact_keys(r.get("Email", ""), r.get("Phone Number", ""))
key_of = lambda r: (_mkey(cpa.norm(r.get("UTM Campaign"))), _mkey(cpa.norm(r.get("UTM Ads Set"))), loose(r.get(ad_col)))
src = lambda x: (x or "").strip().lower()
myr = lambda c: float(c) / 100 if c else 0.0

pos, lix = {}, {}
for label, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    ctx = build_cpa_context(g, s, TODAY)
    sold60, spend60 = ctx[0], ctx[2]
    buyers = ctx[3] if len(ctx) == 4 else None
    ins, d = [], L0
    while d <= L1:
        e = min(d + dt.timedelta(days=6), L1)
        ins += g._get_all(s.meta.account_path + "/insights", {"level": "ad", "time_range": json.dumps({"since": d.isoformat(), "until": e.isoformat()}),
                                                              "fields": "ad_id,spend,actions", "limit": "100"})
        d = e + dt.timedelta(days=1)
    agg = defaultdict(lambda: dict(sp=0.0, acts=defaultdict(float)))
    for i in ins:
        x = agg[i["ad_id"]]
        x["sp"] += float(i.get("spend") or 0)
        for a in i.get("actions") or []:
            x["acts"][a["action_type"]] += float(a["value"])
    live = {a["id"]: a for a in g._get_all(s.meta.account_path + "/ads", {"fields": "name,status,effective_status,"
            "creative{object_story_spec,asset_feed_spec,link_url},adset{id,name,status,daily_budget,promoted_object},"
            "campaign{id,name,status,daily_budget,created_time}", "limit": "500"})}
    since = int(dt.datetime(2026, 12, 3, tzinfo=dt.timezone(dt.timedelta(hours=8))).timestamp())
    acts = g._get_all(s.meta.account_path + "/activities", {"fields": "actor_name,object_id,event_type,event_time,extra_data",
                                                           "since": str(since), "limit": "500"})
    last = {}
    for ev in sorted(acts, key=lambda e: e.get("event_time", "")):
        if "run_status" in (ev.get("event_type") or ""):
            last[ev.get("object_id")] = (ev.get("actor_name") or "?", ev.get("event_time", "")[:16], ev.get("extra_data") or "")
    line = s.kpi.cpl_threshold_myr
    for aid, x in agg.items():
        a = live.get(aid)
        if not a or a["campaign"]["name"].lower().startswith("(webinarkit)") or x["sp"] <= 0:
            continue
        po = a["adset"].get("promoted_object") or {}
        conv = po.get("custom_conversion_id")
        mr = x["acts"].get(f"offsite_conversion.custom.{conv}", 0) if conv else x["acts"].get("offsite_conversion.fb_pixel_complete_registration", 0)
        cr = a.get("creative") or {}
        oss = cr.get("object_story_spec") or {}
        link = ((oss.get("video_data") or {}).get("call_to_action") or {}).get("value", {}).get("link") or (oss.get("link_data") or {}).get("link") \
            or cr.get("link_url") or "page post / 读不到"
        n60 = position_sales(buyers, sold60, _mkey(a["campaign"]["name"]), a["adset"]["name"], a["name"])
        pos[aid] = dict(acct=label, a=a, sp=x["sp"], meta=int(mr), sales=[], line=line, n60=n60, s60=spend60.get(aid, 0.0),
                        hard=s.cpa.hard_stop_myr, conv=conv or po.get("custom_event_type") or "?", link=link,
                        last=last.get(aid), cb=myr(a["campaign"].get("daily_budget")), ab=myr(a["adset"].get("daily_budget")),
                        banned=compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"])
        cn = a["campaign"]["name"]
        for cname in {cn, "(LIVE) " + cn}:
            for asn in {a["adset"]["name"], a["adset"]["name"].replace("28+", "30+")}:
                lix.setdefault((_mkey(cpa.norm(cname)), _mkey(cpa.norm(asn)), loose(a["name"])), aid)

regs_by = defaultdict(list)
for i, r in enumerate(reg):
    d = cpa.parse_date(r.get("Created date", ""))
    if d:
        for k in who(r):
            regs_by[k].append((d, i, r))
for p in paid:
    d = cpa.parse_date(p.get("Date", ""))
    if not d or d < U0 or not who(p):
        continue
    mine = sorted({(dd, i): r for k in who(p) for dd, i, r in regs_by.get(k, []) if dd <= d}.items())
    if not mine:
        continue
    same = [r for (_dd, _i), r in mine if src(p.get("Source")) and src(r.get("Source")) == src(p.get("Source"))]
    r = same[-1] if same else mine[-1][1]
    aid = lix.get(key_of(r)) if (r.get("UTM Campaign") or "").strip() else None
    if aid:
        pos[aid]["sales"].append(d)

print(f"现在 {dt.datetime.utcnow() + dt.timedelta(hours=8):%m-%d %H:%M} MYT · 直播两期 {L0:%m/%d}→{L1:%m/%d} Meta · 单 = 10/29 起 owner 11/25 规则")
for acct in ("MY", "SG"):
    P = sorted((p for p in pos.values() if p["acct"] == acct), key=lambda p: (p["a"]["campaign"]["name"], p["a"]["adset"]["name"], p["a"]["name"]))
    print(f"\n################ {acct}（{len(P)} 支）")
    cur = None
    for p in P:
        a = p["a"]
        if a["campaign"]["name"] != cur:
            cur = a["campaign"]["name"]
            print(f" ▸ {cur} · campaign {a['campaign']['id']} · [{a['campaign']['status']}] · CBO RM{p['cb']:.0f} · 报名转化 {p['conv']} · 建 {a['campaign'].get('created_time', '')[:10]}")
        st = "/".join(z[:3] for z in (a["campaign"]["status"], a["adset"]["status"], a["status"]))
        cpl = f"CPL {p['sp'] / p['meta']:.0f}" if p["meta"] else "0 报名"
        h = (f" · 60天 CPA {p['s60'] / p['n60']:,.0f}" + (" ⚠️超硬线" if p["s60"] / p["n60"] > p["hard"] else "")) if p["n60"] else " · 60天 0 单"
        fl = (" ⛔禁跑" if p["banned"] else "") + (f" ⚠️{a['effective_status']}" if a["effective_status"] in ("DISAPPROVED", "WITH_ISSUES") else "")
        lc = p["last"]
        lt = f"最后改状态 {lc[0]} {lc[1]} {lc[2][:60]}" if lc else "12/03 起无 ad 状态记录"
        print(f"  {a['adset']['name']} · {a['name']} · ad {a['id']} · [{st}]{fl} · ad set RM{p['ab']:.0f}\n"
              f"      RM{p['sp']:,.0f} · Meta {p['meta']} · {cpl} · 单 {len(p['sales'])}"
              + (f"（{', '.join(f'{x:%m/%d}' for x in sorted(p['sales']))}）" if p["sales"] else "") + h + f"\n      {lt} · 链接 {p['link'][:60]}")
print("\nLIVE REOPEN 1231 DONE (read-only)")
