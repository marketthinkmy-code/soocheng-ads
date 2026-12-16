# -*- coding: utf-8 -*-
"""READ-ONLY. owner 2026-12-16 (a)「有哪些值得开的？有成交过的，cpl 便宜的，都可以开。我要确保有成绩的都有被开到」and
(b)「(STOCKBLOOM) 开头的…这两场 zoom 直播我新建的，或者，有成交的广告，都要一模一样在 webinarkit campaign 也建」.
MY 5.0 + SG, every ad position since 10/29 (Meta ad insights): spend · Meta 报名 (the ad set's own conversion) · real regs
(Register UTM, S1 bots off, strict campaign › ad set › ad; also matches the pre-rename「(LIVE) 」campaign name and the 1008
「| MY 30+」UTM ad set name) · sales by the owner 11/25 rule · monitor 60-day CPA · 3-layer status.
Section A: (Webinarkit) ads that will NOT deliver after the 12/17 00:00 open, with ≥1 sale or (spend ≥ RM60 and CPL ≤ line).
Section B: non-Webinarkit (STOCKBLOOM / (LIVE)) ads — every ad in campaigns created ≥ 12/02, plus any older one with a sale.
Never prints PII."""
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
NEW_FROM = "2026-12-02"
OPEN_1217 = {"120251454704570329", "120251993979260329", "120251993985380329", "120251995650640329", "120252152142080329",
             "120252152143790329", "120250705919180521", "120250808660410521"}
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
bot = lambda r: cpa.is_bot_registration(r.get("Name", ""), r.get("Experience", ""))
key_of = lambda r: (_mkey(cpa.norm(r.get("UTM Campaign"))), _mkey(cpa.norm(r.get("UTM Ads Set"))), loose(r.get(ad_col)))
src = lambda x: (x or "").strip().lower()

pos, lix = {}, {}
for label, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    ctx = build_cpa_context(g, s, TODAY)
    sold60, spend60 = ctx[0], ctx[2]
    buyers = ctx[3] if len(ctx) == 4 else None
    ins = []
    d = U0
    while d <= TODAY:  # 7-day slices: one big ad-level range gets Meta 400 (12/14)
        e = min(d + dt.timedelta(days=6), TODAY)
        ins += g._get_all(s.meta.account_path + "/insights", {"level": "ad", "time_range": json.dumps({"since": d.isoformat(), "until": e.isoformat()}),
                                                              "fields": "ad_id,ad_name,adset_name,campaign_name,spend,actions", "limit": "100"})
        d = e + dt.timedelta(days=1)
    agg = defaultdict(lambda: dict(sp=0.0, acts=defaultdict(float), n=None))
    for i in ins:
        x = agg[i["ad_id"]]
        x["sp"] += float(i.get("spend") or 0)
        x["n"] = i
        for a in i.get("actions") or []:
            x["acts"][a["action_type"]] += float(a["value"])
    live = {a["id"]: a for a in g._get_all(s.meta.account_path + "/ads", {"fields": "name,status,effective_status,created_time,"
                                           "adset{name,status,promoted_object},campaign{id,name,status,created_time}", "limit": "500"})}
    line = s.kpi.cpl_threshold_myr
    for aid, x in agg.items():
        i = x["n"]
        a = live.get(aid) or dict(id=aid, name=i["ad_name"], status="DELETED", effective_status="DELETED", created_time="",
                                  adset=dict(name=i["adset_name"], status="—"), campaign=dict(id="", name=i["campaign_name"], status="—", created_time=""))
        po = a["adset"].get("promoted_object") or {}
        conv = po.get("custom_conversion_id")
        meta_regs = x["acts"].get(f"offsite_conversion.custom.{conv}", 0) if conv else x["acts"].get("offsite_conversion.fb_pixel_complete_registration", 0)
        n60 = position_sales(buyers, sold60, _mkey(a["campaign"]["name"]), a["adset"]["name"], a["name"])
        pos[aid] = dict(acct=label, a=a, sp=x["sp"], meta=int(meta_regs), real=0, sales=[], line=line, n60=n60, s60=spend60.get(aid, 0.0),
                        hard=s.cpa.hard_stop_myr, conv=conv or po.get("custom_event_type") or "?",
                        banned=compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"])
        cn = a["campaign"]["name"]
        for cname in {cn, "(LIVE) " + cn}:
            for asn in {a["adset"]["name"], a["adset"]["name"].replace("28+", "30+")}:
                lix.setdefault((_mkey(cpa.norm(cname)), _mkey(cpa.norm(asn)), loose(a["name"])), aid)

regs_by = defaultdict(list)
for i, r in enumerate(reg):
    d = cpa.parse_date(r.get("Created date", ""))
    if not d:
        continue
    for k in who(r):
        regs_by[k].append((d, i, r))
    if d >= U0 and (r.get("UTM Campaign") or "").strip() and not bot(r):
        aid = lix.get(key_of(r))
        if aid:
            pos[aid]["real"] += 1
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


def line_of(p):
    a, ns = p["a"], len(p["sales"])
    st = "/".join(x[:3] for x in (a["campaign"]["status"], a["adset"]["status"], a["status"]))
    cpl = f"CPL {p['sp'] / p['meta']:.0f}" if p["meta"] else "0 报名"
    h = (f"60天 CPA {p['s60'] / p['n60']:,.0f}" + (" ⚠️超硬线" if p["s60"] / p["n60"] > p["hard"] else "")) if p["n60"] else ""
    rj = " ⚠️被拒" if a["effective_status"] in ("DISAPPROVED", "WITH_ISSUES") else ""
    return (f"  {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {a['id']} · [{st}]{rj}\n"
            f"      RM{p['sp']:,.0f} · Meta {p['meta']} · {cpl} · 报名表 {p['real']} · 单 {ns}"
            + (f"（{', '.join(f'{x:%m/%d}' for x in sorted(p['sales']))}）" if ns else "") + (f" · {h}" if h else ""))


print(f"现在 {dt.datetime.utcnow() + dt.timedelta(hours=8):%m-%d %H:%M} MYT · 10/29 → {TODAY} · Meta 报名 = 该 ad set 自己的报名转化 · 单 = owner 11/25 规则")
for acct in ("MY", "SG"):
    A = [p for p in pos.values() if p["acct"] == acct and p["a"]["campaign"]["name"].lower().startswith("(webinarkit)")
         and not p["banned"] and p["a"]["status"] != "DELETED"
         and not (p["a"]["campaign"].get("id") in OPEN_1217 and p["a"]["status"] == "ACTIVE" and p["a"]["adset"]["status"] == "ACTIVE")
         and (p["sales"] or (p["sp"] >= 60 and p["meta"] and p["sp"] / p["meta"] <= p["line"]))]
    A.sort(key=lambda p: (-len(p["sales"]), p["sp"] / max(p["meta"], 1)))
    print(f"\n################ A · {acct} · Webinarkit 里关着、有成交或 CPL ≤ 线 {A[0]['line'] if A else ''}（{len(A)} 支）")
    for p in A:
        print(line_of(p))
for acct in ("MY", "SG"):
    B = [p for p in pos.values() if p["acct"] == acct and not p["a"]["campaign"]["name"].lower().startswith("(webinarkit)")
         and p["a"]["status"] != "DELETED" and ((p["a"]["campaign"].get("created_time") or "") >= NEW_FROM or p["sales"])]
    B.sort(key=lambda p: (p["a"]["campaign"]["name"], p["a"]["adset"]["name"], p["a"]["name"]))
    print(f"\n################ B · {acct} · 非 Webinarkit：12/02 后建的 campaign 全部 + 有成交的旧 ad（{len(B)} 支）")
    cur = None
    for p in B:
        if p["a"]["campaign"]["name"] != cur:
            cur = p["a"]["campaign"]["name"]
            print(f" ▸ {cur} · campaign {p['a']['campaign'].get('id')} · 报名转化 {p['conv']}")
        print(line_of(p))
print("\nWK CANDIDATES DONE (read-only)")
