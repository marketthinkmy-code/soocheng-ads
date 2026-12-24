# -*- coding: utf-8 -*-
"""READ-ONLY (12/24 owner: 「reactivate … previous past 3 months registered leads but not yet purchased, give me the lead list」).
Register tab rows created 2026-09-24 → 2026-12-23 (MYT dates as written in the sheet), one person = email or phone last-8 digits.
Drops: people found anywhere in the Paid Student List (by email / phone, any date), S1 bot registrations, rows with no email AND no phone.
Prints ONLY counts, non-PII header names and sheet ROW NUMBERS (latest registration per person) — never names, emails, phones."""
from __future__ import annotations

import collections
import datetime as dt

from adbot import cpa
from adbot.clients.sheets import SheetsClient
from adbot.settings import REPO_ROOT, load_settings

START, END = dt.date(2026, 9, 24), dt.date(2026, 12, 23)

s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)


def table(tab, must):
    v = sc.read_tab(s0.cpa.spreadsheet_id, tab)
    hi = next(i for i, r in enumerate(v[:10]) if must in r)
    return v[hi], v[hi + 1:], hi


def col(h, *names):
    low = [x.strip().lower() for x in h]
    for n in names:
        if n.lower() in low:
            return low.index(n.lower())
    return None


rh, rrows, rhi = table("Register", "Email")
ph, prows, _ = table(s0.cpa.sales_tab, "UTM Campaign")
print("Register 栏位：", " | ".join(rh))
ri = dict(email=col(rh, "Email"), phone=col(rh, "Phone Number", "Phone"), date=col(rh, "Created date", "Date"),
          name=col(rh, "Name", "Full Name", "First Name"), exp=col(rh, "Experience"), src=col(rh, "Source"),
          utm=col(rh, "UTM Campaign", "utm_campaign"))
print("用到的栏位 index：", ri)
pe, pp = col(ph, "Email"), col(ph, "Phone Number", "Phone", "Whatsapp", "WhatsApp")
print("Paid 栏位 index：email", pe, "phone", pp)
g = lambda r, i: (r[i] if i is not None and i < len(r) else "") or ""

buyers = set()
for r in prows:
    buyers.update(cpa.contact_keys(g(r, pe), g(r, pp)))
print("Paid 表买家 key 数：", len(buyers))

stats = collections.Counter()
people = {}            # canonical key -> (date, sheet_row)
alias = {}
for n, r in enumerate(rrows, start=rhi + 2):
    d = cpa.parse_date(g(r, ri["date"]))
    if not d or not (START <= d <= END):
        continue
    stats["窗口内报名行"] += 1
    keys = cpa.contact_keys(g(r, ri["email"]), g(r, ri["phone"]))
    if not keys:
        stats["没有电邮也没有电话"] += 1
        continue
    if cpa.is_bot_registration(g(r, ri["name"]), g(r, ri["exp"])):
        stats["机器人 S1"] += 1
        continue
    if any(k in buyers for k in keys):
        stats["已买（在 Paid 表）的报名行"] += 1
        continue
    canon = next((alias[k] for k in keys if k in alias), keys[0])
    for k in keys:
        alias[k] = canon
    if canon not in people or (d, n) > people[canon][:2]:
        people[canon] = (d, n, r)
print("\n", dict(stats))
print("未成交、去重后人数：", len(people))

ctry = collections.Counter()
mon = collections.Counter()
src = collections.Counter()
ad = collections.Counter()
for d, n, r in people.values():
    dg = "".join(ch for ch in g(r, ri["phone"]) if ch.isdigit())
    ctry["MY(60)" if dg.startswith("60") or dg.startswith("01") else "SG(65)" if dg.startswith("65") else "其它/无电话"] += 1
    mon[f"{d:%Y-%m}"] += 1
    src[g(r, ri["src"]).strip() or "（空）"] += 1
    ad["带广告 UTM" if g(r, ri["utm"]).strip() else "无 UTM"] += 1
print("按国家（电话）：", dict(ctry))
print("按最后一次报名月份：", dict(sorted(mon.items())))
print("按 Source（最后一次报名）：", dict(src.most_common(25)))
print("UTM：", dict(ad))

rows = sorted(n for _, n, _ in people.values())
rng, s, p = [], None, None
for x in rows:
    if s is None:
        s = p = x
    elif x == p + 1:
        p = x
    else:
        rng.append(f"{s}-{p}" if p > s else f"{s}")
        s = p = x
if s is not None:
    rng.append(f"{s}-{p}" if p > s else f"{s}")
print("\nROWS", ",".join(rng))
print("REACTIVATE COUNT DONE (read-only)")
