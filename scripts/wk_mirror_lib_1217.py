# -*- coding: utf-8 -*-
"""owner 2026-12-16 ~16:4x「两个都照建议做，CBO RM100。建好先关着」+「总之，一切跟回我原本的 webinarkit 开头的 campaign 去设置
pixel & conversion」(screenshot: Dataset «SC Webinarkit register» · Conversion event «WED WEBINARKIT REGISTER (ID 1048291251556714)»).

Mirror the live-cycle STOCKBLOOM campaigns as (Webinarkit) campaigns — same structure, ad sets (name + audience), ads (video,
copy, headline, CTA, url_tags). Changes vs the source:
  • campaign name: "(Webinarkit) " + source name with "| a-b-c | MMDD" → "| 1-<ad sets>-<max ads per set> | 1217"; campaign PAUSED.
  • budget: source CBO → CBO RM100; source ABO → stays ABO, every ad set RM50 (owner plan「ABO 每个 ad set RM50」).
  • 报名转化 / optimisation / attribution / regional fields: copied from the owner's ORIGINAL (Webinarkit) ad set of that account
    (MY BROAD MY 1017 › Broad | MY 28+ · SG BROAD SG 1030 › Broad | SG 28+) — asserted to be the WED WEBINARKIT REGISTER custom
    conversion (MY 1048291251556714 / SG 1614065190214320) on dataset 1338380974889410.
  • ad tracking pixels: copied from the owner's original Webinarkit ad of that account.
  • link: https://soochenginvesting.com/webinarkit-register-wed (new creative; everything else from the source creative).
  • placements: NOT written (owner rule 11/19) → automatic; owner removes Audience Network / IG Explore in Ads Manager.
Ad sets + ads are created ACTIVE (Meta review starts), campaign stays PAUSED = 0 spend; owner opens. Ban gate; source ads that are
DELETED / DISAPPROVED / WITH_ISSUES / banned are skipped. Idempotent by name. CONFIRM=true writes and reads back."""
from __future__ import annotations

import os
import re
import time

from adbot import compliance
from adbot.clients.graph import _encode
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
WK_LINK = "https://soochenginvesting.com/webinarkit-register-wed"
DATASET = "1338380974889410"
CBO_BUDGET, ABO_BUDGET = 10000, 5000
PLACEMENT_KEYS = ("publisher_platforms", "facebook_positions", "instagram_positions", "audience_network_positions",
                  "messenger_positions", "threads_positions", "whatsapp_positions", "device_platforms", "effective_publisher_platforms",
                  "effective_facebook_positions", "effective_instagram_positions", "effective_audience_network_positions",
                  "effective_messenger_positions", "effective_threads_positions", "effective_whatsapp_positions",
                  "effective_device_platforms")
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES", "DELETED", "ARCHIVED")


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


def new_name(src: str, nsets: int, nads: int) -> str:
    base = re.sub(r"^\(LIVE\)\s*", "", src)
    base = re.sub(r"\|\s*\d+-\d+-\d+\s*\|\s*\d{4}\s*$", f"| 1-{nsets}-{nads} | 1217", base)
    return "(Webinarkit) " + base


def run(cfg: str, sources: list[str], tpl_adset: str, tpl_ad: str, conv: str, label: str) -> None:
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    acct = s.meta.account_path
    banned = list(s.compliance.banned_creatives or [])
    print(f"{label} · {'APPLY' if CONFIRM else 'DRY-RUN'} · 照建 Webinarkit 版 · campaign 全部 PAUSED")

    ta = T(g.get_object, tpl_adset, "name,campaign{name},promoted_object,optimization_goal,billing_event,attribution_spec,"
                                    "regional_regulated_categories,regional_regulation_identities")
    po = ta["promoted_object"]
    assert ta["campaign"]["name"].lower().startswith("(webinarkit)"), ta["campaign"]["name"]
    assert str(po.get("custom_conversion_id")) == conv and str(po.get("pixel_id")) == DATASET, po
    tad = T(g.get_object, tpl_ad, "name,campaign{name},tracking_specs")
    assert tad["campaign"]["name"].lower().startswith("(webinarkit)"), tad["campaign"]["name"]
    tracking = tad.get("tracking_specs") or []
    print(f"  报名转化 / 优化模板（owner 原本的 Webinarkit）：«{ta['campaign']['name']}» › «{ta['name']}» · {po} · opt {ta['optimization_goal']}")
    print(f"  追踪像素模板：«{tad['campaign']['name']}» · {tad['name']} · "
          f"{sorted({p for t in tracking for p in (t.get('fb_pixel') or [])})}")
    print(f"  链接：{WK_LINK}")

    plan = []
    for scid in sources:
        sc = T(g.get_object, scid, "name,objective,daily_budget,bid_strategy,special_ad_categories,special_ad_category_country")
        assert not sc["name"].lower().startswith("(webinarkit)"), sc["name"]
        sets = T(g._get_all, scid + "/adsets", {"fields": "name,status,effective_status,targeting,bid_strategy,daily_budget", "limit": "50"})
        sets = [x for x in sets if x["effective_status"] not in ("DELETED", "ARCHIVED")]
        rows = []
        for x in sorted(sets, key=lambda x: x["name"]):
            ads = T(g._get_all, x["id"] + "/ads", {"fields": "name,status,effective_status,creative{id}", "limit": "50"})
            keep = []
            for a in ads:
                if a["effective_status"] in BAD_EFF or compliance.is_banned(a["name"], banned) or "🚫" in a["name"]:
                    print(f"    ⛔ 跳过 {x['name']} · {a['name']} · ad {a['id']} · {a['effective_status']}")
                    continue
                cr = T(g.get_object, a["creative"]["id"], "id,name,body,title,object_story_spec,url_tags")
                vd = vdata(cr)
                msg, title = vd.get("message") or cr.get("body") or "", vd.get("title") or cr.get("title") or ""
                assert vd.get("video_id") and msg and cr.get("url_tags"), (a["id"], cr["id"])
                oss = {"page_id": (cr.get("object_story_spec") or {}).get("page_id"), "video_data": {
                    "video_id": vd["video_id"], "message": msg,
                    "call_to_action": {"type": (vd.get("call_to_action") or {}).get("type") or "LEARN_MORE", "value": {"link": WK_LINK}}}}
                if title:
                    oss["video_data"]["title"] = title
                if (cr.get("object_story_spec") or {}).get("instagram_user_id"):
                    oss["instagram_user_id"] = cr["object_story_spec"]["instagram_user_id"]
                for k in ("image_hash", "image_url"):
                    if vd.get(k):
                        oss["video_data"][k] = vd[k]
                        break
                keep.append(dict(name=a["name"], src=a, cr=cr, oss=oss, msg=msg, title=title))
            if not keep:
                continue
            t = {k: v for k, v in x["targeting"].items() if k not in PLACEMENT_KEYS}
            rows.append(dict(name=x["name"], src=x, targeting=t, ads=keep))
        cbo = bool(int(sc.get("daily_budget") or 0))
        nads = max(len(r["ads"]) for r in rows)
        cname = new_name(sc["name"], len(rows), nads)
        plan.append(dict(src=sc, name=cname, cbo=cbo, sets=rows))
        print(f"\n  ▶ «{cname}» ← «{sc['name']}» · campaign {scid} · "
              + (f"CBO RM{CBO_BUDGET // 100}" if cbo else f"ABO · 每个 ad set RM{ABO_BUDGET // 100}") + " · PAUSED"
              + f" · 特殊类别 {sc.get('special_ad_categories')} / 国家 {sc.get('special_ad_category_country')}")
        for r in rows:
            t = r["targeting"]
            fs = t.get("flexible_spec") or []
            ints = [i.get("name") for f in fs for i in (f.get("interests") or []) + (f.get("behaviors") or [])]
            ca = [c.get("name") or c.get("id") for c in (t.get("custom_audiences") or [])]
            print(f"     › «{r['name']}» · 年龄 {t.get('age_min')}–{t.get('age_max')}"
                  + (f"（建议 {t.get('age_range')}）" if t.get("age_range") else "")
                  + f" · Advantage+ {(t.get('targeting_automation') or {}).get('advantage_audience')} · geo {(t.get('geo_locations') or {}).get('countries')}"
                  + (f" · 兴趣/行为 {len(ints)} 个" if ints else "") + (f" · 受众 {ca}" if ca else ""))
            for p in r["ads"]:
                print(f"        · {p['name']}（来源 ad {p['src']['id']} · 原链接 {link_of(p['cr']) or '(读不到)'} → {WK_LINK}"
                      f" · 标题「{p['title'] or '—'}」）")
    print(f"\n  合计 {len(plan)} 个 campaign · {sum(len(c['sets']) for c in plan)} 个 ad set · "
          f"{sum(len(r['ads']) for c in plan for r in c['sets'])} 支 ad")
    if not CONFIRM:
        print(f"MIRROR {label} DONE (dry-run)")
        return

    existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
    all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "200"})
    for c in plan:
        # 一模一样: the source's special ad categories as-is (the live-cycle sources have none). Runs 49757197456 / 49764461531
        # wrongly fell back to the config's FINANCIAL_PRODUCTS_SERVICES → MY campaign got country MY, SG ad set was refused.
        sac = list(c["src"].get("special_ad_categories") or [])
        sacc = list(c["src"].get("special_ad_category_country") or [])
        if c["name"] in existing:
            cid = existing[c["name"]]["id"]; print(f"\n  = «{c['name']}» 已存在 {cid}")
            cur = T(g.get_object, cid, "special_ad_categories,special_ad_category_country")
            if sorted(cur.get("special_ad_categories") or []) != sorted(sac) or sorted(cur.get("special_ad_category_country") or []) != sorted(sacc):
                T(g._request, "POST", cid, data=_encode({"special_ad_categories": sac, "special_ad_category_country": sacc}))
                cur = T(g.get_object, cid, "special_ad_categories,special_ad_category_country")
                print(f"    特殊类别改回跟来源一样 → {cur.get('special_ad_categories')} / {cur.get('special_ad_category_country')}")
                assert sorted(cur.get("special_ad_categories") or []) == sorted(sac), cur
        else:
            kw = dict(name=c["name"], objective=c["src"].get("objective") or "OUTCOME_SALES", status="PAUSED",
                      special_ad_categories=sac, buying_type="AUCTION")
            if sacc:
                kw["special_ad_category_country"] = sacc
            if c["cbo"]:
                kw.update(daily_budget=CBO_BUDGET, bid_strategy="LOWEST_COST_WITHOUT_CAP")
            else:
                kw.update(is_adset_budget_sharing_enabled=False)   # Meta requires it for ABO (run 49754917316)
            cid = T(g.create_campaign, acct, **kw)["id"]
            print(f"\n  + «{c['name']}» campaign {cid}")
            time.sleep(4)
        have_sets = {x["name"]: x["id"] for x in T(g._get_all, cid + "/adsets", {"fields": "name", "limit": "50"})}
        for r in c["sets"]:
            if r["name"] in have_sets:
                sid = have_sets[r["name"]]
            else:
                kw = dict(name=r["name"], campaign_id=cid, status="ACTIVE", optimization_goal=ta["optimization_goal"],
                          billing_event=ta["billing_event"], targeting=r["targeting"], promoted_object=po,
                          attribution_spec=ta.get("attribution_spec"),
                          regional_regulated_categories=ta.get("regional_regulated_categories") or [],
                          regional_regulation_identities=ta.get("regional_regulation_identities") or {})
                if not c["cbo"]:
                    kw.update(daily_budget=ABO_BUDGET, bid_strategy="LOWEST_COST_WITHOUT_CAP")
                sid = T(g.create_adset, acct, **kw)["id"]
                time.sleep(4)
            have_ads = {x["name"] for x in T(g._get_all, sid + "/ads", {"fields": "name", "limit": "50"})}
            for p in r["ads"]:
                if p["name"] in have_ads:
                    continue
                same = [x for x in all_cr if (x.get("name") or "").startswith(p["name"] + " · WK") and link_of(x) == WK_LINK
                        and vdata(x).get("message") == p["msg"]]
                if same:
                    crid = max(same, key=lambda x: int(x["id"]))["id"]
                else:
                    crid = T(g.create_adcreative, acct, name=p["name"] + " · WK", url_tags=p["cr"]["url_tags"],
                             object_story_spec=p["oss"])["id"]
                    all_cr.append({"id": crid, "name": p["name"] + " · WK", "object_story_spec": p["oss"]})
                    time.sleep(3)
                kw = dict(name=p["name"], adset_id=sid, creative={"creative_id": crid}, status="ACTIVE")
                if tracking:
                    kw["tracking_specs"] = tracking
                T(g.create_ad, acct, **kw)
                time.sleep(4)
        time.sleep(5)
        cc = T(g.get_object, cid, "name,status,effective_status,daily_budget")
        assert cc["status"] == "PAUSED", cc
        cb = int(cc.get("daily_budget") or 0)
        print(f"  ✅ «{cc['name']}» · campaign {cid} · {cc['status']}/{cc['effective_status']} · " + (f"CBO RM{cb // 100}" if cb else "ABO"))
        for x in T(g._get_all, cid + "/adsets", {"fields": "name,status,daily_budget,promoted_object", "limit": "50"}):
            rpo = x["promoted_object"]
            ok = str(rpo.get("custom_conversion_id")) == conv and str(rpo.get("pixel_id")) == DATASET
            ab = int(x.get("daily_budget") or 0)
            print(f"      {'✅' if ok else '⚠️'} ad set «{x['name']}» {x['id']} · {x['status']}" + (f" · RM{ab // 100}" if ab else "")
                  + f" · 报名转化 {rpo.get('custom_conversion_id')} · dataset {rpo.get('pixel_id')}")
        for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,creative{id},adset{name}", "limit": "100"}):
            px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
            cr = T(g.get_object, (a.get("creative") or {}).get("id"), "object_story_spec,url_tags")
            ok = link_of(cr) == WK_LINK
            print(f"      {'✅' if ok else '⚠️'} › {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['status']}/{a['effective_status']} · "
                  f"链接 {link_of(cr)} · url_tags {'有' if cr.get('url_tags') else '无'} · 追踪像素 {px}")
    print(f"MIRROR {label} DONE")
