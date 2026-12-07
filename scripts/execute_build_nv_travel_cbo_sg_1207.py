# -*- coding: utf-8 -*-
"""owner 2026-12-07「是不是要建新受众，for 我这批新广告，我 sg 也要」→「不要 LAL 還有什麼受眾，哪些受眾過往 新加坡成交最多？」→
AskUserQuestion「Travel | SG 28+（推荐）」+「两个都建（同 MY）」.

Two SG CBO test campaigns for the new videos in a NEW audience (Travel | SG 28+; SG buyers by phone 65 in the Paid list:
Broad 22 · Travel 19 · Golf 15 · Running 13; 10/29 onward Travel RM1,527 / 13 real regs / 1 sale), grouped by SG's own
Thursday-window CPL (12/03 → 12/07, META ad-level read, 1203 + 1204 combined):
  ① [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 — H1 (43) · V12 期货 (45) · V3 (49) · V12 (59)
  ② [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 — V9 (73) · V2(II) (82) · V5 老师 (82) · V6 (83) · FS (86)
Each: CBO RM100/day, campaign PAUSED (owner switches it on after removing Audience Network / IG Explore in Ads Manager —
placements are NOT written, owner rule 11/19), one ad set «Travel | SG 28+» ACTIVE: audience copied from the owner's
(Webinarkit) [SG] STOCKBLOOM | TRAVEL SG | 1-1-2 | 1030 › Travel | SG 28+ (geo / locales / travel interests + behaviours /
excluded 15-day registrants), hard-locked age 28–65 with Advantage+ audience OFF and no age_range (targeting rule 10/08),
报名转化 = pixel 2602956993413536 + COMPLETE_REGISTRATION (owner rule 12/04 — the template's old webinarkit pixel_rule is NOT
reused), optimisation / billing / attribution / regional fields from the SG 1204 V6 ad set.
Ads reuse the exact creative of the SG 1204 source ad (same video, copy, headline, link https://soochenginvesting.com/,
url_tags). Monitor: NEW VIDEO override RM80 (test_live_sg_travel_cbo_1207_new_video_campaigns_use_rm80). Ban gate.
Idempotent by name. CONFIRM=true writes and reads back; otherwise dry-run (no write)."""
from __future__ import annotations

import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
LINK = "https://soochenginvesting.com/"
PIXEL = "2602956993413536"
BUDGET = 10000                                 # RM100/day per campaign (CBO)
SRC_CAMPAIGN = "120250930263150521"            # [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204
AUD_TEMPLATE = "120250144814840521"            # (Webinarkit) [SG] STOCKBLOOM | TRAVEL SG | 1-1-2 | 1030 › Travel | SG 28+
OPT_TEMPLATE = "120250930264970521"            # 1204 › Broad | SG 28+ · V6 (pixel CR, owner-approved 1204 build)
SRC = {  # label → SG 1204 source ad
    "H1": "120250930273030521", "V12 期货": "120250931409460521", "V3": "120250930280700521", "V12": "120250930283930521",
    "V9": "120250930276700521", "V2(II)": "120250931405380521", "V5 老师": "120250931406990521", "V6": "120250930266810521",
    "FS": "120250930274710521",
}
CAMPS = [("[SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207", ["H1", "V12 期货", "V3", "V12"]),
         ("[SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207", ["V9", "V2(II)", "V5 老师", "V6", "FS"])]
ASET = "Travel | SG 28+"


def T(fn, *a, **k):
    for i in range(10):
        try:
            return fn(*a, **k)
        except Exception as e:                                           # noqa: BLE001
            m = str(e).lower()
            if "try again later" in m and i < 5:
                print(f"      … Meta「try again later」，等 60s 再试（{i + 1}/5）"); time.sleep(60); continue
            if "throttled" not in m and "too many calls" not in m and "request limit" not in m:
                raise
            print(f"      … Meta 限流，等 120s 再试（{i + 1}/10）"); time.sleep(120)
    raise RuntimeError("still throttled after 10 tries")


def link_of(cr: dict) -> str:
    oss = cr.get("object_story_spec") or {}
    vd = oss.get("video_data") or oss.get("link_data") or {}
    return ((vd.get("call_to_action") or {}).get("value") or {}).get("link") or vd.get("link") or ""


s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
g = graph_client(s)
acct = s.meta.account_path
banned = list(s.compliance.banned_creatives or [])
print("APPLY" if CONFIRM else "DRY-RUN")

src = {}
for lab, aid in SRC.items():
    a = T(g.get_object, aid, "name,campaign{id,name},adset{name},creative{id,name,object_story_spec,url_tags}")
    cr = a["creative"]
    assert a["campaign"]["id"] == SRC_CAMPAIGN, (lab, a["campaign"])
    assert a["adset"]["name"] == f"Broad | SG 28+ · {lab}", (lab, a["adset"]["name"])
    assert link_of(cr) == LINK, (lab, link_of(cr))
    assert not compliance.is_banned(a["name"], banned) and "🚫" not in a["name"], (lab, a["name"])
    src[lab] = (a, cr)
    print(f"  {lab}: 来源 {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {aid} · creative {cr['id']} · "
          f"url_tags {'有' if cr.get('url_tags') else '无'} · 链接 {LINK} ✅")

at = T(g.get_object, AUD_TEMPLATE, "name,campaign{name},targeting")
ot = T(g.get_object, OPT_TEMPLATE, "name,campaign{id},promoted_object,optimization_goal,billing_event,attribution_spec,"
                                   "regional_regulated_categories,regional_regulation_identities")
assert at["name"] == ASET, at["name"]
assert ot["campaign"]["id"] == SRC_CAMPAIGN
po0 = ot["promoted_object"]
assert str(po0.get("pixel_id")) == PIXEL and (po0.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
    and not po0.get("custom_conversion_id"), po0
bt = at["targeting"]
assert (bt.get("geo_locations") or {}).get("countries") == ["SG"], bt.get("geo_locations")
assert bt.get("flexible_spec"), "Travel 模板没有兴趣"
targeting = {k: bt[k] for k in ("geo_locations", "locales", "flexible_spec") if k in bt}
if bt.get("excluded_custom_audiences"):
    targeting["excluded_custom_audiences"] = [{"id": str(x["id"])} for x in bt["excluded_custom_audiences"]]
targeting.update(age_min=28, age_max=65, targeting_automation={"advantage_audience": 0})   # hard lock, no age_range
po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
src_camp = T(g.get_object, SRC_CAMPAIGN, "objective")
fs = targeting["flexible_spec"]
n_int = sum(len(x.get("interests") or []) for x in fs)
n_beh = sum(len(x.get("behaviors") or []) for x in fs)
print(f"  受众模板 «{at['campaign']['name']}» › «{at['name']}» · geo {targeting['geo_locations'].get('countries')} · "
      f"locales {targeting.get('locales')} · 兴趣 {n_int} · 行为 {n_beh} · 排除 "
      f"{[x['name'] for x in bt.get('excluded_custom_audiences') or []]} · 硬锁 28–65 · Advantage+ 关")
print(f"  优化模板 «{ot['name']}» · opt {ot['optimization_goal']} · 报名转化 {po} · objective {src_camp.get('objective')} · 版位不写")

existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
for cname, keys in CAMPS:
    print(f"  ▶ «{cname}» · CBO RM{BUDGET // 100}/天 · campaign PAUSED · 已存在 {cname in existing}")
    print(f"      › «{ASET}» ACTIVE · ads: " + " · ".join(f"{k} {src[k][0]['name']}" for k in keys))
if not CONFIRM:
    print("BUILD NV TRAVEL CBO SG 1207 DONE (dry-run)")
    raise SystemExit(0)

for cname, keys in CAMPS:
    if cname in existing:
        cid = existing[cname]["id"]
        print(f"  = «{cname}» 已存在 {cid}")
    else:
        cid = T(g.create_campaign, acct, name=cname, objective=src_camp.get("objective") or "OUTCOME_SALES", status="PAUSED",
                special_ad_categories=[], buying_type="AUCTION", daily_budget=BUDGET, bid_strategy="LOWEST_COST_WITHOUT_CAP")["id"]
        time.sleep(4)
    sets = {x["name"]: x["id"] for x in T(g._get_all, cid + "/adsets", {"fields": "name", "limit": "20"})}
    if ASET in sets:
        sid = sets[ASET]
    else:
        sid = T(g.create_adset, acct, name=ASET, campaign_id=cid, status="ACTIVE", optimization_goal=ot["optimization_goal"],
                billing_event=ot["billing_event"], targeting=targeting, promoted_object=po,
                attribution_spec=ot.get("attribution_spec"),
                regional_regulated_categories=ot.get("regional_regulated_categories") or [],
                regional_regulation_identities=ot.get("regional_regulation_identities") or {})["id"]
        time.sleep(4)
    have = {x["name"] for x in T(g._get_all, sid + "/ads", {"fields": "name", "limit": "20"})}
    for k in keys:
        an = src[k][0]["name"]
        if an not in have:
            T(g.create_ad, acct, name=an, adset_id=sid, creative={"creative_id": src[k][1]["id"]}, status="ACTIVE")
            time.sleep(4)
    time.sleep(5)
    c = T(g.get_object, cid, "name,status,effective_status,daily_budget")
    assert c["status"] == "PAUSED", c
    print(f"  ✅ «{c['name']}» · campaign {cid} · {c['status']}/{c['effective_status']} · CBO RM{int(c.get('daily_budget') or 0) // 100}")
    for x in T(g._get_all, cid + "/adsets", {"fields": "name,status,targeting,promoted_object", "limit": "20"}):
        t2, rpo = x["targeting"], x["promoted_object"]
        assert str(rpo.get("pixel_id")) == PIXEL and (rpo.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
            and not rpo.get("custom_conversion_id"), rpo
        ni = sum(len(f.get("interests") or []) for f in t2.get("flexible_spec") or [])
        print(f"      ad set «{x['name']}» {x['id']} · {x['status']} · age {t2.get('age_min')}–{t2.get('age_max')} · age_range "
              f"{t2.get('age_range')} · Advantage+ {(t2.get('targeting_automation') or {}).get('advantage_audience')} · geo "
              f"{(t2.get('geo_locations') or {}).get('countries')} · 兴趣 {ni} · 排除 "
              f"{[e.get('name') or e.get('id') for e in t2.get('excluded_custom_audiences') or []]} · 报名转化 {rpo}")
    for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,creative{id},adset{name}", "limit": "20"}):
        px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
        print(f"      › {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['status']}/{a['effective_status']} · "
              f"creative {(a.get('creative') or {}).get('id')} · 追踪像素 {px}")
print("BUILD NV TRAVEL CBO SG 1207 DONE")
