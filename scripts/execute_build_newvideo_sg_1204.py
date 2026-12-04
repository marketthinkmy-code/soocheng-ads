# -*- coding: utf-8 -*-
"""owner 2026-12-04「我发现 live 那个，你建错了，建错 pixel 了。我要你重新建一个…你看我原本的」+「我要 Website completed registration」
+「MY SG 的全部都要重新建。关掉旧的，你昨天建的。」

SG rebuild of (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 with the owner's ORIGINAL SG conversion setup:
the 1203 build optimized pixel 1338380974889410 + custom conversion «LIVE REGISTER (SG) · thank-you» (1030018549410749);
the owner's original SG campaign [SG] STOCKBLOOM | ANDRO POOL 30+ | 0922 › Broad Pool SG 30+ (120249526321800521) optimizes
pixel 2602956993413536 «STOCK BLOOM X MTC» standard event COMPLETE_REGISTRATION (= «Website completed registrations») and its ads
track that pixel (report_original_setup_sg_1204.py). This build copies that promoted_object.

SG only, ONE new campaign, ABO, PAUSED (owner switches it on himself; closing the 1203 campaign is a separate script):
  (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204
  9 ad sets «Broad | SG 28+ · <label>» × RM50/day — audience = the 1203 build (SG, locales, Advantage+ on, suggested 28–65;
  read back 12/04: the owner's 12/03 11:08 edits left these audience fields as built), same videos / copy / headline / link;
  the 1203 SG creatives are reused (same name + copy + headline + link). Placements NOT written (owner sets them in Ads Manager).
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
LINK = "https://soochenginvesting.com/"                              # owner 12/02 22:4x (http → https, same page)
OLD_LINK = "https://soochenginvesting.com/webinarkit-register-wed"     # ref ad's link (only url_tags / page / IG are reused)
SPECS = json.load(open(REPO_ROOT / "scripts" / "specs_newvideo_1203.json", encoding="utf-8"))
CFG = "config.sg.yaml"
CNAME = "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204"
OLD_CNAME = "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203"
ORIG_SET = "120249526321800521"   # owner original [SG] STOCKBLOOM | ANDRO POOL 30+ | 0922 › Broad Pool SG 30+
PIXEL = "2602956993413536"         # «STOCK BLOOM X MTC»
SNAME = "Broad | SG 28+"
BROAD_SET = "120250144811110521"   # SG BROAD SG | 1-1-5 | 1030 › Broad | SG 28+ (targeting / conversion template)
REF_AD = "120250144813480521"      # SG BROAD SG › Broad | SG 28+ · 年纪大 (url_tags / page / IG)
BUDGET = 5000                      # RM50 / ad set / day (ABO)


def T(fn, *a, **k):
    """Retry a Graph call through Meta's per-account throttle."""
    for i in range(10):
        try:
            return fn(*a, **k)
        except Exception as e:                                           # noqa: BLE001
            m = str(e).lower()
            if "try again later" in m and i < 5:   # run 46905764702: creative on a just-uploaded video → transient 400
                print(f"      … Meta「try again later」，等 60s 再试（{i + 1}/5）"); time.sleep(60); continue
            if "throttled" not in m and "too many calls" not in m and "request limit" not in m:
                raise
            print(f"      … Meta 限流，等 120s 再试（{i + 1}/10）"); time.sleep(120)
    raise RuntimeError("still throttled after 10 tries")


def link_of(cr: dict) -> str:
    vd = (cr.get("object_story_spec") or {}).get("video_data") or {}
    return ((vd.get("call_to_action") or {}).get("value") or {}).get("link") or ""


def main() -> None:
    s = load_settings(REPO_ROOT / "config" / CFG)
    # ── copy: Notion live == approved spec ──
    caps = fetch_captions(NotionClient(s.secrets.notion_token), s.notion.database_id)
    for sp in SPECS:
        c = caps.get(f"video_{sp['n']}")
        assert c and c["caption"] == sp["caption"] and c["headline"] == sp["headline"] and c["name"] == sp["title"], \
            f"Notion video_{sp['n']} ≠ spec"
    print(f"NEW VIDEO SG rebuild 1204（原本的像素）— {'APPLY' if CONFIRM else 'DRY-RUN'} · Notion Video 62–70 文案/标题 = 审批版 ✅")
    for sp in SPECS:
        print(f"  {sp['label']:>3} «{sp['ad_name']}» ← {sp['file']} (build copy {sp['drive_build']}) · 标题 {sp['headline']} · 文案 {len(sp['caption'])} 字")

    g = graph_client(s)
    acct = s.meta.account_path
    hits = compliance.filter_banned([sp["ad_name"] for sp in SPECS], s.compliance.banned_creatives)
    assert not hits, f"⛔ 禁跑命中: {hits}"
    print(f"\n{acct} · 禁跑闸 ✅（9 个 ad 名字都不在 banned_creatives）")
    ref_ad = g.get_object(REF_AD, "name,creative{id,url_tags,object_story_spec}")
    rc = ref_ad["creative"]
    assert link_of(rc) == OLD_LINK, f"ref creative links to {link_of(rc)}"
    url_tags, page, ig = rc.get("url_tags"), rc["object_story_spec"]["page_id"], rc["object_story_spec"].get("instagram_user_id")
    print(f"  参考素材 ad {REF_AD} «{ref_ad['name']}»（旧链接 {OLD_LINK}）· 只取 page {page} · ig {ig} · url_tags {url_tags}\n  新广告链接 → {LINK}")
    bs = g.get_object(BROAD_SET, "name,targeting,promoted_object,optimization_goal,billing_event,attribution_spec,"
                                 "regional_regulated_categories,regional_regulation_identities")
    print(f"  模板 «{bs['name']}» {BROAD_SET} · 只取受众 / 优化 / 归因 · opt {bs['optimization_goal']} · regional {bs.get('regional_regulated_categories')}")
    orig = g.get_object(ORIG_SET, "name,campaign{name},promoted_object,optimization_goal,billing_event")
    opo = orig["promoted_object"]
    print(f"  原本的设定 «{orig['campaign']['name']}» › «{orig['name']}» {ORIG_SET} · opt {orig['optimization_goal']} · 报名转化 {opo}")
    assert str(opo.get("pixel_id")) == PIXEL and (opo.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
        and not opo.get("custom_conversion_id"), opo
    assert orig["optimization_goal"] == bs["optimization_goal"] and orig["billing_event"] == bs["billing_event"]
    po = {"pixel_id": PIXEL, "custom_event_type": "COMPLETE_REGISTRATION"}
    print(f"  新 ad set 用的报名转化 → {po}（= Website completed registrations，跟原本的一样；不用 1338380974889410 / 自订转化）")
    bt = bs["targeting"]
    base = {k: bt[k] for k in ("geo_locations", "locales") if k in bt}
    target = dict(base, age_min=bt.get("age_min", 25), age_max=65, age_range=[28, 65], targeting_automation={"advantage_audience": 1})
    print(f"  受众: Broad · geo {base['geo_locations'].get('countries')} · locales {base.get('locales')} · Advantage+ 开 · 建议 28–65 · 版位不写（自动）")

    camps = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status,effective_status", "limit": "500"})}
    assert OLD_CNAME in camps, "1203 campaign not found"
    print(f"\n  旧的 «{OLD_CNAME}» {camps[OLD_CNAME]['id']} · {camps[OLD_CNAME]['status']} — 这支脚本不动它")
    print(f"  ▶ «{CNAME}» ABO · PAUSED · 已存在 {CNAME in camps}")
    for sp in SPECS:
        print(f"      › «{SNAME} · {sp['label']}» RM{BUDGET // 100}/天 · ad «{sp['ad_name']}»")
    print(f"  合计 9 个 ad set × RM{BUDGET // 100} = RM{9 * BUDGET // 100}/天（campaign 开了才花）")
    all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "500"})
    for sp in SPECS:
        same = [c for c in all_cr if (c.get("name") or "").startswith(sp["ad_name"]) and link_of(c) == LINK
                and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("message") == sp["caption"]
                and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("title") == sp["headline"]]
        print(f"  素材 {sp['label']}: " + (f"沿用 1203 的 {max(same, key=lambda c: int(c['id']))['id']}（文案/标题/链接一致）" if same else "没有可沿用的 → 会重新上传"))
    if not CONFIRM:
        print("\nBUILD SG 1204 DONE (dry-run)")
        return

    # ── videos + creatives ──
    d = DriveClient(s.secrets.google_sa_json)
    cr = {}
    for sp in SPECS:
        # Meta suffixes API-created creative names with « YYYY-MM-DD-<hash>» (runs 46905764702 / 46906776998) → match by
        # name prefix + byte-identical copy / headline / link; newest (largest id) wins
        same = [c for c in all_cr if (c.get("name") or "").startswith(sp["ad_name"]) and link_of(c) == LINK
                and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("message") == sp["caption"]
                and ((c.get("object_story_spec") or {}).get("video_data") or {}).get("title") == sp["headline"]]
        if same:
            ex = max(same, key=lambda c: int(c["id"]))
            cr[sp["n"]] = ex["id"]; print(f"  = {sp['label']} 已有素材 {ex['id']}（文案/标题/链接与审批版一致；同名共 {len(same)} 个）"); continue
        local = str(d.download_file(sp["drive_build"], Path(f"/tmp/nv1204_{sp['n']}.mp4")))
        vid = T(g.upload_video, acct, local, sp["ad_name"])
        for _ in range(30):                       # wait for Meta to finish processing the upload (max ~5 min)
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

    # ── campaign / ad sets / ads ──
    if CNAME in camps:
        cid = camps[CNAME]["id"]; print(f"  = «{CNAME}» 已存在 {cid}")
    else:
        cid = T(g.create_campaign, acct, name=CNAME, objective="OUTCOME_SALES", status="PAUSED", special_ad_categories=[],
                buying_type="AUCTION", is_adset_budget_sharing_enabled=False)["id"]
        time.sleep(5)
    have = {x["name"]: x["id"] for x in T(g._get_all, cid + "/adsets", {"fields": "name", "limit": "50"})}
    for sp in SPECS:
        an = f"{SNAME} · {sp['label']}"
        if an in have:
            print(f"  = {an} 已存在 adset {have[an]}"); continue
        a = T(g.create_adset, acct, name=an, campaign_id=cid, status="ACTIVE", daily_budget=BUDGET,
              bid_strategy="LOWEST_COST_WITHOUT_CAP", optimization_goal=bs["optimization_goal"],
              billing_event=bs["billing_event"], targeting=target, promoted_object=po,
              attribution_spec=bs.get("attribution_spec"),
              regional_regulated_categories=bs.get("regional_regulated_categories") or [],
              regional_regulation_identities=bs.get("regional_regulation_identities") or {})["id"]
        time.sleep(5)
        rpo = g.get_object(a, "promoted_object")["promoted_object"]
        assert str(rpo.get("pixel_id")) == PIXEL and (rpo.get("custom_event_type") or "").upper() == "COMPLETE_REGISTRATION" \
            and not rpo.get("custom_conversion_id"), rpo
        ad = T(g.create_ad, acct, name=sp["ad_name"], adset_id=a, creative={"creative_id": cr[sp["n"]]}, status="ACTIVE")["id"]
        time.sleep(5)
        print(f"  ✅ {an} · adset {a} · ad {ad} «{sp['ad_name']}»")

    # ── read back ──
    time.sleep(10)
    c = g.get_object(cid, "name,status,effective_status")
    print(f"\n回读 campaign «{c['name']}» {cid} → {c['status']} / 实际 {c['effective_status']}")
    assert c["status"] == "PAUSED", "campaign must stay PAUSED"
    for x in T(g._get_all, cid + "/adsets", {"fields": "name,targeting,promoted_object", "limit": "50"}):
        tt = x["targeting"]
        print(f"  ad set «{x['name']}» {x['id']} · 建议年龄 {tt.get('age_range')} · Advantage+ "
              f"{(tt.get('targeting_automation') or {}).get('advantage_audience')} · 报名转化 {x['promoted_object']}")
    for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,tracking_specs,adset{name,daily_budget,status}", "limit": "50"}):
        px = sorted({p for t in (a.get("tracking_specs") or []) for p in (t.get("fb_pixel") or [])})
        print(f"  {a['adset']['name']} RM{int(a['adset']['daily_budget']) // 100} · {a['name']} · ad {a['id']} → ad {a['status']} / 实际 {a['effective_status']} · 追踪像素 {px}")
    print("\nBUILD SG 1204 DONE")


if __name__ == "__main__":
    main()
