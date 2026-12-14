# -*- coding: utf-8 -*-
"""SG twin of execute_build_wealth_my_1214.py — owner 2026-12-14「1-1-5 财富 keywords no advantage+ stockbloom 30-60 (SG)」.
Same 5 creatives, same interests / behaviour, 30–60 hard lock, Advantage+ OFF, CBO RM100 (same as MY), campaign PAUSED.
Sources are SG-account ads (SG creatives); geo / locales / exclusions from SG BUSINESS OWNER SG 1023 › Business Owner | SG 28+
(120250027167510521); optimisation from SG 1204 V6 ad set (120250930264970521, pixel CR). Monitor: SG line RM80 / 80.

Original MY docstring follows.
owner 2026-12-14「1-1-5 财富 keywords no advantage+ stockbloom 30-60 (MY)」+「你 pick 变现最好的 5 个广告内容」+ 截图受众
+ AskUserQuestion「RM100，照方案建（推荐）」.

  STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214 — CBO RM100/day, campaign PAUSED (owner removes Audience Network / IG Explore in
  Ads Manager and opens it himself — placements NOT written), one ad set «Wealth | MY 30-60» ACTIVE:
  geo / locales / exclusions from BUSINESS OWNER 1017 › Business Owner | MY 28+ (120251454700740329), hard lock 30–60,
  Advantage+ OFF, interests (one OR group, WK screenshot): First class travel 6003076027139 · Wealth management 6003484864669 ·
  Investor 6003587074473 · Portfolio (finance) 6003686523238 · High-net-worth individual 6007695620311 + behaviour Engaged
  shoppers 6071631541183. 报名转化 = pixel 2602956993413536 + COMPLETE_REGISTRATION (owner rule 12/04); optimisation /
  billing / attribution / regional fields from MY 1204 V9 ad set.

Ads (report_top_creatives_1214.py 12/14 15:12, 10/29 起成交排名):
  用我的方法 (4 单) · 年纪大 (4 单) · korea (2 单) — NEW creatives: same video / copy / headline / url_tags as the source
      creative, link changed /webinarkit-register-wed → https://soochenginvesting.com/ (root form = CompleteRegistration → /thank-you).
  怕的不是交易，是不懂 (12/09 场 1 单) · 60 秒，你试过吗 (12/09 场 1 单) — exact existing creative (link already root).
Monitor: no NEW VIDEO in name → MY general line RM60 / 60 (config, not run).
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
AUD_TEMPLATE = "120250027167510521"            # [SG] BUSINESS OWNER SG | 1-1-5 | 1023 › Business Owner | SG 28+
OPT_TEMPLATE = "120250930264970521"            # [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V6 (pixel CR)
CNAME = "[SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214"
ASET = "Wealth | SG 30-60"
KEEP = ("geo_locations", "locales", "exclusions", "excluded_custom_audiences")
INTERESTS = [("6003076027139", "First class travel"), ("6003484864669", "Wealth management"), ("6003587074473", "Investor"),
             ("6003686523238", "Portfolio (finance)"), ("6007695620311", "High-net-worth individual")]
BEHAVIORS = [("6071631541183", "Engaged shoppers")]
# (ad name, source ad, mode)  mode "new" = new creative with LINK; "reuse" = exact existing creative
ADS = [("Video：用我的方法", "120250144813920521", "new"),            # [SG] BROAD SG 1030 › Broad | SG 28+ (1 单)
       ("Video：年纪大的人做不了交易？", "120250144813480521", "new"),  # [SG] BROAD SG 1030 › Broad | SG 28+ (1 单)
       ("Video：freestyle korea", "120250144811900521", "new"),        # [SG] BROAD SG 1030 › Broad | SG 28+
       ("Video：怕的不是交易，是不懂", "120250907881300521", "reuse"),  # (LIVE) [SG] 1203 › V10 (link root)
       ("Video：60 秒，你试过吗", "120250931405380521", "reuse")]       # [SG] 1204 › V2(II) (12/09 场 1 单)


def T(fn, *a, **k):
    for i in range(10):
        try:
            return fn(*a, **k)
        except Exception as e:                                           # noqa: BLE001
            m = str(e).lower()
            if ("try again later" in m or "intermittent" in m or "unexpected error" in m) and i < 5:
                print(f"      … Meta 暂时性错误，等 60s 再试（{i + 1}/5）"); time.sleep(60); continue
            if "throttled" not in m and "too many calls" not in m and "request limit" not in m:
                raise
            print(f"      … Meta 限流，等 120s 再试（{i + 1}/10）"); time.sleep(120)
    raise RuntimeError("still failing after 10 tries")


def vdata(cr: dict) -> dict:
    oss = cr.get("object_story_spec") or {}
    return oss.get("video_data") or {}


def link_of(cr: dict) -> str:
    vd = vdata(cr)
    return ((vd.get("call_to_action") or {}).get("value") or {}).get("link") or ""


s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
g = graph_client(s)
acct = s.meta.account_path
banned = list(s.compliance.banned_creatives or [])
print("APPLY" if CONFIRM else "DRY-RUN")

plan = []
for name, aid, mode in ADS:
    a = T(g.get_object, aid, "name,effective_status,campaign{name},adset{name},creative{id}")
    cr = T(g.get_object, a["creative"]["id"], "id,name,body,title,object_story_spec,url_tags")
    for n in (name, a["name"]):
        assert not compliance.is_banned(n, banned) and "🚫" not in n, n
    assert a["effective_status"] not in ("DISAPPROVED", "WITH_ISSUES"), (name, a["effective_status"])
    vd = vdata(cr)
    full = lambda c, v: v.get("video_id") and (v.get("message") or c.get("body"))   # SG 年纪大 has no headline (as on SG)
    if not full(cr, vd) and mode == "new":
        # SG creatives made from a post id carry no object_story_spec → same-name SG ad whose creative has video_data,
        # preferring the same post (effective_object_story_id) as the source.
        post = T(g.get_object, cr["id"], "effective_object_story_id").get("effective_object_story_id")
        cands = []
        for x in T(g._get_all, acct + "/ads", {"fields": "name,creative{id,effective_object_story_id}", "limit": "100"}):
            if x["name"] != a["name"] or x["id"] == aid:
                continue
            c2 = T(g.get_object, x["creative"]["id"], "id,name,body,title,object_story_spec,url_tags,effective_object_story_id")
            if full(c2, vdata(c2)) and c2.get("url_tags"):
                cands.append((c2.get("effective_object_story_id") != post, x["id"], c2))
        assert cands, (name, "no SG creative with video_data")
        _, alt_ad, cr = sorted(cands, key=lambda t: (t[0], t[1]))[0]
        vd = vdata(cr)
        print(f"    ↳ {name}: 原素材没有视频资料，改用同名 ad {alt_ad} 的 creative {cr['id']}（同帖子 {cr.get('effective_object_story_id') == post}）")
    msg, title = vd.get("message") or cr.get("body") or "", vd.get("title") or cr.get("title") or ""
    assert vd.get("video_id") and msg and cr.get("url_tags"), (name, cr["id"])
    if mode == "reuse":
        assert link_of(cr) == LINK, (name, link_of(cr))
    oss = {"page_id": (cr.get("object_story_spec") or {}).get("page_id"), "video_data": {
        "video_id": vd["video_id"], "message": msg,
        "call_to_action": {"type": "LEARN_MORE", "value": {"link": LINK}}}}
    if title:
        oss["video_data"]["title"] = title
    if (cr.get("object_story_spec") or {}).get("instagram_user_id"):
        oss["instagram_user_id"] = cr["object_story_spec"]["instagram_user_id"]
    for k in ("image_hash", "image_url"):
        if vd.get(k):
            oss["video_data"][k] = vd[k]
            break
    plan.append(dict(name=name, src=a, cr=cr, mode=mode, oss=oss, msg=msg, title=title))
    print(f"  {name}: 来源 {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {aid} · creative {cr['id']} · "
          f"原链接 {link_of(cr) or '(读不到)'} · 标题「{title or '（原本无标题）'}」· video {vd['video_id']} · "
          + ("沿用原素材" if mode == "reuse" else f"新建素材，链接改 {LINK}"))

at = T(g.get_object, AUD_TEMPLATE, "name,campaign{name},targeting")
targeting = {k: at["targeting"][k] for k in KEEP if k in at["targeting"]}
targeting.update(age_min=30, age_max=60, targeting_automation={"advantage_audience": 0},
                 flexible_spec=[{"interests": [{"id": i, "name": n} for i, n in INTERESTS],
                                 "behaviors": [{"id": i, "name": n} for i, n in BEHAVIORS]}])
ot = T(g.get_object, OPT_TEMPLATE, "name,campaign{id},promoted_object,optimization_goal,billing_event,attribution_spec,"
                                   "regional_regulated_categories,regional_regulation_identities")
po0 = ot["promoted_object"]
assert str(po0.get("pixel_id")) == PIXEL and (po0.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
    and not po0.get("custom_conversion_id"), po0
po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
objective = T(g.get_object, ot["campaign"]["id"], "objective").get("objective") or "OUTCOME_SALES"
print(f"  受众：geo {(targeting.get('geo_locations') or {}).get('countries')} · locales {targeting.get('locales')} · 30–60 硬锁 · "
      f"Advantage+ 关 · 兴趣 {', '.join(n for _, n in INTERESTS)} · 行为 {', '.join(n for _, n in BEHAVIORS)} · "
      f"排除 {'有' if targeting.get('excluded_custom_audiences') or targeting.get('exclusions') else '无'}")
print(f"  优化：opt {ot['optimization_goal']} · 报名转化 {po} · objective {objective} · 版位不写")

existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
print(f"  ▶ «{CNAME}» · CBO RM{BUDGET // 100}/天 · campaign PAUSED · 已存在 {CNAME in existing}")
if not CONFIRM:
    print("BUILD WEALTH SG 1214 DONE (dry-run)")
    raise SystemExit(0)

all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "100"})
for p in plan:
    if p["mode"] == "reuse":
        p["cid"] = p["cr"]["id"]
        continue
    same = [c for c in all_cr if (c.get("name") or "").startswith(p["name"]) and link_of(c) == LINK
            and vdata(c).get("message") == p["msg"] and vdata(c).get("title") == p["title"]]
    if same:
        p["cid"] = max(same, key=lambda c: int(c["id"]))["id"]; print(f"  = {p['name']} 已有素材 {p['cid']}"); continue
    p["cid"] = T(g.create_adcreative, acct, name=p["name"], url_tags=p["cr"]["url_tags"], object_story_spec=p["oss"])["id"]
    print(f"  + {p['name']} 新素材 {p['cid']}")
    time.sleep(3)

if CNAME in existing:
    cid = existing[CNAME]["id"]; print(f"  = «{CNAME}» 已存在 {cid}")
else:
    cid = T(g.create_campaign, acct, name=CNAME, objective=objective, status="PAUSED", special_ad_categories=[],
            buying_type="AUCTION", daily_budget=BUDGET, bid_strategy="LOWEST_COST_WITHOUT_CAP")["id"]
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
for p in plan:
    if p["name"] not in have:
        T(g.create_ad, acct, name=p["name"], adset_id=sid, creative={"creative_id": p["cid"]}, status="ACTIVE")
        time.sleep(4)
time.sleep(5)
c = T(g.get_object, cid, "name,status,effective_status,daily_budget")
assert c["status"] == "PAUSED", c
print(f"  ✅ «{c['name']}» · campaign {cid} · {c['status']}/{c['effective_status']} · CBO RM{int(c.get('daily_budget') or 0) // 100}")
for x in T(g._get_all, cid + "/adsets", {"fields": "name,status,targeting,promoted_object", "limit": "20"}):
    t2, rpo = x["targeting"], x["promoted_object"]
    assert str(rpo.get("pixel_id")) == PIXEL and (rpo.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
        and not rpo.get("custom_conversion_id"), rpo
    fs = t2.get("flexible_spec") or []
    print(f"      ad set «{x['name']}» {x['id']} · {x['status']} · 年龄 {t2.get('age_min')}–{t2.get('age_max')} · Advantage+ "
          f"{(t2.get('targeting_automation') or {}).get('advantage_audience')} · geo {(t2.get('geo_locations') or {}).get('countries')} · "
          f"兴趣 {[i.get('name') for f in fs for i in (f.get('interests') or [])]} · 行为 {[i.get('name') for f in fs for i in (f.get('behaviors') or [])]} · 报名转化 {rpo}")
for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,creative{id},adset{name}", "limit": "20"}):
    px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
    cr = T(g.get_object, (a.get("creative") or {}).get("id"), "object_story_spec")
    print(f"      › {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['status']}/{a['effective_status']} · "
          f"creative {(a.get('creative') or {}).get('id')} · 链接 {link_of(cr)} · 追踪像素 {px}")
print("BUILD WEALTH SG 1214 DONE")
