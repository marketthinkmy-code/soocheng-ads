# -*- coding: utf-8 -*-
"""owner 2026-12-12「SG 也有什么可以建」→ AskUserQuestion「两个都建」(Broad CBO + Purchase LAL CBO).

Data (report_audiences_1119.py 12/12 11:40, 10/29 起, 报名表真报名去机器人): SG Purchase LAL RM1,907 / 18 / 1 单 / CPA 1,907 / 5.6%;
SG Broad RM10,090 / 99 / 4 单 / CPA 2,523 / 4.0%. Ads = SG new-video winners 12/10 起 (09:48 read): V9 1 分钟说服你 (Broad 1204 CPL 31) ·
V3 怕的其实是「不懂」 (Travel 1-1-4 CPL 37) · H1 交易 Prop Firm 其实很容易 (Broad 1203 CPL 46) · V12 星期二下午两点 (Travel CPL 36).
  ① [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 › «Broad | SG 28+»: geo / locales from SG 1204 V6 ad set, Advantage+ ON,
     age suggestion 28–65 (targeting rule 10/08).
  ② [SG] STOCKBLOOM | NEW VIDEO · Purchase LAL | 1-1-4 | 1212 › «Purchase LAL 5% | SG 28+»: geo / locales / custom_audiences /
     exclusions from the 1017 LAL set that sold (120249918199040521), hard lock 28–65, Advantage+ OFF.
Each: CBO RM100/day, campaign PAUSED (owner removes Audience Network in Ads Manager first — placements NOT written, rule 11/19),
报名转化 = pixel 2602956993413536 + COMPLETE_REGISTRATION (rule 12/04), optimisation fields from SG 1204 V6 ad set.
Ads reuse the exact SG 1204 creative (same video / copy / headline / link https://soochenginvesting.com/ / url_tags).
Monitor: name contains NEW VIDEO → RM80 (SG line is 80 anyway). Ban gate. Idempotent by name.
CONFIRM=true writes and reads back; otherwise dry-run (no write)."""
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
LAL_TEMPLATE = "120249918199040521"            # [SG] PURCHASE LAL 5% | 1-1-5 | 1017 › Purchase LAL 5% | SG 28+ (set that sold)
OPT_TEMPLATE = "120250930264970521"            # 1204 › Broad | SG 28+ · V6 (pixel CR, owner-approved 1204 build)
SRC = {"V9": "120250930276700521", "V3": "120250930280700521", "H1": "120250930273030521", "V12": "120250930283930521"}
KEYS = ["V9", "V3", "H1", "V12"]
CAMPS = [("[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212", "Broad | SG 28+", "broad"),
         ("[SG] STOCKBLOOM | NEW VIDEO · Purchase LAL | 1-1-4 | 1212", "Purchase LAL 5% | SG 28+", "lal")]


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

ot = T(g.get_object, OPT_TEMPLATE, "name,campaign{id},targeting,promoted_object,optimization_goal,billing_event,attribution_spec,"
                                   "regional_regulated_categories,regional_regulation_identities")
assert ot["campaign"]["id"] == SRC_CAMPAIGN
po0 = ot["promoted_object"]
assert str(po0.get("pixel_id")) == PIXEL and (po0.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
    and not po0.get("custom_conversion_id"), po0
po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
src_camp = T(g.get_object, SRC_CAMPAIGN, "objective")
TGT = {}
bt = ot["targeting"]
assert (bt.get("geo_locations") or {}).get("countries") == ["SG"], bt.get("geo_locations")
tb = {k: bt[k] for k in ("geo_locations", "locales") if k in bt}
tb.update(age_min=bt.get("age_min", 25), age_max=65, age_range=[28, 65], targeting_automation={"advantage_audience": 1})
TGT["broad"] = tb
print(f"  Broad 受众（来自 «{ot['name']}»）· geo {tb['geo_locations'].get('countries')} · locales {tb.get('locales')} · Advantage+ 开 · 建议 28–65")
lt = T(g.get_object, LAL_TEMPLATE, "name,campaign{name},targeting")
lb = lt["targeting"]
assert (lb.get("geo_locations") or {}).get("countries") == ["SG"], lb.get("geo_locations")
assert lb.get("custom_audiences"), "LAL 模板没有自订受众"
tl = {k: lb[k] for k in ("geo_locations", "locales", "flexible_spec") if k in lb}
tl["custom_audiences"] = [{"id": str(x["id"])} for x in lb["custom_audiences"]]
if lb.get("excluded_custom_audiences"):
    tl["excluded_custom_audiences"] = [{"id": str(x["id"])} for x in lb["excluded_custom_audiences"]]
tl.update(age_min=28, age_max=65, targeting_automation={"advantage_audience": 0})
TGT["lal"] = tl
print(f"  LAL 受众（来自 «{lt['campaign']['name']}» › «{lt['name']}»）· 自订受众 {[x.get('name') for x in lb['custom_audiences']]} · "
      f"排除 {[x.get('name') for x in lb.get('excluded_custom_audiences') or []]} · locales {tl.get('locales')} · 硬锁 28–65 · Advantage+ 关")
print(f"  优化模板 «{ot['name']}» · opt {ot['optimization_goal']} · 报名转化 {po} · objective {src_camp.get('objective')} · 版位不写")

existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
for cname, ASET, tk in CAMPS:
    print(f"  ▶ «{cname}» · CBO RM{BUDGET // 100}/天 · campaign PAUSED · 已存在 {cname in existing}")
    print(f"      › «{ASET}» ACTIVE · ads: " + " · ".join(f"{k} {src[k][0]['name']}" for k in KEYS))
if not CONFIRM:
    print("BUILD NV SG BROAD LAL 1212 DONE (dry-run)")
    raise SystemExit(0)

for cname, ASET, tk in CAMPS:
    keys = KEYS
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
                billing_event=ot["billing_event"], targeting=TGT[tk], promoted_object=po,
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
print("BUILD NV SG BROAD LAL 1212 DONE")
