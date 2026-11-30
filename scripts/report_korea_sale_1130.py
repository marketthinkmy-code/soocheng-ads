# -*- coding: utf-8 -*-
"""READ-ONLY (11/30 morning watch). report_double_check_1108 now shows LOW CPL · Broad | 1-1-3 | 1120 › Broad | MY 28+ ·
freestyle: korea · ad 120251993988780329 with 原位成交 1 (11/29 morning: 0) while Paid has no new rows since 11/27.
Same matching as that report (Paid since 10/29 ∩ Register Webinarkit UTM regs of this ad). For each matched buyer: Paid row
number / date / Channel / Source / own UTM, then EVERY Register row of that buyer (date + Source + UTM campaign › ad set · ad ·
placement). Never prints names, emails, phones, Remark."""
from __future__ import annotations

import datetime as dt
import re

from adbot import cpa
from adbot.clients.sheets import SheetsClient
from adbot.settings import REPO_ROOT, load_settings

s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)
U0 = dt.date(2026, 10, 29)
digits = lambda v: re.sub(r"\D", "", v or "")
em = lambda v: (v or "").strip().lower()
tel = lambda v: digits(v)[-8:]
who = lambda r: {k for k in (em(r.get("Email")), tel(r.get("Phone Number"))) if k}


def table(tab):
    v = sc.read_tab(s0.cpa.spreadsheet_id, tab)
    hi = next(i for i, r in enumerate(v[:8]) if "UTM Campaign" in r)
    return [(n, dict(zip(v[hi], r))) for n, r in enumerate(v[hi + 1:], start=hi + 2)]


reg = table("Register")
paid = [(n, p) for n, p in table(s0.cpa.sales_tab) if (cpa.parse_date(p.get("Date", "")) or dt.date(2000, 1, 1)) >= U0]
hit = lambda r: ("low cpl" in (r.get("UTM Campaign") or "").lower() and "1120" in (r.get("UTM Campaign") or "")
                 and "korea" in (r.get("UTM Ads Name") or "").lower() and "my" in (r.get("UTM Ads Set") or "").lower())
ks = [r for _, r in reg if hit(r) and (cpa.parse_date(r.get("Created date", "")) or dt.date(2000, 1, 1)) >= U0]
print(f"报名表 MY LOW CPL 1120 korea 报名 {len(ks)} 笔")
keys = set().union(*(who(r) for r in ks)) if ks else set()
for n, p in paid:
    if not (who(p) & keys):
        continue
    print(f"\n== Paid 第 {n} 行 · {p.get('Date', '')} · Channel={p.get('Channel', '')} · Source={p.get('Source', '')} · "
          f"Paid 行自带 UTM：{p.get('UTM Campaign', '') or '（空）'} › {p.get('UTM Ads Set', '') or '（空）'}")
    rows = sorted((r for _, r in reg if who(r) & who(p)), key=lambda r: cpa.parse_date(r.get("Created date", "")) or dt.date(1900, 1, 1))
    print(f"   这位买家报名表共 {len(rows)} 次：")
    for r in rows:
        print(f"    · {r.get('Created date', '')} · Source={r.get('Source', '')} · {r.get('UTM Campaign', '') or '（无 UTM）'} › "
              f"{r.get('UTM Ads Set', '')} · {r.get('UTM Ads Name', '')} · {r.get('UTM Placement', '')}")
print("\nKOREA SALE CHECK DONE (read-only)")
