# -*- coding: utf-8 -*-
"""owner 2026-12-16 ~19:4x「照建议分三批（推荐）」— staged opening of the 11 (Webinarkit) campaigns built 12/16 (wk_mirror_lib_1217).
Batch ② Sat 12/19 00:00 MYT · batch ③ Mon 12/21 00:00 MYT (see execute_open_wk_batch_1219.py / _1221.py).
Per target campaign:
  • name must start "(Webinarkit)", account must match, campaign currently PAUSED or ACTIVE (never DELETED/ARCHIVED);
  • KEEP = None → every ad set under it is opened as it is (ad set / ad layers untouched; they were built ACTIVE);
    KEEP = [labels] (the two 1-13-1 ABO campaigns) → ad sets whose name ends with " · <label>" stay/turn ACTIVE,
    every other ad set is PAUSED first, so only those labels deliver;
  • placements: every ad set that will deliver must have explicit targeting.publisher_platforms WITHOUT audience_network
    (unset = automatic = includes AN) — otherwise the whole campaign is refused and reported (owner removes AN in Ads Manager);
  • no deliverable ad (ad ACTIVE in an ad set that will be ACTIVE) may be banned / 🚫 / DISAPPROVED / WITH_ISSUES — else refused;
  • budgets are not changed (CBO RM100 / ABO RM50 as built).
Refuses writes before NOT_BEFORE. Reads back every deliverable ad's 3 layers + effective_status. CONFIRM=true writes; else dry-run."""
from __future__ import annotations

import datetime as dt
import os
import time

from adbot import compliance
from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
BAD_EFF = ("DISAPPROVED", "WITH_ISSUES")


def _pp(adset) -> str | None:
    """None = OK; else the reason this ad set's placements block opening."""
    t = adset.get("targeting") or {}
    pp = t.get("publisher_platforms")
    if not pp:
        return "未指定版位 = 自动版位（含 Audience Network）"
    if "audience_network" in pp:
        return f"版位含 Audience Network（{'+'.join(pp)}）"
    return None


def run(title: str, not_before: dt.datetime, targets: dict) -> None:
    now = dt.datetime.utcnow() + dt.timedelta(hours=8)
    print(f"现在 {now:%m-%d %H:%M} MYT · {'APPLY' if CONFIRM else 'DRY-RUN'} · {title}")
    if CONFIRM:
        assert now >= not_before, f"scheduled for {not_before:%m-%d %H:%M} MYT — refusing earlier"
    work, refused, add_budget = [], [], 0
    for cfg, camps in targets.items():
        s = load_settings(REPO_ROOT / "config" / cfg)
        g = graph_client(s)
        acct = s.meta.ad_account_id if hasattr(s, "meta") else None
        bad = lambda a: (compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"]
                         or a["effective_status"] in BAD_EFF)
        for cid, keep in camps:
            c = g.get_object(cid, "name,status,effective_status,daily_budget,account_id")
            assert c["name"].lower().startswith("(webinarkit)"), (cid, c["name"])
            assert c["status"] in ("PAUSED", "ACTIVE"), (cid, c["status"])
            if acct:
                assert str(acct).replace("act_", "") == str(c["account_id"]), (cid, acct, c["account_id"])
            cb = int(c.get("daily_budget") or 0)
            sets = g._get_all(cid + "/adsets", {"fields": "name,status,effective_status,daily_budget,targeting", "limit": "50"})
            ads = g._get_all(cid + "/ads", {"fields": "name,status,effective_status,adset{id}", "limit": "200"})
            print(f"\n■ {c['name']} · campaign {cid} · {c['status']} · " + (f"CBO RM{cb // 100}" if cb else "ABO"))
            on_sets, off_sets, problems = [], [], []
            if keep is not None:
                found = {lab: [x for x in sets if x["name"].endswith(" · " + lab)] for lab in keep}
                for lab, xs in found.items():
                    if len(xs) != 1:
                        problems.append(f"找不到唯一的 ad set「· {lab}」（找到 {len(xs)} 个）")
                chosen = {x["id"] for xs in found.values() for x in xs}
            else:
                chosen = {x["id"] for x in sets if x["status"] == "ACTIVE"}
            for x in sorted(sets, key=lambda x: x["name"]):
                if x["id"] in chosen:
                    on_sets.append(x)
                elif x["status"] == "ACTIVE":
                    off_sets.append(x)
            set_ids = {x["id"] for x in on_sets}
            deliver = [a for a in ads if a["status"] == "ACTIVE" and a["adset"]["id"] in set_ids]
            for x in on_sets:
                ab = int(x.get("daily_budget") or 0)
                n = sum(1 for a in deliver if a["adset"]["id"] == x["id"])
                why = _pp(x)
                print(f"   开 ad set «{x['name']}» {x['id']} · {x['status']}" + (f" · RM{ab // 100}" if ab else "")
                      + f" · {n} 支 ad · 版位 {'✅ 无 AN（' + '+'.join(x['targeting']['publisher_platforms']) + '）' if not why else '⛔ ' + why}")
                if why:
                    problems.append(f"ad set «{x['name']}» {x['id']}：{why}")
                if n == 0:
                    problems.append(f"ad set «{x['name']}» {x['id']}：没有可投放的 ad")
            for x in off_sets:
                print(f"   先关 ad set «{x['name']}» {x['id']}（不在这批）")
            for a in deliver:
                if bad(a):
                    problems.append(f"禁跑 / 被拒 ad 会上线：{a['name']} · ad {a['id']} · {a['effective_status']}")
            if problems:
                for p in problems:
                    print(f"   ⛔ {p}")
                print("   ⛔ 这个 campaign 不开")
                refused.append((c["name"], cid, problems))
                continue
            budget = cb if cb else sum(int(x.get("daily_budget") or 0) for x in on_sets)
            if c["status"] != "ACTIVE":
                add_budget += budget
            print(f"   → {len(deliver)} 支 ad 会投放 · 每天 RM{budget // 100}")
            work.append((g, cid, c, on_sets, off_sets, deliver))
    print(f"\n合计开 {len(work)} 个 campaign · {sum(len(w[5]) for w in work)} 支 ad · 每天多 RM{add_budget // 100}"
          + (f" · ⛔ 拒开 {len(refused)} 个" if refused else ""))
    if CONFIRM:
        for g, cid, c, on_sets, off_sets, deliver in work:
            for x in off_sets:
                g.update_status(x["id"], "PAUSED")
            for x in on_sets:
                if x["status"] != "ACTIVE":
                    g.update_status(x["id"], "ACTIVE")
            if c["status"] != "ACTIVE":
                g.update_status(cid, "ACTIVE")
            time.sleep(2)
        for g, cid, c, on_sets, off_sets, deliver in work:
            c2 = g.get_object(cid, "name,status,effective_status,daily_budget")
            print(f"\n{'✅' if c2['status'] == 'ACTIVE' else '⚠️'} 回读 {c2['name']} · campaign {cid} → {c2['status']} / 实际 {c2['effective_status']}")
            for x in off_sets:
                x2 = g.get_object(x["id"], "name,status")
                print(f"   {'✅' if x2['status'] == 'PAUSED' else '⚠️'} ad set «{x2['name']}» {x['id']} → {x2['status']}")
            rows = []
            for _ in range(10):
                time.sleep(6)
                rows = [g.get_object(a["id"], "name,status,effective_status,adset{name,status},campaign{status}") for a in deliver]
                if all(r["effective_status"] == "ACTIVE" for r in rows):
                    break
            for r in rows:
                ok = (r["campaign"]["status"], r["adset"]["status"], r["status"]) == ("ACTIVE",) * 3
                print(f"   {'✅' if ok and r['effective_status'] == 'ACTIVE' else '⚠️'} {r['adset']['name']} · {r['name']} · ad {r['id']}"
                      f" — campaign {r['campaign']['status']} / ad set {r['adset']['status']} / ad {r['status']} → 实际 {r['effective_status']}")
    for name, cid, ps in refused:
        print(f"\n⛔ 没开：{name} · campaign {cid} — " + "；".join(ps))
    print(f"\n{title} DONE" + ("" if CONFIRM else " (dry-run)"))
