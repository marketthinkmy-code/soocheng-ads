# -*- coding: utf-8 -*-
"""owner 2026-11-29 11:5x「周一 00:00 开，你开。」→ Monday 11/30 00:00 MYT open the two MY CBOs built 11/29 (campaign layer only):
  · (Webinarkit) STOCKBLOOM | CBO · BO | 1-1-3 | 1130   · campaign 120252152142080329 (CBO RM100)
  · (Webinarkit) STOCKBLOOM | CBO · NEWS | 1-1-3 | 1130 · campaign 120252152143790329 (CBO RM100)
Ad sets / ads were built ACTIVE; anything found PAUSED at run time was closed by someone → reported, never re-opened.
Logic + safety gates (Webinarkit prefix, banned / 🚫 / DISAPPROVED, spend cap, not-before time, read-back of every ad): open_tests_lib_1121.py.
Also prints each ad set's placements (read-only; placements are owner's to change in Ads Manager)."""
import datetime as dt

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings
from open_tests_lib_1121 import open_campaigns

s = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
g = graph_client(s)
for sid in ("120252152142560329", "120252152143900329"):
    x = g.get_object(sid, "name,targeting")
    t = x.get("targeting") or {}
    pp = t.get("publisher_platforms")
    print(f"版位 «{x['name']}» · adset {sid}: " + (", ".join(pp) if pp else "自动版位（未指定 → 含 Audience Network / IG Explore）")
          + (f" · IG {t.get('instagram_positions')}" if t.get("instagram_positions") else ""))

open_campaigns([("config.my5.yaml", "120252152142080329", "CBO · BO | 1-1-3 | 1130"),
                ("config.my5.yaml", "120252152143790329", "CBO · NEWS | 1-1-3 | 1130")],
               dt.datetime(2026, 11, 30, 0, 0), "MON 1130")
