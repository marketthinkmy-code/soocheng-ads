# -*- coding: utf-8 -*-
"""owner 2026-12-28 proposal + 2026-12-29「开回 12 个加新建 4 个」— MY side of the 4 new WINNERS campaigns (12/31 live cycle).
Ads = MY 6 with sales since 10/29 (report_paid_winners_1228.py 12/28 16:48). See build_winners_lib_1231.py."""
from build_winners_lib_1231 import run

MY_ADS = [
    ("Video：盖电脑，喂！", "120251993984490329", "new"),               # (Webinarkit) BEST CPA 1120 › Broad | MY 28+ (12/24 单)
    ("Video：用我的方法", "120252403139390329", "reuse"),               # STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214
    ("Video：freestyle korea", "120252403140700329", "reuse"),         # STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214
    ("Video：炒了五年，账户还是那个数", "120251840432100329", "new"),     # (Webinarkit) NEW VIDEO · Broad 1110 › V2 (11/27 单)
    ("Video：怕的不是交易，是不懂", "120252236206540329", "reuse"),       # STOCKBLOOM | NEW VIDEO · News 1204 › V10 (12/09 单)
    ("Video：1 分钟说服你", "120252286113280329", "reuse"),             # STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207
]
run("config.my5.yaml", "MY", "120252236204740329",   # STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V9 (pixel CR)
    [("STOCKBLOOM | WINNERS · Broad | 1-1-6 | 1231", 150, "Broad | MY 28+", "broad", "120251454705570329", MY_ADS),
     ("STOCKBLOOM | WINNERS · Business Owner | 1-1-6 | 1231", 100, "Business Owner | MY 28+", "interest", "120251454700740329", MY_ADS)],
    "WINNERS MY 1231")
