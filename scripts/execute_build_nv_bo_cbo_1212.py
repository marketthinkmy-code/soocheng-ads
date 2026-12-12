# -*- coding: utf-8 -*-
"""owner 2026-12-12 AskUserQuestion「现在建现在开」— MY Business Owner × new-video winners CBO.

Why (report_audiences_1119.py 12/12 11:40, 10/29 起, 报名表真报名去机器人): MY Business Owner RM3,638 / 56 真报名 / 2 单 /
CPA 1,819 / 3.6% = MY 每单成本最低的受众, 12/05 起没在跑, 新视频从没投过。

  STOCKBLOOM | NEW VIDEO · Business Owner | 1-1-4 | 1212 — CBO RM100/day, campaign PAUSED (owner removes Audience Network
  in Ads Manager first — placements are NOT written, owner rule 11/19), one ad set «Business Owner | MY 28+» ACTIVE:
  geo / locales / interests copied from BUSINESS OWNER 1017 › Business Owner | MY 28+ (120251454700740329, same source as
  CBO · BO 1130), hard lock 28–65, Advantage+ OFF (targeting rule 10/08), 报名转化 = pixel 2602956993413536 +
  COMPLETE_REGISTRATION (owner rule 12/04), optimisation / billing / attribution / regional fields from MY 1204 V9 ad set.
  Ads: 为什么我做期货 (V12 期货) · 怕的其实是「不懂」(V3) · 怕的不是交易，是不懂 (V10) · 1 分钟说服你 (V9) — exact creative of the
  MY 1204 source ad (same video, copy, headline, link https://soochenginvesting.com/, url_tags).
Monitor: name contains NEW VIDEO → RM80 override (same rule as test_live_my5_broad_cbo_1207_new_video_campaigns_use_rm80).
Ban gate. Idempotent by name. CONFIRM=true writes and reads back; otherwise dry-run (no write)."""
from __future__ import annotations

import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
LINK = "https://soochenginvesting.com/"
PIXEL = "2602956993413536"
BUDGET = 10000                                 # RM100/day (CBO)
SRC_CAMPAIGN = "120252236198990329"            # STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204
AUD_TEMPLATE = "120251454700740329"            # (Webinarkit) STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1017 › Business Owner | MY 28+
OPT_TEMPLATE = "120252236204740329"            # 1204 › News | MY 28+ · V9 (pixel CR)
SRC = {"V12 期货": "120252237493520329", "V3": "120252236207380329", "V10": "120252236206540329", "V9": "120252236205060329"}
CNAME = "STOCKBLOOM | NEW VIDEO · Business Owner | 1-1-4 | 1212"
ASET = "Business Owner | MY 28+"
KEEP = ("geo_locations", "locales", "flexible_spec", "exclusions", "excluded_custom_audiences")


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


s = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
g = graph_client(s)
acct = s.meta.account_path
banned = list(s.compliance.banned_creatives or [])
print("APPLY" if CONFIRM else "DRY-RUN")

src = {}
for lab, aid in SRC.items():
    a = T(g.get_object, aid, "name,campaign{id,name},adset{name},creative{id,name,object_story_spec,url_tags}")
    cr = a["creative"]
    assert a["campaign"]["id"] == SRC_CAMPAIGN, (lab, a["campaign"])
    assert a["adset"]["name"] == f"News | MY 28+ · {lab}", (lab, a["adset"]["name"])
    assert link_of(cr) == LINK, (lab, link_of(cr))
    assert not compliance.is_banned(a["name"], banned) and "🚫" not in a["name"], (lab, a["name"])
    src[lab] = (a, cr)
    print(f"  {lab}: 来源 {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {aid} · creative {cr['id']} · "
          f"url_tags {'有' if cr.get('url_tags') else '无'} · 链接 {LINK} ✅")

at = T(g.get_object, AUD_TEMPLATE, "name,campaign{name},targeting")
st = at["targeting"]
assert st.get("flexible_spec"), "no interests on template"
targeting = {k: st[k] for k in KEEP if k in st}
targeting.update(age_min=28, age_max=65, targeting_automation={"advantage_audience": 0})
ints = [i.get("name") for f in st["flexible_spec"] for k in ("interests", "behaviors", "work_positions", "industries")
        for i in (f.get(k) or [])]
ot = T(g.get_object, OPT_TEMPLATE, "name,campaign{id},promoted_object,optimization_goal,billing_event,attribution_spec,"
                                   "regional_regulated_categories,regional_regulation_identities")
assert ot["campaign"]["id"] == SRC_CAMPAIGN
po0 = ot["promoted_object"]
assert str(po0.get("pixel_id")) == PIXEL and (po0.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
    and not po0.get("custom_conversion_id"), po0
po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
src_camp = T(g.get_object, SRC_CAMPAIGN, "objective")
print(f"  受众模板 «{at['campaign']['name']}» › «{at['name']}» · geo {(targeting.get('geo_locations') or {}).get('countries')} · "
      f"locales {targeting.get('locales')} · 硬锁 28–65 · Advantage+ 关 · 兴趣 {len(ints)}：{', '.join(ints[:8])}{' …' if len(ints) > 8 else ''}")
print(f"  优化模板 «{ot['name']}» · opt {ot['optimization_goal']} · 报名转化 {po} · objective {src_camp.get('objective')} · 版位不写")

existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
print(f"  ▶ «{CNAME}» · CBO RM{BUDGET // 100}/天 · campaign PAUSED · 已存在 {CNAME in existing}")
print(f"      › «{ASET}» ACTIVE · ads: " + " · ".join(f"{k} {src[k][0]['name']}" for k in SRC))
if not CONFIRM:
    print("BUILD NV BO CBO 1212 DONE (dry-run)")
    raise SystemExit(0)

if CNAME in existing:
    cid = existing[CNAME]["id"]
    print(f"  = «{CNAME}» 已存在 {cid}")
else:
    cid = T(g.create_campaign, acct, name=CNAME, objective=src_camp.get("objective") or "OUTCOME_SALES", status="PAUSED",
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
for k in SRC:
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
    print(f"      ad set «{x['name']}» {x['id']} · {x['status']} · 年龄 {t2.get('age_min')}–{t2.get('age_max')} · Advantage+ "
          f"{(t2.get('targeting_automation') or {}).get('advantage_audience')} · geo {(t2.get('geo_locations') or {}).get('countries')} · 报名转化 {rpo}")
for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,creative{id},adset{name}", "limit": "20"}):
    px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
    print(f"      › {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['status']}/{a['effective_status']} · "
          f"creative {(a.get('creative') or {}).get('id')} · 追踪像素 {px}")
print("BUILD NV BO CBO 1212 DONE")
