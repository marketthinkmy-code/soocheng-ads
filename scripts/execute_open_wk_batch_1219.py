# -*- coding: utf-8 -*-
"""owner 2026-12-16「照建议分三批（推荐）」· batch ② — Sat 12/19 00:00 MYT: open the two (Webinarkit) Broad 1-1-4 CBOs (RM100 each):
  MY (Webinarkit) STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1217 · 120252439495280329
  SG (Webinarkit) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1217 · 120251123250970521
Campaign layer only; refuses any campaign whose ad sets still have Audience Network / automatic placements. See open_wk_batch_lib_1217."""
import datetime as dt

from open_wk_batch_lib_1217 import run

run("12/19 00:00 第②批 · MY / SG Broad 1-1-4（Webinarkit）", dt.datetime(2026, 12, 19, 0, 0), {
    "config.my5.yaml": [("120252439495280329", None)],
    "config.sg.yaml": [("120251123250970521", None)],
})
