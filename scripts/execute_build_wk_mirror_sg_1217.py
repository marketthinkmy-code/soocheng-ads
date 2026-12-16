# -*- coding: utf-8 -*-
"""SG · mirror the live-cycle STOCKBLOOM campaigns as (Webinarkit) — see wk_mirror_lib_1217.py.
Sources (1204 used instead of 1203):
  [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521 (ABO)
  [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 · 120250976087440521 · … | 1-1-5 | 1207 · 120250976097790521
  [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 · 120251063995290521 · … Purchase LAL | 1-1-4 | 1212 · 120251063997520521
  [SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214 · 120251085604640521
Templates (owner's original Webinarkit): ad set (Webinarkit) [SG] BROAD SG 1030 › Broad | SG 28+ · 120250144811110521;
ad Broad | SG 28+ · Video：年纪大的人做不了交易？ · 120250144813480521. Conversion WED WEBINARKIT REGISTER 1614065190214320."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wk_mirror_lib_1217 import run  # noqa: E402

run("config.sg.yaml",
    ["120250930263150521", "120250976087440521", "120250976097790521", "120251063995290521", "120251063997520521",
     "120251085604640521"],
    tpl_adset="120250144811110521", tpl_ad="120250144813480521", conv="1614065190214320", label="SG")
