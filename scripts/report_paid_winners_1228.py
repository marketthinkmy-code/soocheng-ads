# -*- coding: utf-8 -*-
"""READ-ONLY (owner 12/28: 12/31 00:00 起跑直播广告，没有新素材 →「回看所有 Paid Student List … list down 12 支 ads + 成交最多的三个受众」).
A) 10/29 起（报名表 UTM 可信）：每笔有联系资料的成交 → 买家在付款日（含）之前最后一次报名；那次报名带广告 UTM 才算广告成交（owner 11/25 规则），
   否则算「旧名单无 UTM 重报」。按素材（母带关键字）/ 受众 / 账户汇总，配 Meta 10/29 起花费（MY 5.0 + SG，ad 层 7 天分段）→ CPA。
B) 全部历史：Paid 行自带的 UTM（10/28 以前 = 买家第一次来源）按素材 / 受众汇总，标禁跑。
C) 每个候选素材在 MY 5.0 / SG 现有的 ad：链接（soochenginvesting.com 直播页 / webinarkit）、追踪像素、状态、被拒。
只印广告名、受众名、日期、数字——不印名字 / 电邮 / 电话。"""
from __future__ import annotations

import datetime as dt
import json
import re
from collections import Counter, defaultdict

from adbot import compliance, cpa
from adbot.clients.sheets import SheetsClient
from adbot.commands import graph_client
from adbot.monitor_cpl import _mkey
from adbot.settings import REPO_ROOT, load_settings

TODAY = (dt.datetime.utcnow() + dt.timedelta(hours=8)).date()
U0 = dt.date(2026, 10, 29)
R60 = TODAY - dt.timedelta(days=60)
tr = lambda a, b: json.dumps({"since": a.isoformat(), "until": b.isoformat()})
CRE = [("赚美金", "🚫赚美金"), ("年纪大", "年纪大的人做不了交易？"), ("盖电脑", "盖电脑，喂！"), ("用我的方法", "用我的方法"),
       ("korea", "freestyle korea"), ("我跟你讲", "我跟你讲！"), ("不选", "不选 forex 不选黄金"), ("决定变少", "决定变少，成绩才稳"),
       ("炒了五年", "炒了五年，账户还是那个数"), ("不适合你", "这条视频不适合你"), ("一个目的", "我只有一个目的"),
       ("越认真盯盘", "越认真盯盘的人，亏得越快"), ("怕的不是交易", "怕的不是交易，是不懂"), ("怕的其实是", "怕的其实是「不懂」"),
       ("1 分钟说服你", "1 分钟说服你"), ("1分钟说服你", "1 分钟说服你"), ("prop firm 其实很容易", "交易 Prop Firm 其实很容易"),
       ("为什么我做期货", "为什么我做期货"), ("星期二下午两点", "星期二下午两点"), ("60 秒", "60 秒，你试过吗"), ("60秒", "60 秒，你试过吗"),
       ("如果你收入不错", "如果你收入不错"), ("考的是纪律", "考的是纪律"), ("交易老师都不敢讲", "交易老师都不敢讲的事实"),
       ("你的单子", "喂！你的单子"), ("我操盘的钱", "我操盘的钱，不是我的钱"), ("收入会停", "收入会停"),
       ("不是怕交易", "⛔不是怕交易"), ("你敢吗", "⛔你敢吗"), ("厌倦了等待", "⛔厌倦了等待"), ("早就不是这样", "⛔trading 早就不是这样了"),
       ("不用看盘", "⛔做么你不用看盘"), ("office", "⛔office 突访"), ("炒过那么多", "⛔炒过那么多"), ("freestyle 2", "⛔freestyle 2"),
       ("freestyle 1", "freestyle 1"), ("moomoo", "⛔moomoo"), ("1 分钟赚", "⛔1 分钟赚 300")]
cre = lambda n: next((v for k, v in CRE if k in (n or "").lower()), None)
AUD = [("wealth", "Wealth 财富"), ("财富", "Wealth 财富"), ("luxury", "Luxury Goods"), ("beer", "Beer/Alcohol"), ("alcohol", "Beer/Alcohol"),
       ("omakase", "Omakase/Wagyu"), ("wagyu", "Omakase/Wagyu"), ("business owner", "Business Owner"), ("news", "News"),
       ("travel", "Travel"), ("golf", "Golf/Pickleball"), ("pickle", "Golf/Pickleball"), ("running", "Running"),
       ("investment", "Investment"), ("day trading", "Day Trading"), ("lal", "Purchase LAL"), ("purchase", "Purchase LAL"),
       ("engaged shopper", "Engaged Shopper"), ("broker", "Brokers"), ("broad", "Broad"), ("pool", "Broad")]
aud = lambda n: next((v for k, v in AUD if k in (n or "").lower()), "其它")
loose = lambda a: re.sub(r"[\W_]+", "", re.sub(r"^(?:video|image)\s*\d*\s*[：:]\s*", "", cpa.norm(a)))
s0 = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
sc = SheetsClient(s0.secrets.google_sa_json)


def table(tab, must):
    v = sc.read_tab(s0.cpa.spreadsheet_id, tab)
    hi = next(i for i, r in enumerate(v[:10]) if must in r)
    return v[hi], [dict(zip(v[hi], r)) for r in v[hi + 1:]]


def ctry(phone, utm=""):
    d = re.sub(r"\D", "", phone or "")
    if d.startswith("65") or "[sg]" in (utm or "").lower():
        return "SG"
    if d.startswith("60") or d.startswith("01"):
        return "MY"
    return "其它"


rh, reg = table("Register", "Email")
_, paid = table(s0.cpa.sales_tab, "UTM Campaign")
ad_col = next((h for h in rh if cpa._hkey(h) in ("utmadsname", "utmadname")), "UTM Ads Name")
who = lambda r: cpa.contact_keys(r.get("Email", ""), r.get("Phone Number", ""))
regs_by = defaultdict(list)
for i, r in enumerate(reg):
    d = cpa.parse_date(r.get("Created date", ""))
    if d:
        for k in who(r):
            regs_by[k].append((d, i, r))

# ---------- A) 10/29 起成交归属 ----------
sales = []          # dict(date, country, cre, aud, camp, aset, ad, src)
norutm = Counter()
blank = 0
for p in paid:
    d = cpa.parse_date(p.get("Date", ""))
    if not d or d > TODAY:
        continue
    if not who(p):
        blank += d >= U0
        continue
    if d < U0:
        continue
    h = sorted({(dd, i): r for k in who(p) for dd, i, r in regs_by.get(k, []) if dd <= d}.items())
    c = ctry(p.get("Phone Number", ""))
    if not h or not (h[-1][1].get("UTM Campaign") or "").strip():
        norutm[c] += 1
        continue
    r = h[-1][1]
    sales.append(dict(d=d, c=ctry(p.get("Phone Number", ""), r.get("UTM Campaign")), cre=cre(r.get(ad_col)) or ("?" + (r.get(ad_col) or "")[:30]),
                      aud=aud(r.get("UTM Ads Set")), camp=r.get("UTM Campaign", ""), aset=r.get("UTM Ads Set", ""), ad=r.get(ad_col, ""),
                      src=(r.get("Source") or "").strip()))

# Meta spend 10/29 起 per creative / audience (both accounts), ad level, 7-day chunks
spend_c, spend_a = Counter(), Counter()
accts = {}
for label, cfg in (("MY", "config.my5.yaml"), ("SG", "config.sg.yaml")):
    s = load_settings(REPO_ROOT / "config" / cfg)
    g = graph_client(s)
    accts[label] = (s, g)
    d = U0
    while d <= TODAY:
        e = min(d + dt.timedelta(days=6), TODAY)
        for r in g._get_all(s.meta.account_path + "/insights", {"level": "ad", "time_range": tr(d, e), "limit": "100",
                                                                "fields": "ad_name,adset_name,campaign_name,spend"}):
            sp = float(r.get("spend") or 0)
            spend_c[(label, cre(r["ad_name"]) or "?")] += sp
            spend_a[(label, aud(r["adset_name"]))] += sp
        d = e + dt.timedelta(days=1)

print(f"现在 {dt.datetime.utcnow() + dt.timedelta(hours=8):%m-%d %H:%M} MYT · Paid 表 10/29 起：经广告成交 {len(sales)} 笔 · 旧名单无 UTM 重报 {sum(norutm.values())} 笔 {dict(norutm)}"
      f" · 无联系资料（空白行）{blank} 行")
bym = Counter(f"{x['d']:%Y-%m}" for x in sales)
print("经广告成交按月：", dict(sorted(bym.items())), " · 按账户：", dict(Counter(x["c"] for x in sales)))

print("\n=== A1 素材（10/29 起，经广告成交）===  素材 · 成交（MY/SG）· 近 60 天 · 最后成交 · 花费 MY/SG · CPA")
bc = defaultdict(list)
for x in sales:
    bc[x["cre"]].append(x)
allc = set(bc) | {c for _, c in spend_c}
rows = []
for c in allc:
    xs = bc.get(c, [])
    sp = spend_c[("MY", c)] + spend_c[("SG", c)]
    rows.append((len(xs), sum(x["d"] >= R60 for x in xs), -sp, c, xs, sp))
for n, n60, _, c, xs, sp in sorted(rows, reverse=True):
    if not n and sp < 300:
        continue
    cc = Counter(x["c"] for x in xs)
    print(f"  {c:<26} 成交 {n:>2}（MY {cc['MY']} / SG {cc['SG']}）· 60天 {n60} · 最后 {max((x['d'] for x in xs), default=None) or '—'}"
          f" · 花费 MY {spend_c[('MY', c)]:,.0f} / SG {spend_c[('SG', c)]:,.0f} · CPA {('RM%,.0f' % (sp / n)) if n else '—'}")
print("\n=== A2 受众（10/29 起，经广告成交）===")
ba = defaultdict(list)
for x in sales:
    ba[(x["c"], x["aud"])].append(x)
for k in sorted(set(ba) | set(spend_a), key=lambda k: (-len(ba.get(k, [])), -spend_a[k])):
    xs = ba.get(k, [])
    if not xs and spend_a[k] < 300:
        continue
    print(f"  {k[0]} {k[1]:<16} 成交 {len(xs):>2} · 60天 {sum(x['d'] >= R60 for x in xs)} · 花费 RM{spend_a[k]:,.0f} · CPA {('RM%,.0f' % (spend_a[k] / len(xs))) if xs else '—'}")
print("\n=== A3 每笔经广告成交（日期 · 账户 · 场次 · campaign › ad set · ad）===")
for x in sorted(sales, key=lambda x: x["d"]):
    print(f"  {x['d']:%m/%d} {x['c']} {x['src'][:22]:<22} {x['camp']} › {x['aset']} · {x['ad']}")

# ---------- B) 全部历史（Paid 行自带 UTM）----------
allc2, alla2 = Counter(), Counter()
first, last = {}, {}
for p in paid:
    d = cpa.parse_date(p.get("Date", ""))
    if not d or not who(p):
        continue
    a = (p.get("UTM Ads Name") or "").strip()
    st = (p.get("UTM Ads Set") or "").strip() + " " + (p.get("UTM Campaign") or "")
    if a:
        k = cre(a) or ("?" + a[:28])
        allc2[k] += 1
        first[k] = min(first.get(k, d), d)
        last[k] = max(last.get(k, d), d)
    if st.strip():
        alla2[(ctry(p.get("Phone Number", ""), p.get("UTM Campaign")), aud(st))] += 1
print("\n=== B1 全部历史素材（Paid 行自带 UTM；10/28 以前 = 第一次来源）===")
for k, n in allc2.most_common(30):
    print(f"  {k:<30} {n:>3} · {first[k]:%y-%m-%d} → {last[k]:%y-%m-%d}")
print("\n=== B2 全部历史受众（Paid 行自带 UTM）===")
for k, n in alla2.most_common(20):
    print(f"  {k[0]} {k[1]:<16} {n:>3}")

# ---------- C) 候选素材现有 ad：链接 / 像素 / 状态 ----------
print("\n=== C 每个素材在 MY 5.0 / SG 现有的 ad（只列链接 = soochenginvesting.com 直播页的，加每素材 webinarkit 版数量）===")
for label, (s, g) in accts.items():
    live, wk = defaultdict(list), Counter()
    for a in g._get_all(s.meta.account_path + "/ads", {"limit": "100", "fields": "name,status,effective_status,created_time,campaign{name,status},"
                                                         "adset{name},tracking_specs,creative{object_story_spec,effective_object_story_id,url_tags}"}):
        c = cre(a["name"])
        if not c:
            continue
        cr = a.get("creative") or {}
        oss = cr.get("object_story_spec") or {}
        link = ((oss.get("video_data") or {}).get("call_to_action") or {}).get("value", {}).get("link") or (oss.get("link_data") or {}).get("link") or ""
        pix = sorted({str(p) for t in a.get("tracking_specs") or [] for p in t.get("fb_pixel") or []})
        banned = compliance.is_banned(a["name"], s.compliance.banned_creatives) or "🚫" in a["name"]
        if "soochenginvesting.com" in link and "webinarkit" not in link:
            live[c].append((a, link, pix, banned))
        elif "webinarkit" in link or not link:
            wk[c] += 1
    print(f"\n-- {label} --")
    for c in sorted(set(live) | set(wk), key=lambda c: (-len(bc.get(c, [])), c)):
        print(f"  ■ {c} · 直播链接 ad {len(live.get(c, []))} 支 · webinarkit / 贴文 {wk[c]} 支")
        for a, link, pix, banned in sorted(live.get(c, []), key=lambda t: t[0]["created_time"], reverse=True)[:4]:
            print(f"     {a['campaign']['name']} › {a['adset']['name']} · ad {a['id']} · {a['effective_status']}"
                  f"{' ⛔禁跑' if banned else ''} · {link} · 像素 {','.join(pix) or '—'}")
print("\nPAID WINNERS DONE (read-only)")
