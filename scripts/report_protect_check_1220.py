# -*- coding: utf-8 -*-
"""READ-ONLY (12/20 WK「CPL 超过一百你还开着，具体原因？」). For the two ads the monitor keeps on cpl_high_but_cpa_ok,
find every Paid row (60 days: 10/21 起) whose buyer has ANY registration (or the Paid row itself) carrying that ad's
position UTM, then print that buyer's full registration history (non-PII columns only) so we can check WK's rule:
the sale counts only if the buyer's registration for THAT webinar carries the ad's UTM (same campaign › ad set › ad).
Never prints names, emails, phones."""
from __future__ import annotations

import datetime as dt
import re

from adbot import cpa
from adbot.clients.sheets import SheetsClient
from adbot.settings import REPO_ROOT, load_settings

s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)


def table(tab, must):
    v = sc.read_tab(s0.cpa.spreadsheet_id, tab)
    hi = next(i for i, r in enumerate(v[:10]) if must in r)
    return v[hi], [dict(zip(v[hi], r)) for r in v[hi + 1:]], hi


rh, reg, _ = table("Register", "Email")
ph, paid, phi = table(s0.cpa.sales_tab, "UTM Campaign")
PII = re.compile(r"name|名字|姓名|email|e-mail|phone|电话|whatsapp|contact|address|地址|remark|备注|experience|ip", re.I)
rcols = [h for h in rh if h and not PII.search(h)]
ucols = [h for h in rcols if re.search(r"utm|campaign|ad", h, re.I)]
print("报名表 UTM 栏位：", " | ".join(ucols))
TARGETS = {
    "MY NEW VIDEO · Broad 1110 › Broad | MY 28+ · V2 · ad 120251840432100329":
        lambda t: "NEW VIDEO · Broad | 1-5-1 | 1110" in t and "[SG]" not in t and "Broad | MY 28+" in t and ("V2" in t or "炒了五年" in t),
    "SG BROAD SG 1030 › Broad | SG 28+ · 年纪大 · ad 120250144813480521":
        lambda t: "[SG]" in t and "BROAD SG" in t and "1030" in t and "Broad | SG 28+" in t and "年纪大" in t,
}
who = lambda r: cpa.contact_keys(r.get("Email", ""), r.get("Phone Number", ""))
utm = lambda r: " ¦ ".join((r.get(h) or "").strip() for h in ucols)
putm = lambda p: " ¦ ".join((p.get(h) or "").strip() for h in ("UTM Campaign", "UTM Ads Set", "UTM Ads Name"))
by = {}
for i, r in enumerate(reg):
    for k in who(r):
        by.setdefault(k, set()).add(i)
for name, hit in TARGETS.items():
    print(f"\n######## {name}")
    found = 0
    for n, p in enumerate(paid, start=phi + 2):
        d = cpa.parse_date(p.get("Date", ""))
        if not d or d < dt.date(2026, 10, 21) or not who(p):
            continue
        rows = sorted({i for k in who(p) for i in by.get(k, ())},
                      key=lambda i: (cpa.parse_date(reg[i].get("Created date", "")) or dt.date(1900, 1, 1), i))
        if not (hit(putm(p)) or any(hit(utm(reg[i])) for i in rows)):
            continue
        found += 1
        print(f"\n== Paid 第 {n} 行 · {d:%m/%d} · Channel={p.get('Channel', '')} · Source={p.get('Source', '')} · Paid 行自带 UTM：{putm(p) or '（空）'}")
        print(f"   这位买家共 {len(rows)} 次报名：")
        for i in rows:
            r = reg[i]
            mark = "  ◀ 这个位置" if hit(utm(r)) else ""
            print("    · " + " · ".join(f"{h}={(r.get(h) or '').strip()}" for h in rcols if (r.get(h) or "").strip()) + mark)
    print(f"   → 共 {found} 笔成交跟这个位置有关")
print("\nPROTECT CHECK DONE (read-only)")
