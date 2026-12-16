# -*- coding: utf-8 -*-
"""owner 2026-12-16「照建议分三批（推荐）」· batch ③ — Mon 12/21 00:00 MYT:
  MY (Webinarkit) NEW VIDEO · News | 1-13-1 | 1217 · 120252438321970329 — only ad sets V9 / V10 / H1 (other 10 PAUSED first)
  SG (Webinarkit) [SG] NEW VIDEO · Broad | 1-13-1 | 1217 · 120251120853930521 — only V9 / H1 / V3 (other 10 PAUSED first)
  MY NEW VIDEO · Business Owner | 1-1-4 | 1217 · 120252439789690329 · 财富 · Wealth | 1-1-5 | 1217 · 120252439893730329
  SG NEW VIDEO · Travel | 1-1-4 | 1217 · 120251122851220521 · 财富 · Wealth | 1-1-5 | 1217 · 120251123437850521
NOT opened: MY Broad 1-1-5 · 120252439698470329, SG Travel 1-1-5 · 120251123009230521, SG Purchase LAL · 120251123332900521.
Refuses any campaign whose deliverable ad sets still have Audience Network / automatic placements. See open_wk_batch_lib_1217."""
import datetime as dt

from open_wk_batch_lib_1217 import run

run("12/21 00:00 第③批 · 6 个 Webinarkit campaign", dt.datetime(2026, 12, 21, 0, 0), {
    "config.my5.yaml": [("120252438321970329", ["V9", "V10", "H1"]), ("120252439789690329", None), ("120252439893730329", None)],
    "config.sg.yaml": [("120251120853930521", ["V9", "H1", "V3"]), ("120251122851220521", None), ("120251123437850521", None)],
})
