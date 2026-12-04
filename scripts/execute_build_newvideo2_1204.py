# -*- coding: utf-8 -*-
"""owner 2026-12-04「新视频 4 支，也帮我上在 MY & SG」+「我建议直接在刚刚的 campaign 里，加 ad set + ad，不要开多一个 campaign」
+「approve，建完 4 支」.

Adds the 4 new videos (Notion Video 71–74, scripts/specs_newvideo_1204b.json) as 4 new ad sets INSIDE the two running
NEW VIDEO 1204 campaigns — no new campaign:
  MY  STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329   → «News | MY 28+ · <label>»
  SG  [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521 → «Broad | SG 28+ · <label>»
Each ad set RM50/day (ABO). Because the campaigns are ACTIVE, every new ad set is created PAUSED (0 spend until the owner
switches it on); ads ACTIVE inside it (Meta reviews them now). Audience / optimisation / attribution / conversion are read
from the campaign's own V6 ad set (owner-approved 1204 build): conversion must be pixel 2602956993413536 COMPLETE_REGISTRATION.
Placements are NOT written (owner rule 11/19: placements only in Ads Manager) → new ad sets get automatic placements; the
owner removes Audience Network / IG Explore before switching them on. page / IG / url_tags are read from the V6 ad's creative.
Monitor: NEW VIDEO override RM80 by campaign-name substring (test_live_*_new_video_on_standard_complete_registration_uses_rm80).
CONFIRM=true writes; otherwise dry-run (no write)."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from adbot import compliance
from adbot.clients.drive import DriveClient
from adbot.clients.notion import NotionClient
from adbot.commands import graph_client
from adbot.notion_captions import fetch_captions
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
LINK = "https://soochenginvesting.com/"
PIXEL = "2602956993413536"
BUDGET = 5000
SPECS = json.load(open(REPO_ROOT / "scripts" / "specs_newvideo_1204b.json", encoding="utf-8"))
ACCOUNTS = (
    ("MY", "config.my5.yaml", "120252236198990329", "120252236199360329", "120252236200070329", "News | MY 28+"),
    ("SG", "config.sg.yaml", "120250930263150521", "120250930264970521", "120250930266810521", "Broad | SG 28+"),
)  # label, config, campaign, template ad set (V6), template ad (V6), ad set name prefix
AUD_KEYS = ("geo_locations", "locales", "flexible_spec", "exclusions", "excluded_custom_audiences", "custom_audiences",
            "age_min", "age_max", "age_range", "genders", "targeting_automation")   # no placement keys on purpose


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
    vd = (cr.get("object_story_spec") or {}).get("video_data") or {}
    return ((vd.get("call_to_action") or {}).get("value") or {}).get("link") or ""


def same_creatives(all_cr, sp):
    return [c for c in all_cr if (c.get("name") or "").startswith(sp["ad_name"]) and link_of(c) == LINK
            and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("message") == sp["caption"]
            and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("title") == sp["headline"]]


def build(lab, cfg, cid, tset, tad, sname, caps_checked):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    acct = s.meta.account_path
    hits = compliance.filter_banned([sp["ad_name"] for sp in SPECS], s.compliance.banned_creatives)
    assert not hits, f"⛔ 禁跑命中: {hits}"
    c = g.get_object(cid, "name,status,effective_status,daily_budget")
    assert "NEW VIDEO" in c["name"] and c["status"] == "ACTIVE" and not c.get("daily_budget"), c
    print(f"\n######## {lab} {acct} · 禁跑闸 ✅ · campaign «{c['name']}» {cid} · {c['status']} / {c['effective_status']} · ABO")
    bs = g.get_object(tset, "name,campaign{id},targeting,promoted_object,optimization_goal,billing_event,bid_strategy,"
                            "attribution_spec,regional_regulated_categories,regional_regulation_identities")
    assert bs["campaign"]["id"] == cid
    po = bs["promoted_object"]
    assert str(po.get("pixel_id")) == PIXEL and (po.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
        and not po.get("custom_conversion_id"), po
    tt = bs["targeting"]
    target = {k: tt[k] for k in AUD_KEYS if k in tt}
    if lab == "MY":
        assert target.get("age_min") == 28 and target.get("flexible_spec"), target.get("age_min")
    else:
        assert target.get("age_range") == [28, 65], target.get("age_range")
    ints = [i.get("name") for f in target.get("flexible_spec") or [] for k in ("interests", "behaviors") for i in (f.get(k) or [])]
    print(f"  模板 ad set «{bs['name']}» {tset} · opt {bs['optimization_goal']} · 报名转化 {po}\n"
          f"  受众（照 V6）: geo {target['geo_locations'].get('countries')} · locales {target.get('locales')} · 年龄 "
          f"{target.get('age_min')}–{target.get('age_max')} · age_range {target.get('age_range')} · Advantage+ "
          f"{(target.get('targeting_automation') or {}).get('advantage_audience')} · 兴趣 {len(ints)} · 版位不写（自动，开之前由 owner 改）")
    ra = g.get_object(tad, "name,adset{id},creative{object_story_spec,url_tags}")
    assert ra["adset"]["id"] == tset
    oss0 = ra["creative"]["object_story_spec"]
    page, ig, url_tags = oss0["page_id"], oss0.get("instagram_user_id"), ra["creative"].get("url_tags")
    assert link_of(ra["creative"]) == LINK, link_of(ra["creative"])
    print(f"  参考素材 ad «{ra['name']}» {tad} · page {page} · ig {ig} · url_tags {url_tags} · 链接 {LINK}")
    have = {x["name"]: x for x in T(g._get_all, cid + "/adsets", {"fields": "name,status", "limit": "100"})}
    all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "500"})
    for sp in SPECS:
        an = f"{sname} · {sp['label']}"
        ex = same_creatives(all_cr, sp)
        print(f"    › «{an}» RM{BUDGET // 100}/天 · PAUSED · ad «{sp['ad_name']}» · 标题 {sp['headline']} · 文案 {len(sp['caption'])} 字 · "
              f"{'已存在 ' + have[an]['id'] if an in have else '新建'} · 素材 {'沿用 ' + max(ex, key=lambda x: int(x['id']))['id'] if ex else '新上传'}")
    print(f"  合计 4 个 ad set × RM{BUDGET // 100} = RM{4 * BUDGET // 100}/天（ad set 开了才花）")
    if not CONFIRM:
        return

    d = DriveClient(s.secrets.google_sa_json)
    cr = {}
    for sp in SPECS:
        ex = same_creatives(all_cr, sp)
        if ex:
            cr[sp["n"]] = max(ex, key=lambda x: int(x["id"]))["id"]; print(f"  = {sp['label']} 已有素材 {cr[sp['n']]}"); continue
        local = str(d.download_file(sp["drive_build"], Path(f"/tmp/nv2_{lab}_{sp['n']}.mp4")))
        vid = T(g.upload_video, acct, local, sp["ad_name"])
        vs = ""
        for _ in range(30):
            vs = ((g.get_object(vid, "status").get("status") or {}).get("video_status") or "").lower()
            if vs == "ready":
                break
            time.sleep(10)
        print(f"    {sp['label']} video {vid} 处理状态 {vs}")
        thumb = g.get_video_thumbnail(vid)
        vd = {"video_id": vid, "message": sp["caption"], "title": sp["headline"],
              "call_to_action": {"type": "LEARN_MORE", "value": {"link": LINK}}}
        if thumb:
            vd["image_url"] = thumb
        oss = {"page_id": page, "video_data": vd}
        if ig:
            oss["instagram_user_id"] = ig
        cr[sp["n"]] = T(g.create_adcreative, acct, name=sp["ad_name"], url_tags=url_tags, object_story_spec=oss)["id"]
        print(f"  ✅ {sp['label']} video {vid} · creative {cr[sp['n']]}")
        Path(local).unlink(missing_ok=True)
        time.sleep(5)
    for sp in SPECS:
        an = f"{sname} · {sp['label']}"
        if an in have:
            print(f"  = {an} 已存在 adset {have[an]['id']}"); continue
        a = T(g.create_adset, acct, name=an, campaign_id=cid, status="PAUSED", daily_budget=BUDGET,
              bid_strategy=bs.get("bid_strategy") or "LOWEST_COST_WITHOUT_CAP", optimization_goal=bs["optimization_goal"],
              billing_event=bs["billing_event"], targeting=target, promoted_object={"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"},
              attribution_spec=bs.get("attribution_spec"),
              regional_regulated_categories=bs.get("regional_regulated_categories") or [],
              regional_regulation_identities=bs.get("regional_regulation_identities") or {})["id"]
        time.sleep(5)
        ad = T(g.create_ad, acct, name=sp["ad_name"], adset_id=a, creative={"creative_id": cr[sp["n"]]}, status="ACTIVE")["id"]
        time.sleep(5)
        print(f"  ✅ {an} · adset {a} · ad {ad}")
    time.sleep(10)
    c = g.get_object(cid, "name,status,effective_status")
    print(f"\n回读 campaign «{c['name']}» {cid} → {c['status']} / {c['effective_status']}")
    new_names = {f"{sname} · {sp['label']}" for sp in SPECS}
    for x in T(g._get_all, cid + "/adsets", {"fields": "name,status,daily_budget,targeting,promoted_object", "limit": "100"}):
        if x["name"] not in new_names:
            continue
        rpo, t2 = x["promoted_object"], x["targeting"]
        assert x["status"] == "PAUSED", x
        assert str(rpo.get("pixel_id")) == PIXEL and (rpo.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
            and not rpo.get("custom_conversion_id"), rpo
        print(f"  ad set «{x['name']}» {x['id']} · {x['status']} · RM{int(x['daily_budget']) // 100} · 年龄 {t2.get('age_min')}–{t2.get('age_max')} "
              f"{t2.get('age_range') or ''} · Advantage+ {(t2.get('targeting_automation') or {}).get('advantage_audience')} · 报名转化 {rpo}")
    for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,adset{name}", "limit": "100"}):
        if a["adset"]["name"] not in new_names:
            continue
        px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
        print(f"  {a['adset']['name']} · {a['name']} · ad {a['id']} → {a['status']} / 实际 {a['effective_status']} · 追踪像素 {px}")


def main() -> None:
    s = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
    caps = fetch_captions(NotionClient(s.secrets.notion_token), s.notion.database_id)
    for sp in SPECS:
        c = caps.get(f"video_{sp['n']}")
        assert c and c["caption"] == sp["caption"] and c["headline"] == sp["headline"] and c["name"] == sp["title"], \
            f"Notion video_{sp['n']} ≠ spec"
    print(f"NEW VIDEO 2 · 4 支加进 1204 — {'APPLY' if CONFIRM else 'DRY-RUN'} · Notion Video 71–74 文案/标题 = 审批版 ✅")
    for sp in SPECS:
        print(f"  {sp['label']} «{sp['ad_name']}» ← {sp['file']} (build copy {sp['drive_build']})")
    for acc in ACCOUNTS:
        build(*acc, True)
    print("\nBUILD NEW VIDEO 2 1204 DONE" + ("" if CONFIRM else " (dry-run)"))


if __name__ == "__main__":
    main()
