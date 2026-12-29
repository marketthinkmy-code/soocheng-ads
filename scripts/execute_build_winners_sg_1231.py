# -*- coding: utf-8 -*-
"""owner 2026-12-28 proposal + 2026-12-29「开回 12 个加新建 4 个」— SG side of the 4 new WINNERS campaigns (12/31 live cycle).
Ads = SG 6 with sales since 10/29 (report_paid_winners_1228.py 12/28 16:48). See build_winners_lib_1231.py."""
from build_winners_lib_1231 import run

SG_ADS = [
    ("Video：交易 Prop Firm 其实很容易", "120250930273030521", "reuse"),   # [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › H1
    ("Video：用我的方法", "120251085606250521", "reuse"),                 # [SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214
    ("Video：年纪大的人做不了交易？", "120251085606770521", "reuse"),      # [SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214
    ("Video：60 秒，你试过吗", "120250931405380521", "reuse"),            # [SG] NEW VIDEO · Broad 1204 › V2(II) (12/10 单)
    ("Video：freestyle korea", "120251085607930521", "reuse"),           # [SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214
    ("Video：决定变少，成绩才稳", "120250808668110521", "new"),            # (Webinarkit) [SG] CBO · BO NEWS BEER 1126 › News (12/23 单)
]
run("config.sg.yaml", "SG", "120250930264970521",    # [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V6 (pixel CR)
    [("[SG] STOCKBLOOM | WINNERS · Broad | 1-1-6 | 1231", 150, "Broad | SG 28+", "broad", "120250930264970521", SG_ADS),
     ("[SG] STOCKBLOOM | WINNERS · Purchase LAL | 1-1-6 | 1231", 100, "Purchase LAL 5% | SG 28+", "lal", "120249918199040521", SG_ADS)],
    "WINNERS SG 1231")
