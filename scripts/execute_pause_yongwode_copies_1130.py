# -*- coding: utf-8 -*-
"""owner 2026-11-30「照建议」— after the 3 SG「用我的方法」ads were rejected (11/29) and deleted (11/30 09:42):
keep the 3 MY copies that are delivering; ad-level PAUSE the 8 dormant copies (ad layer ACTIVE, held only by a paused
campaign / ad set) so no one can switch them on by reopening a campaign. Not 🚫, not added to banned_creatives.
Guards: scans every ad named「用我的方法」in MY 5.0 + SG; the ad-layer-ACTIVE set minus KEEP must equal TARGET exactly; every
target must not be delivering (effective_status != ACTIVE). Any mismatch → nothing is written. CONFIRM=true writes + reads back."""
from __future__ import annotations

import os
import time

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CONFIRM = os.environ.get("CONFIRM", "").lower() in ("1", "true", "yes")
KEEP = {"120251456458520329", "120252152143240329", "120252152144550329"}            # MY, delivering — not touched
TARGET = {"MY": {"120251548162210329", "120251533792600329"},
          "SG": {"120250072527730521", "120250072523590521", "120250072533550521", "120250027168150521",
                 "120249918412340521", "120249526330110521"}}
F = "name,status,effective_status,adset{name,status},campaign{id,name,status}"
line = lambda a: (f"{a['campaign']['name']} › {a['adset']['name']} · {a['name']} · ad {a['id']} — campaign {a['campaign']['status']}"
                  f" / ad set {a['adset']['status']} / ad {a['status']} → {a['effective_status']}")
plan, ok = [], True
for label, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    ads = [a for a in g._get_all(s.meta.account_path + "/ads", {"fields": F, "limit": "500"}) if "用我的方法" in a["name"]]
    on = {a["id"]: a for a in ads if a["status"] == "ACTIVE"}
    print(f"\n## {label}：「用我的方法」共 {len(ads)} 支 · ad 层 ACTIVE {len(on)} 支")
    for aid in sorted(KEEP & set(on)):
        print(f"   留  {line(on[aid])}")
    cand = set(on) - KEEP
    if cand != TARGET[label]:
        ok = False
        print(f"   ⛔ 名单对不上：多出 {sorted(cand - TARGET[label])} · 少了 {sorted(TARGET[label] - cand)}")
    for aid in sorted(cand):
        a = on[aid]
        bad = a["effective_status"] in ("ACTIVE", "DISAPPROVED", "WITH_ISSUES")
        ok &= not bad
        print(f"   {'⛔' if bad else '关'}  {line(a)}")
        plan.append((g, a))
if not ok:
    raise SystemExit("⛔ 守门没过，什么都没写")
print(f"\n守门通过：{len(plan)} 支 ad 层 PAUSED" + ("" if CONFIRM else "（dry-run，未写入）"))
if CONFIRM:
    for g, a in plan:
        g._request("POST", a["id"], data={"status": "PAUSED"}); time.sleep(1)
        b = g.get_object(a["id"], "status,effective_status")
        print(f"   ✅ 回读 ad {a['id']} · {b['status']} → {b['effective_status']}")
print("PAUSE YONGWODE COPIES 1130 DONE" + ("" if CONFIRM else " (dry-run)"))
