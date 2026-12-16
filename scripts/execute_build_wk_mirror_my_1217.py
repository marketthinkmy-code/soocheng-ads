# -*- coding: utf-8 -*-
"""MY 5.0 · mirror the live-cycle STOCKBLOOM campaigns as (Webinarkit) — see wk_mirror_lib_1217.py.
Sources (1204 used instead of 1203 — same videos, 1203 had the wrong conversion):
  STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329 (ABO)
  STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · 120252286111170329 · … | 1-1-5 | 1207 · 120252286122600329
  STOCKBLOOM | NEW VIDEO · Business Owner | 1-1-4 | 1212 · 120252378174180329
  STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214 · 120252403138370329
Templates (owner's original Webinarkit): ad set (Webinarkit) BROAD MY 1017 › Broad | MY 28+ · 120251454705570329;
ad Broad | MY 28+ · Video：用我的方法 · 120251456458520329. Conversion WED WEBINARKIT REGISTER 1048291251556714."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wk_mirror_lib_1217 import run  # noqa: E402

run("config.my5.yaml",
    ["120252236198990329", "120252286111170329", "120252286122600329", "120252378174180329", "120252403138370329"],
    tpl_adset="120251454705570329", tpl_ad="120251456458520329", conv="1048291251556714", label="MY")
