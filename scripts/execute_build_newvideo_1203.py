# -*- coding: utf-8 -*-
"""owner 2026-12-02「我这里有了新的视频剪好了」→「全部 9 支」→「你先建在 SG 试试看 能不能降低 CPL，但是建之前，先 propose 给我建构」
→ 结构「只建 Broad」→ 文案「approve」(owner「我不要你 文案按合规写」+「我要你全部都建，不要理什么禁用内容」= owner 本人例外).

SG only, ONE campaign, ABO, PAUSED:
  (Webinarkit) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203
  9 ad sets «Broad | SG 28+ · <label>» × RM50/day, each 1 video ad «Video：<descriptor>».
Ad sets / ads are created ACTIVE under the PAUSED campaign (same as the 11/10 NEW VIDEO build: they go through review,
nothing spends until the owner switches the campaign on in Ads Manager). Placements are NOT written (owner sets them in
Ads Manager; API = automatic placements).
Copy + headline are read LIVE from Notion (Video 62–70) and must equal scripts/specs_newvideo_1203.json; videos come from the
SA-readable 「DEC build · …」 Drive copies whose file ↔ script pairing was verified frame-by-frame (report_video_frames_1202.py).
Broad: Advantage+ on, age_range [28,65], geo + locales copied from SG BROAD SG 1030 › Broad | SG 28+ (120250144811110521).
owner 22:4x「先暂停，全部换去 http://soochenginvesting.com/ 下一场换老师直播」→ 范围「只有 9 支新视频」: link https://soochenginvesting.com/
(→ 12/9 live register page; form redirectUrl https://soochenginvesting.com/thank-you). Conversion = a NEW SG custom conversion
«LIVE REGISTER (SG) · thank-you» on pixel 1338380974889410 (same pixel + PageView-URL rule shape as «WED WEBINARKIT REGISTER (SG)»
1614065190214320), created only on CONFIRM if missing; the rest of promoted_object is copied from the template ad set.
Campaign name drops «(Webinarkit)» (not a Webinarkit funnel). url_tags / page / IG from SG ad 120250144813480521.
Ban gate on the ad names. Idempotent by name. CONFIRM=true writes; otherwise dry-run (no download, no write)."""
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
CONV_NAME = "LIVE REGISTER (SG) · thank-you"
CONV_PIXEL = "1338380974889410"                                     # pixel of the current WED WEBINARKIT REGISTER (SG) conversion
CONV_RULE = {"and": [{"event": {"eq": "PageView"}}, {"or": [{"URL": {"i_contains": "https://soochenginvesting.com/thank-you"}}]}]}
SPECS = json.load(open(REPO_ROOT / "scripts" / "specs_newvideo_1203.json", encoding="utf-8"))
CFG = "config.sg.yaml"
CNAME = "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203"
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
    print(f"NEW VIDEO SG build 1203 — {'APPLY' if CONFIRM else 'DRY-RUN'} · Notion Video 62–70 文案/标题 = 审批版 ✅")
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
    po = bs["promoted_object"]
    cc = g.get_object(po["custom_conversion_id"], "name,rule,is_archived")
    assert "webinarkit" in (cc.get("name") or "").lower() and "webinarkit-thankyou" in (cc.get("rule") or "") and not cc.get("is_archived")
    print(f"  模板转化: «{bs['name']}» {BROAD_SET} → promoted_object {po} «{cc['name']}» · opt {bs['optimization_goal']} · "
          f"regional {bs.get('regional_regulated_categories')}")
    convs = {c.get("name"): c for c in T(g._get_all, acct + "/customconversions", {"fields": "id,name,rule,is_archived,pixel{id}", "limit": "200"})}
    conv = convs.get(CONV_NAME)
    print(f"  新转化 «{CONV_NAME}»: pixel {CONV_PIXEL} · PageView · URL 含 https://soochenginvesting.com/thank-you · "
          + (f"已存在 {conv['id']}" if conv else ("会新建" if not CONFIRM else "新建中")))
    if CONFIRM and not conv:
        conv = {"id": T(g._request, "POST", acct + "/customconversions",
                        data={"name": CONV_NAME, "rule": json.dumps(CONV_RULE), "event_source_id": CONV_PIXEL,
                              "custom_event_type": "OTHER"})["id"]}
        r = g.get_object(conv["id"], "name,rule,pixel{id},is_archived")
        print(f"  ✅ 新转化 {conv['id']} «{r['name']}» pixel {(r.get('pixel') or {}).get('id')} · rule {r['rule']}")
    # fresh promoted_object — the template's carries pixel_rule = the OLD webinarkit-thankyou rule (dry-run 12/02 23:1x), never copy it
    # run 46906776998: {pixel_id, OTHER, custom_conversion_id} alone → «invalid combination of parameters». The template
    # (made in Ads Manager) carries pixel_rule too → mirror that shape with the NEW conversion's rule as Meta stores it.
    rule = g.get_object(conv["id"], "rule")["rule"] if conv else json.dumps(CONV_RULE)
    po = {"pixel_id": CONV_PIXEL, "custom_event_type": "OTHER", "pixel_rule": rule,
          "custom_conversion_id": conv["id"] if conv else "<新转化 id>"}
    assert "thank-you" in rule and "webinarkit" not in rule.lower(), rule
    print(f"  ad set 用的 promoted_object → {po}")
    bt = bs["targeting"]
    base = {k: bt[k] for k in ("geo_locations", "locales") if k in bt}
    target = dict(base, age_min=bt.get("age_min", 25), age_max=65, age_range=[28, 65], targeting_automation={"advantage_audience": 1})
    print(f"  受众: Broad · geo {base['geo_locations'].get('countries')} · locales {base.get('locales')} · Advantage+ 开 · 建议 28–65 · 版位不写（自动）")

    camps = {c["name"]: c for c in T(g._get_all, acct + "/campaigns", {"fields": "name,status,effective_status", "limit": "500"})}
    print(f"\n  ▶ «{CNAME}» ABO · PAUSED · 已存在 {CNAME in camps}")
    for sp in SPECS:
        print(f"      › «{SNAME} · {sp['label']}» RM{BUDGET // 100}/天 · ad «{sp['ad_name']}»")
    print(f"  合计 9 个 ad set × RM{BUDGET // 100} = RM{9 * BUDGET // 100}/天（campaign 开了才花）")
    if not CONFIRM:
        print("\nBUILD 1203 DONE (dry-run)")
        return

    # ── videos + creatives ──
    d = DriveClient(s.secrets.google_sa_json)
    all_cr = T(g._get_all, acct + "/adcreatives", {"fields": "id,name,object_story_spec", "limit": "500"})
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
        local = str(d.download_file(sp["drive_build"], Path(f"/tmp/nv1203_{sp['n']}.mp4")))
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
        assert str(rpo.get("custom_conversion_id")) == str(conv["id"]) and "webinarkit" not in json.dumps(rpo).lower(), rpo
        ad = T(g.create_ad, acct, name=sp["ad_name"], adset_id=a, creative={"creative_id": cr[sp["n"]]}, status="ACTIVE")["id"]
        time.sleep(5)
        print(f"  ✅ {an} · adset {a} · ad {ad} «{sp['ad_name']}»")

    # ── read back ──
    time.sleep(10)
    c = g.get_object(cid, "name,status,effective_status")
    print(f"\n回读 campaign «{c['name']}» {cid} → {c['status']} / 实际 {c['effective_status']}")
    assert c["status"] == "PAUSED", "campaign must stay PAUSED"
    for a in T(g._get_all, cid + "/ads", {"fields": "name,status,effective_status,adset{name,daily_budget,status}", "limit": "50"}):
        print(f"  {a['adset']['name']} RM{int(a['adset']['daily_budget']) // 100} · {a['name']} · ad {a['id']} → ad {a['status']} / 实际 {a['effective_status']}")
    print("\nBUILD 1203 DONE")


if __name__ == "__main__":
    main()
