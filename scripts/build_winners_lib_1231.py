# -*- coding: utf-8 -*-
"""Shared builder for the 12/31 live-cycle WINNERS campaigns (owner 2026-12-29「开回 12 个加新建 4 个」).

Each campaign: CBO, campaign PAUSED (owner removes Audience Network / IG Explore in Ads Manager, placements NOT written —
rule 11/19), one ad set ACTIVE, ads ACTIVE (go to review). 报名转化 = pixel 2602956993413536 + COMPLETE_REGISTRATION (rule 12/04);
optimisation / billing / attribution / regional fields from the country's 1204 live ad set. Link https://soochenginvesting.com/.
Ads: mode "reuse" = exact existing live-link creative (asserted link == LINK); "new" = new creative with the source creative's
video / copy / headline / url_tags and the link changed to LINK (source must carry object_story_spec.video_data).
Ban / 🚫 / rejected gate on every source. Idempotent by name. CONFIRM=true writes and reads back; else dry-run (no write)."""
from __future__ import annotations

import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
LINK = "https://soochenginvesting.com/"
PIXEL = "2602956993413536"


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


def vdata(cr):
    return (cr.get("object_story_spec") or {}).get("video_data") or {}


def link_of(cr):
    return (((vdata(cr).get("call_to_action") or {}).get("value")) or {}).get("link") or ""


def targeting_for(g, kind, tpl_id, country):
    t = T(g.get_object, tpl_id, "name,campaign{name},targeting")
    bt = t["targeting"]
    assert (bt.get("geo_locations") or {}).get("countries") == [country], (tpl_id, bt.get("geo_locations"))
    if kind == "broad":
        out = {k: bt[k] for k in ("geo_locations", "locales") if k in bt}
        out.update(age_min=bt.get("age_min", 25), age_max=65, age_range=[28, 65], targeting_automation={"advantage_audience": 1})
        desc = "Advantage+ 开 · 建议 28–65"
    elif kind == "interest":
        out = {k: bt[k] for k in ("geo_locations", "locales", "flexible_spec", "exclusions", "excluded_custom_audiences") if k in bt}
        assert out.get("flexible_spec"), "兴趣模板没有 flexible_spec"
        out.update(age_min=28, age_max=65, targeting_automation={"advantage_audience": 0})
        n = sum(len(f.get("interests") or []) for f in out["flexible_spec"])
        desc = f"兴趣 {n} 个 · 硬锁 28–65 · Advantage+ 关"
    elif kind == "lal":
        assert bt.get("custom_audiences"), "LAL 模板没有自订受众"
        out = {k: bt[k] for k in ("geo_locations", "locales", "flexible_spec") if k in bt}
        out["custom_audiences"] = [{"id": str(x["id"])} for x in bt["custom_audiences"]]
        if bt.get("excluded_custom_audiences"):
            out["excluded_custom_audiences"] = [{"id": str(x["id"])} for x in bt["excluded_custom_audiences"]]
        out.update(age_min=28, age_max=65, targeting_automation={"advantage_audience": 0})
        desc = f"自订受众 {[x.get('name') for x in bt['custom_audiences']]} · 硬锁 28–65 · Advantage+ 关"
    else:
        raise ValueError(kind)
    print(f"    受众模板 «{t['campaign']['name']}» › «{t['name']}» · geo {out['geo_locations'].get('countries')} · "
          f"locales {out.get('locales')} · {desc}")
    return out


def run(cfg_file, country, opt_template, camps, tag):
    """camps = [(campaign name, budget RM, ad set name, kind, targeting template ad set, [(ad name, source ad, mode), ...])]"""
    s = load_settings(REPO_ROOT / "config" / cfg_file)
    g = graph_client(s)
    acct = s.meta.account_path
    banned = list(s.compliance.banned_creatives or [])
    print("APPLY" if CONFIRM else "DRY-RUN")
    ot = T(g.get_object, opt_template, "name,campaign{id,name},promoted_object,optimization_goal,billing_event,attribution_spec,"
                                       "regional_regulated_categories,regional_regulation_identities")
    po0 = ot["promoted_object"]
    assert str(po0.get("pixel_id")) == PIXEL and (po0.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
        and not po0.get("custom_conversion_id"), po0
    po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
    objective = T(g.get_object, ot["campaign"]["id"], "objective").get("objective") or "OUTCOME_SALES"
    print(f"  优化模板 «{ot['campaign']['name']}» › «{ot['name']}» · opt {ot['optimization_goal']} · 报名转化 {po} · "
          f"objective {objective} · 版位不写")
    existing = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status", "limit": "500"})}
    plans = []
    for cname, rm, aset, kind, tpl, ads in camps:
        print(f"  ▶ «{cname}» · CBO RM{rm}/天 · campaign PAUSED · 已存在 {cname in existing}")
        tg = targeting_for(g, kind, tpl, country)
        ap = []
        for name, aid, mode in ads:
            a = T(g.get_object, aid, "name,effective_status,campaign{name},adset{name},creative{id}")
            cr = T(g.get_object, a["creative"]["id"], "id,name,body,title,object_story_spec,object_story_id,url_tags")
            for n in (name, a["name"]):
                assert not compliance.is_banned(n, banned) and "🚫" not in n, n
            assert a["effective_status"] not in ("DISAPPROVED", "WITH_ISSUES"), (name, a["effective_status"])
            vd = vdata(cr)
            msg, title = vd.get("message") or cr.get("body") or "", vd.get("title") or cr.get("title") or ""
            p = dict(name=name, src=a, cr=cr, mode=mode, msg=msg, title=title)
            if mode == "reuse":
                assert link_of(cr) == LINK, (name, aid, link_of(cr))
                info = f"沿用原素材（链接 {LINK} ✅）"
            else:
                assert vd.get("video_id") and msg and cr.get("url_tags"), (name, aid, cr["id"], "来源素材没有可复制的视频规格")
                oss = {"page_id": (cr.get("object_story_spec") or {}).get("page_id"), "video_data": {
                    "video_id": vd["video_id"], "message": msg, "call_to_action": {"type": "LEARN_MORE", "value": {"link": LINK}}}}
                if title:
                    oss["video_data"]["title"] = title
                if (cr.get("object_story_spec") or {}).get("instagram_user_id"):
                    oss["instagram_user_id"] = cr["object_story_spec"]["instagram_user_id"]
                for k in ("image_hash", "image_url"):
                    if vd.get(k):
                        oss["video_data"][k] = vd[k]
                        break
                p["oss"] = oss
                info = f"新建素材：原链接 {link_of(cr) or '(读不到)'} → {LINK} · video {vd['video_id']} · 标题「{title or '（无）'}」"
            ap.append(p)
            print(f"      › {name}：来源 {a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {aid} · creative {cr['id']} · {info}")
        plans.append(dict(cname=cname, rm=rm, aset=aset, tg=tg, ads=ap))
    if not CONFIRM:
        print(f"BUILD {tag} DONE (dry-run)")
        return
    all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "100"})
    for pl in plans:
        for p in pl["ads"]:
            if p["mode"] == "reuse":
                p["cid"] = p["cr"]["id"]
                continue
            same = [c for c in all_cr if (c.get("name") or "").startswith(p["name"]) and link_of(c) == LINK
                    and vdata(c).get("message") == p["msg"] and (vdata(c).get("title") or "") == p["title"]]
            if same:
                p["cid"] = max(same, key=lambda c: int(c["id"]))["id"]; print(f"  = {p['name']} 已有素材 {p['cid']}"); continue
            p["cid"] = T(g.create_adcreative, acct, name=p["name"], url_tags=p["cr"]["url_tags"], object_story_spec=p["oss"])["id"]
            all_cr.append({"id": p["cid"], "name": p["name"], "object_story_spec": p["oss"]})
            print(f"  + {p['name']} 新素材 {p['cid']}")
            time.sleep(3)
        cname = pl["cname"]
        if cname in existing:
            cid = existing[cname]["id"]; print(f"  = «{cname}» 已存在 {cid}")
        else:
            cid = T(g.create_campaign, acct, name=cname, objective=objective, status="PAUSED", special_ad_categories=[],
                    buying_type="AUCTION", daily_budget=pl["rm"] * 100, bid_strategy="LOWEST_COST_WITHOUT_CAP")["id"]
            time.sleep(4)
        sets = {x["name"]: x["id"] for x in T(g._get_all, cid + "/adsets", {"fields": "name", "limit": "20"})}
        if pl["aset"] in sets:
            sid = sets[pl["aset"]]
        else:
            sid = T(g.create_adset, acct, name=pl["aset"], campaign_id=cid, status="ACTIVE", optimization_goal=ot["optimization_goal"],
                    billing_event=ot["billing_event"], targeting=pl["tg"], promoted_object=po, attribution_spec=ot.get("attribution_spec"),
                    regional_regulated_categories=ot.get("regional_regulated_categories") or [],
                    regional_regulation_identities=ot.get("regional_regulation_identities") or {})["id"]
            time.sleep(4)
        have = {x["name"] for x in T(g._get_all, sid + "/ads", {"fields": "name", "limit": "50"})}
        for p in pl["ads"]:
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
            print(f"      ad set «{x['name']}» {x['id']} · {x['status']} · age {t2.get('age_min')}–{t2.get('age_max')} · age_range "
                  f"{t2.get('age_range')} · Advantage+ {(t2.get('targeting_automation') or {}).get('advantage_audience')} · "
                  f"geo {(t2.get('geo_locations') or {}).get('countries')} · 自订受众 {len(t2.get('custom_audiences') or [])} · 报名转化 {rpo}")
        for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,creative{id},adset{name}", "limit": "50"}):
            px = sorted({q for t in (a.get("tracking_specs") or []) for q in (t.get("fb_pixel") or [])})
            cr = T(g.get_object, (a.get("creative") or {}).get("id"), "object_story_spec")
            print(f"      › {a['adset']['name']} · {a['name']} · ad {a['id']} · {a['status']}/{a['effective_status']} · "
                  f"creative {(a.get('creative') or {}).get('id')} · 链接 {link_of(cr)} · 追踪像素 {px}")
    print(f"BUILD {tag} DONE")
