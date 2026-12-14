# CLAUDE.md — STOCK BLOOM (Soo Cheng) ad ops + copy SOP

Standing instructions for any Claude session in this repo. Read this before writing ad
copy or building ads.

**Product:** Soo Cheng 老师《1 分钟短线交易盈利营》— a 1-minute short-term (futures)
trading course, sold in Malaysia. Funnel: Meta ad → **free Zoom 分享会 registration (the
lead)** → RM2,399 course. The ad objective is always *registration for the free 分享会*.

---

## ⛔ 死忌（owner 2026-10-25「错的地方不可以再犯，这是死忌」）

1. **报告里提到任何一支 ad，必须写「campaign › ad set · ad ID」，而且只能来自当次 API / monitor 数据——绝不凭记忆或推测。**
   查不到位置就说「查不到」，不猜。（10/25 把 LUXURY GOODS 的盖电脑说成 WINNERS 的盖电脑。）
   monitor 日志已带位置与 ad ID（PR #84），引用时照抄。
2. **会关广告 / 改预算 / 开广告的动作，只在 owner 明确说了之后才执行；之前一律 dry-run。**
   owner 中途打断，立刻查那个动作有没有已经执行，并第一时间如实告诉他、按他的意思复原。
   （10/25 关闭指令在 owner 说「先不关」时已送出，3 支被误关。）
3. **owner 说的看数范围就是判断范围**——他看「星期四到现在」，monitor 与报告都用同一个范围，不自行换窗口。
4. **对 owner 说「会怎样 / 不会怎样」之前，必须先用测试或真实 dry-run 证明——不凭代码注释、记忆或推测。**
   PR 描述、AskUserQuestion 选项、汇报里的每一句行为承诺，都要有对应的测试用例或当次 dry-run 日志；证明不了就写「未验证」。
   每个数字写清窗口和来源（哪天到哪天、哪个表 / API）。（2026-11-20：我说三支 CPA 保护「CPL 规则照常判」，实际代码连 CPL 关停也免掉——
   测试只测了硬线那一半，PR #98 修。owner：「以后不准，不准，不准，再出错。重要的事情我重复了三次！」）

## "上广告" workflow (when the owner says to put up an ad)

Every path ends the same way — **PAUSED 建好（0 花费）→ owner 在 Ads Manager 审 → owner 激活.**
**Never auto-activate.** Which entry path depends on whether the owner hands you copy:

### A) 没有文案 (owner gives only the creative)
1. **Read the creative** — Image → OCR the on-image text (`mcp__Google_Drive__read_file_content`
   returns text for `image/png` · `image/jpeg`). Video → read its script (Notion *SooCheng
   Video Script* page or the Drive file).
2. **根据已有的文案框架写文案** — write copy in the approved 马丁/Andromeda style below,
   anchored to *what this specific creative actually says on-image*.

### B) 有提供文案 (owner hands you copy)
1. **Read the creative the same way** (OCR / script) — you must still know what each image says.
2. **对齐图片和文案** — pair each piece of copy to the image whose on-image angle it actually
   describes. **READ each image to align — never best-guess the pairing.**

### Shared tail (both paths)
3. **Write into the Notion Content Pipeline DB** ("Stock Bloom Content Pipeline Template") as
   the row for that creative, Title `Image N：…` / `Video N：…` — the `N` is required, because
   `notion_captions` parses it into the `content_id`. **Do NOT set Status = "In Review"** —
   owner preference; leave Status default.
4. **Build from the Notion copy** — `adbot build` (single-image manifest, or the video build).
   Build pulls Notion live, so the row's copy is what ships. Everything is created **PAUSED**;
   the owner reviews and activates in Ads Manager.

### ⛔ The alignment rule (why the first single-image campaigns were scrapped, 26 Jun)
**视频同罪（2026-09-11 HOOK 1-4-4 再犯）**：owner 讯息里「链接 + HOOK 标签」的排列顺序**不可信**
——那次 4 个链接的标签全部错位，按顺序配对 = 4 支全建反，owner 只能自己在 Ads Manager 手动改回。
建前必须验证每个 Drive file：先 `get_file_metadata` 看文件名（如 HOOK 1-4 对应脚本 doc 顺序）；
文件名不能定案就抓帧/问 owner 确认，**绝不按讯息顺序 best-guess**。
A creative is an **image + its copy as ONE bound unit.** The build joins them *only* through
the manifest's `content_id ↔ file_id` pairing — copy and image are pulled from separate
sources and meet nowhere else. So if that pairing is guessed, the picture says one thing and
the caption says another. That "WRONG match" got 2 campaigns deleted. **Always derive the
pairing by reading each image's on-image text first; never write a "best-guess" pairing into
a manifest and ship it.**

### Targeting 硬规则（owner 2026-10-08「以后年龄放 28+」，取代 09-11 的「30 開始」）
**所有新建 ad set 年龄一律从 28 开始。** Meta 机制（run 253 实测）分两种：
- **Advantage+ audience ON（Broad 打法）**：只能给「建议下限」`age_range: [28, 65]`——硬 `age_min`
  锁不上（API 报错「You can add a higher minimum age as a suggestion instead」），Meta 认为高价值时
  仍可能投给 28 以下。建 adset 时直接带 `age_range`。
- **advantage_audience=0（硬锁受众，如兴趣组）**：设硬 `age_min: 28`，并剥掉 `age_range`
  （该字段只在 Advantage+ ON 时合法，run 244 教训）。
build 脚本 clone scaffold targeting 时必须覆写 age——scaffold 多半还是 25 起。已在跑的旧 ad set 不回改
（MY 5.0 的 Day Trading / Business Owner 两组 10/8 当天由 28 起重锁；Broad 由团队手改为 25+，未回改）。
⚠️ 在 Ads Manager UI 给 Advantage+ 关闭的 ad set 改年龄，UI 可能顺手把 Advantage+ 打开——兴趣锁会变参考值。

### Ad naming (Meta display name)
Ads on Meta are named **`Image：<descriptor>`** (or `Video：<descriptor>`) — **no running
number.** `build` strips the index automatically (`display_ad_name`), so the owner never
hand-renames in Ads Manager. The Notion row Title keeps its `Image N：…` index (needed for
`content_id` matching); only the on-Meta name drops it.

---

## Copy style — the approved "马丁 / Andromeda" format

Two-part structure (the generator version lives in `prompts/caption_system.md`):

- **Part 1 — emotional teaser** (self-selects the persona):
  vivid daily-life scenario hook → name the helplessness (「你知道不对，却不知道从哪调起」)
  → `Soo Cheng 老师常说：` + a mechanism/insight quote → gentle solution → `📍` soft CTA to
  the free 分享会.
- `══════════` separator.
- **Part 2 — the FIXED 下半段** (template below).

**Only Part 1's hook + ONE curriculum bullet change per angle.** Everything else in 下半段
is fixed.

**Mobile formatting (required):** short lines (break at commas), a blank line between each
idea-group, warm emoji leading lines. Part 1 is emoji-light; Part 2 is emoji-rich
(`👉` self-qualify, `❌` negation, varied-emoji curriculum). Never the old cold `🔴`-only look.

### Fixed 下半段 template

```
══════════

🧑🏻‍💻 大家好，我是 Soo Cheng
首席投资分析师，
资深银行专业投资顾问，
超过 12 年实盘经验。

🌍 这些年我已帮助超过 10,000 名学员入门交易，
从完全零基础，
到能照着 SOP 稳定执行、
通过 Prop Firm 资金审核、用机构的资金操盘，
本金一分不动。

💡 如果你：

👉 有资金、也有判断力，但成绩总是靠感觉、时好时坏
👉 想让钱多一条腿走路，又不想拿本金去赌
👉 没时间天天盯盘，又怕错过、怕判断错

🫂 放心，我自己也走过靠感觉、靠盯盘填补不安的阶段。

❌ 我不会叫你 24 小时盯盘
❌ 不会要你拿自己的本金去冒险
❌ 也不会丢给你 10 个看不懂的指标

✨ 相反，我会教你一套简单、可量化、风控优先的方法——
看到条件才动，没有就等；
进、出、止损全部写死，不靠那天的心情。

💡 这堂免费课，你会学到：

🚦 红绿灯 SOP：进 / 出 / 止损全部写死，不靠感觉
⏱️ 1 分钟极速交易：从看到 signal 到关电脑的完整流程
🏦 Prop Firm funded account：怎么通过资金审核，本金不动
🔑 完全零基础也能照做的 checklist：不需要先懂 K 线
{每条按角度换 1 条，例：🧠 为什么盯盘越久反而越亏 / 📉 通胀 vs 利息 / 📈 为什么用期货}

⚠️ 名额有限，
别让「再等等」，又拖掉你一整年。

👇 点击下方，免费报名
```

### Credentials (use verbatim — financial vertical, keep truthful/verifiable)

- Soo Cheng — **首席投资分析师、资深银行专业投资顾问、超过 12 年实盘经验**
- **已帮助超过 10,000 名学员入门交易**

### 视频脚本写作规则（owner feedback 复盘，2026-09-08 起累积——写/改脚本前必读）

1. **诊断句禁用「正确的废话」。**「你缺一套 SOP / 你没有系统」这类人人点头的话零信息量
   （owner 09-08 V2 comment:「对一般人来说确实很废话」）。诊断必须**反常识**——把矛头指向
   观众引以为豪的努力行为：「你不赚钱，正是因为你看太多盘了。」SOP 只作为**解法**出现，
   永远不作为指控。
2. **痛点用具体行为画面，不用抽象标签。**「今天看新闻进场、明天听朋友出场」>「你靠感觉交易」。
   点名 2-3 个他这星期真的做过的动作。
3. **痛点讲完立刻上「高手对照组」**（owner 原话句式）：「其实真正赚钱的高手反过来——
   有一套稳定的 SOP，然后不看那么多盘。」
4. 结构硬规则（数据背书）：前 3 秒直呼观众（「我跟你讲」voice）· 前 10 秒自我筛选句
   （写给「有资金/在交易但不稳」的人，绝不写「脱贫」）· freestyle 给 talk-track/beats 不给逐字稿
   （freestyle 手机直拍 > 精修，Korea/Freestyle 1 证明）· 45-90 秒 · 收免费分享会 CTA。
5. 反筛选 hook 合规写法：讲**方法的前提**（「这套方法需要一笔亏得起的闲置资金」），
   禁止直指观众个人财务状况（「你连 1 万都没有」= Meta personal-attributes 拒审风险）。
6. 交付格式照团队 doc 惯例：【Scene N：机位/动作】+ 台词 + 剪辑注 + 每支 3 个 A/B hook；
   学员成绩 POP UP 只可出现「资金审核通过/资金授权」画面，任何金额不可入镜（口播同理）。
7. **用词黑名单（owner 09-08:「这边要你们 100% 注意」）：投资/交易语境禁用「玩」字**——
   玩法、新玩法、这样玩、玩交易、怎么玩、上场玩，一律不可出现（很儿戏、很飘）。
   替换词：做法 / 方法 / 操作方式 / 规则。贬义对照也别用（「别人当玩」→「别人靠感觉」）。
8. **Prop Firm 承诺用词黑名单（owner 09-08，winning ads 重拍的起因）：**
   「一天就可以 Pass」「很快 pass」「考试一点都不难/很简单」「容易到睡不着」「保证通过」
   一律禁用（飘 + 拒审风险）。Prop Firm 本身**保留**（下半段模板、offer signals、分享会照教）。
   合规讲法：「资金审核考的不是预测，是纪律」「照 SOP 去准备，把风控和执行练稳再去考」
   「有规则、有评估，不是零风险」「怎么准备，分享会里讲清楚」。加分反差句：
   「谁跟你讲很快就能过的，你要小心」——把旧承诺反过来打，变成信任感。
9. **CTA 禁句（owner 已多次强调，09-08 再次点名）：不要特地讲「填名字电话 / 填个名字和电话」。**
   CTA 直接写：「点下面报名，Zoom link 会直接发给你」，或更短「点下方，免费报名」。
10. **Prop Firm 口播三件套（owner 09-08 V12 comment）：**
   a) 「资金授权 / 通过资金审核」是书面词，**口播不用**——口播讲「funded account / 机构给你一笔
      资金操盘」（文案下半段的书面合规写法不变，仅口播换词）。
   b) **必须讲出 end result**——通过考试不是终点，重点是「用别人的资金去交易」。用已过审句式：
      「赚了，利润是你的；亏了，不伤你自己的本金」+「考试只是门票」。
   c) **讲资金规模**：「最高 5 万美金的 funded account」——资金规模可讲（不是收益数字）；
      但**不可**由此口播「所以盈利也不小」这类预期收益暗示（仍是拒审红线），
      让「5 万美金 vs 自己的小资金」的对比自己说话。

---

## Andromeda feeding (how to structure delivery, not just words)

Andromeda is Meta's ML retrieval engine — it picks the best creative per user from a broad
pool. Feed it well:

- **Broad / Advantage+ targeting** — do NOT lock interests. The creative's self-selecting
  hook does the targeting.
- **Run the distinct creatives together in ONE ad set** (a diverse creative pool to retrieve
  from); add **multiple formats** (single image + video + carousel).
- **Consolidate** ad sets (don't split into many duplicates fighting for budget).
- **Consistent offer signals** in every creative so the model understands the offer:
  `1 分钟极速交易策略` · `Prop Firm 资金审核` · `红绿灯 SOP` · `免费线上分享会`.

---

## Compliance (HARD RULES — this account was disabled by Meta once)

- **No income/profit figures, no 提款 amounts, no guaranteed/expected returns**, no
  get-rich / risk-free / 100% language.
- Frame student results as **「入门交易 / 通过 Prop Firm 资金审核 / 获得资金授权」** — never
  as money earned.
- Creatives that bake payout screenshots into the image stay in `creatives_held` (copy
  ready, not built) until reviewed.

### ⛔ 永久禁跑名单 (owner 2026-09-23 — 第二次封号后的硬规则)

**2026-09-23：MY 账户 MTC X SB 3.0 (act_759339046918885) 被 Meta 停用** —— API 取证
`account_status=2 (DISABLED)` · `disable_reason=1 (ADS_INTEGRITY_POLICY 广告诚信政策违规)`，
与 2026-07-12 旧账号 MTC X STOCKBLOOM 2 被封的代码**完全相同**（同一账号家族第二次被封）。
SG 账户 act_893025326577600 当时仍 `account_status=1 (ACTIVE)`——**它是目前仅剩的投放资产，
一切决策以「不触发第三次封号」为最高优先级。**

**OWNER 硬规则（2026-09-23，正式推翻 07-30「一切以 CPL CPA 为主」）：**
> 「list out all those rejected ads for me, and write a rule that not to advertise
> these ads anymore (even tho the ads are running well and had good cpa before)」

- **凡被 Meta 拒审过的素材 = 永久禁跑。** 不看 CPL、不看 CPA、不看历史成交——
  **就算它以前 CPA 很漂亮、正在赚钱、是 top seller，也一律不准再投。**
- 禁的是**素材母带本身（视频/图片）**，不是某一个 ad 名字：换文案、换 ad 名、换 campaign、
  换受众、换账户、post 复用、重新上传——**全部视为同一支，一律禁**。
- **禁止 resubmit / 申诉重投**被拒广告（每次重拒都给这个惯犯账号家族再加一条 strike）。
- 想保留这个角度 → **只能让剪辑师重剪干净版母带**（删掉违规口播/字幕/成绩截图），
  当**全新素材**走正常建案流程；重剪版与原版是两支，**原版永久禁不解**。
- 被拒广告**留在账户里本身就是风险**：名单上的广告应 DELETE，不要只是 PAUSE（7 月取证结论）。
- 本条**高于**本文件其它所有 CPL/CPA 规则：monitor / 清扫报告 / 开回建议里
  **永远不得出现禁跑素材**；即使 owner 点名开回，也要先提醒「这是禁跑素材」再等他确认。

#### 名单 A — 2026-09-23 封号时账户内仍在的被拒广告（API 取证）

| 素材（母带） | MY | SG |
|---|---|---|
| **拼接：Video 5：Trading 早就不是这样了！** | ×3（BEER 0914 / BROAD 0911 / DT 30-55 0914） | ×3（LAL 0910 `DISAPPROVED` / GOLF 0914 / BROAD 0911） |
| **Video 8：做么你 Trading 不用看盘的？**（含 `HOOK：` 版） | ×1 `DISAPPROVED`（BROAD 0911） | ×2（BROAD 0911 / GOLF 0914） |
| **video 5：trading 早就不是这样了！**（拼接版的原版母带） | — | ×1（🌟GOLF PICKBLEBALL） |
| **freestyle 1**（🌟 版） | — | ×1（🌟INVESTMENT） |
| **video 11：office 突访** | — | ×1（TRAVEL） |
| **video 12：炒过那么多，累而且不稳定** | — | ×1（BROKERS） |
| M2Video 3: What you do for living?（2025 旧 options 产品遗留） | ×1 `DISAPPROVED` | — |

#### 名单 B — 历史被拒（旧账号 2026-07-12 取证 + owner 报告，一并永久禁）

video 3：不是怕交易（合规重建也被拒）· Video 4：厌倦了等待（合规重建也被拒）·
single image 5：moomoo · video 1：1 分钟赚 300 · single image：每天 1 分钟就能盈利 ·
Video 2（谁讲 trading 一定要~）· video 2：你敢吗？· freestyle 2

⚠️ **2026-08-07 对「video 12 炒过那么多」的解禁作废**——它 09-23 在 SG BROKERS 仍是被拒状态，
现回到永久名单。同理，未来任何「它现在过审了所以可以再跑」的论证一律不成立：
**过审 ≠ 解禁，只有重剪干净版才能重新上场。**

#### 名单 C — 2026-10-24 MY 5.0 被拒（owner「全部照建议」）

**Video 1：赚美金，一定要接美国客户？** —— MY 5.0 WINNERS MY «Broad · 赚美金» 被拒（ad 120251533797560329，Meta 未给原因），MY 5.0 继「不选 forex」后第二支。按 9/23 规则全家族永久禁：被拒那支 DELETE，MY + SG 所有副本 ad 层 PAUSED 并加 🚫（yaml `banned_creatives` 已加，PR #80）。「赚美金 = 求人？」是另一支母带，不受影响（同角度，审核要盯）。
⏸ **owner 2026-10-25 本人例外（同 10/8 不选 forex 的申诉先例）：「先让我试试看，帮我 hold 不要自动关掉它」**——
仅 MY 5.0：`config.my5.yaml` 暂时从 banned_creatives 拿掉、加入 `kpi.cpl_hold`（PR #81）；SG / MY 3.0 仍禁。
带 🚫 的副本仍被标记拦住。owner 自己跑、被拒后是否 request review 由他本人决定（我们不代为申诉）。10/29 复盘时决定恢复禁跑与否。
⛔ **2026-11-02 例外结束**：LUXURY MY «Luxury | MY 28+» · ad 120251454699130329 在 10/30 被拒，owner 本人 request review 后**仍被拒**
→ owner「做」：该 ad DELETE；MY 5.0 其余 10 支副本 ad 层 PAUSED + 🚫（`execute_zmj_ban_1102.py`）；`config.my5.yaml` 恢复
banned_creatives、清空 cpl_hold（PR #86）。**赚美金 MY + SG 全面永久禁跑，不再有例外。**

#### 2026-11-05 SG 旧广告批量被拒（owner 选「C」= 本人例外）

11/05 04:16 Meta 重审 SG 旧 campaign（全已 PAUSED），6 支被拒（Meta 未给原因）：ANDRO POOL 30+ 0922 的 freestyle: korea /
HOOK：Video 5 盖电脑 / HOOK：Video 12 不选 forex / video 2 我只有一个目的；🌟 PURCHASE LAL 5% 1-1-4 的 🌟 video 5 盖电脑；
BROAD SG 25+ 0905 的 video 1 用我的方法。**owner 选「C」：只 DELETE 这 6 支（`execute_sg_delete_rejected_1105.py`），
在跑的同母带 / 同文案副本照跑**（含与被拒同文案的 MY korea ×2、MY 盖电脑 ×3、SG TRAVEL 盖电脑）——这是 owner 对 9/23「母带永久禁」
的本人例外（同 10/8 不选 forex 先例），**不进 banned_creatives、不加 🚫**。这些副本若再被拒，立刻报告 owner、建议 DELETE。

#### 共同违规 DNA（重剪前必须逐条清掉；逐支脚本级清单见 `scripts/archive_ban_list.py`）

收益金额（「每週/每天 200-300 US」「一星期赚一千美金」——口播/字幕/道具纸板任一形式）·
学员成绩 / TP / 提款截图 BROLL · 「用别人的资金去赚属于自己的交易回报」·
「零本钱…交易期货」· 「proven works 公式 / copy paste 跟着做就会」

机器可读名单：`config/config.yaml` 与 `config.sg.yaml` 的 `compliance.banned_creatives`；
判定入口只有 `adbot.compliance.is_banned(name)`（子串匹配，忽略 🌟 / `HOOK：` / `重拍：` /
`拼接：` 前缀）。**任何建案 / 开回 / scale 脚本动手前必须先过这道闸。**

**🚫 标记（owner 2026-10-08「禁跑名单的 ad name 前面统一加 emoji 🚫」）：**名单上的每一支 ad 在
Ads Manager 里一律改名为 `🚫 <原名>`（SG 已由 `scripts/execute_mark_banned_sg_1008.py` 全部加上；
以后新进名单的素材、每一个副本都要加）。`adbot.compliance` 把 🚫 当禁跑标记：**名字带 🚫 的 ad
不论 yaml 名单有没有它，一律视为禁跑**；匹配时忽略 🚫（同 🌟），CPA join 也忽略。
看到 🚫 = 不开、不复制、不 resubmit；只能等重剪干净版以新名字进场。

**ad 层拆引信（2026-10-08 教训）：**9/23 只删了「自身状态=被拒」的 9 支，名单上其余副本仍在账户里，
其中 17 支 ad 层 ACTIVE、只被 campaign/adset 压住——10/8 10:21 有人按 campaign 整条开回，
`炒过那么多` 立刻上线 7 分钟。**禁跑素材必须在 ad 层 PAUSED**（`execute_ban_neutralize_sg_1008.py`），
不能只靠上层关着；开回任何载体前先扫它底下有没有禁跑 ad 上膛。

### 📋 运营规则（仍然有效，但全部让位于上面的禁跑名单）

- **Owner 手动关 = 定案（owner 2026-09-14「我手动关了的广告不要再开回了」）**：被 owner 手动
  关掉的 campaign / ad set / ad 一律不得自动或主动开回——**包括近期有成交的链**。guardian 的
  每小时自动复活已于 2026-09-14 退役（adbot-guardian.yml 只剩 workflow_dispatch）。唯一开回
  路径 = owner 明确点名。报告里可以*建议*开回，执行必须等 owner 的字。
- **Pause decisions belong to the CPL/CPA monitor only** (2026-09-10 起：MY 线 RM60 / SG 线
  RM95，花满 RM60 / RM142 才判；超线**先把预算载体降 30%**（TEMP，`kpi.cpl_soft_reduce`），同一
  周四周期内再犯才关；0-reg 花满门槛直接关；CPA hard-stop RM1,200；converting ads are
  CPA-rescued；`cpa.hold` 是 owner 点名的 hard-stop 豁免).
- **2026-10-25 收紧（owner「紧密看」，PR #82，取代上一条里的软降与周四归零）**：MY + SG 都改为
  `cpl_lookback: rolling_7d`（最近 7 天含今天，不再周四归零）· `cpl_soft_reduce: false`（超线直接关该 ad，
  不再先降 30%）· SG `cpl_min_spend_myr` 142 → **80**（owner：「我不是设定了 80 吗」）。
  **成交保护只认原位**（owner：「一定要是那个 campaign、那个 ad set 的那个 ad 曾经成交过，才要保护，而不是
  所有副本都保护」）——按素材名跨副本保护已取消。保护期（hold_ad_until）只在 owner 亲自点名时设。
- **老将门槛（owner 2026-11-06「1」，PR #87）**：10/16 起 ≥10 报名且 CPL ≤40 的 ad = 老将，周四窗口内要花满 **RM150**
  才判 CPL / 0 报名（其他 ad 照旧 RM60 / RM80）。起因：周四归零 + 周四到周日最贵，monitor 在 RM60–81 就关掉了
  DAY TRADING 的 korea（28 报名 CPL 28）、年纪大（17 报名 CPL 21）。日志 reason = `veteran_wait`。禁跑 / CPA 硬线不受影响。
- **开着的广告准入标准（owner 2026-09-20「以 30 day CPA 为标准」+「不希望开着的都是很久没
  成交/CPA 不合格的，新广告例外」）**：每支在跑的 registration ad 必须满足其一——
  ① 30 天 strict CPA ≤ RM960（>1,200 关；960-1,200 watch）；② 位置 ≤14 天（新广告例外，
  判决日 = 建立日+14）；③ 本位 30 天无单但**素材 7 天内有成交**（不算「很久没成交」）。
  盘面检查/清扫按此判（executor 模板 `scripts/execute_cpa_enforce2_0920.py`）；owner 当天
  点名开回的位不自动关，标 CONFLICT 交 owner 定。
  **前提：素材不在禁跑名单上——在名单上的，CPA 再好也不准开。**
- 🛑 **2026-09-23 起暂停「按 CPA 清扫在跑的广告」（owner:「现在跑着的，没被禁的，就不要关它」）**：
  MY 被封后 SG 是唯一投放资产，量本来就稀缺——**当前在跑且不在禁跑名单上的广告一律不关**，
  上面那套 30 天 CPA 准入标准只用来判断「要不要*开*新的位」和写报告，**不再作为关闭理由**。
  要关任何一支干净的在跑广告，必须 owner 明确点名。禁跑名单仍照常自动关（那是硬规则）。
  仍然自动生效的只剩 monitor 的基本护栏（CPL 超线先降 30%、0-reg 花满、CPA hard-stop
  RM1,200）——owner 若要连这些也停，改 `kpi` / `cpa` 配置即可。

---

## Proven angles (old account purchase data, Apr 1 – Jun 23 2026 — buyers, not just CPL)

Ranked by real course buyers / conversion (use this order when prioritising):

1. **不是怕交易** (35 buyers, RM148k — top volume) · 2. **我跟你讲** (25% conversion — most
efficient) · 3. **盖电脑·别盯盘** (11%) · 4. **不选 forex 不选黄金** · 5. **你敢吗** ·
6. **40 岁·收入单一** · 7. **FD·闲置资金** · 8. **怀疑者**.

⚠️ #1 **不是怕交易** and #5 **你敢吗** are on the ⛔ 禁跑名单 above (Meta-rejected) — the ranking is
historical data only; do NOT rebuild them. Reuse the *angle* with a fresh compliant creative instead.

- **Best-converting voice = personal, in-your-face direct address** (the「我跟你讲」voice).
- **Winning audiences (CPA/ROAS ~3x): Luxury Goods, Beer/Alcohol, Omakase/Wagyu** — affluent,
  mid-life, *already has capital*. Write to "make existing money work, principal untouched",
  not "escape poverty".
- **Avoid leading on** `不用看盘` / `街头突击采访` (cheap reach, weak conversion).
- ⚠️ Cheapest CPL ≠ best ad. `Travel` had the lowest CPL but the worst CPA — judge by
  purchases/ROAS, not CPL.

---

## 每周排程（2026-11-11 起：owner 手动，「我自己手动」）

**直播日（周三）关广告 / 周四开回 = owner 本人在 Ads Manager 手动做。不要假设有自动关开。**
- 实测（11/11）：adbot-weekly-off / weekly-on 两条 workflow 读的是 `config/config.yaml` = **已封的 MY 3.0**——
  11/4 weekly-off 报错「Ad account status is ineligible to manage ads」，weekly-on「no tagged ads to resume」。
  **MY 5.0 和 SG 都不在这个周期里**，周四 00:00 不会有任何东西自动开回。owner 11/11 选择不接到 MY 5.0，自己手动。
- 11/11 例子：owner 15:15（MY 5 个 campaign）/ 15:18（SG 4 个）在 campaign 层手动全关 = 定案；只有他本人开回。
- 周三下午看到被关的 campaign 是 owner 手动关的，不要去「修」；周三下午不判读当日数据。
- owner 若说「开回时顺便把 X 的 ad 层一起开」，只动 ad / ad set 层做准备，campaign 层留给他开。

## 新视频上线规则（owner 2026-11-10，取代上面「Copy style」里的固定下半段）

- **先 propose，owner approve 才建**：文案 + 建置 plan 一起给他看；他回「approve」才动手。
- **文案**：每支只给**一个**标题、一个 hook 的最佳版本，不给备选。开头两句写成完整句子（不要一行几个字地断开），
  第一、二句就要点出精准受众（有一笔钱 / 交易几年不稳 / 盯盘的上班族…）、试过什么、卡在哪里，然后痛点 → 解法 → 📍 课程 → ⏰ → 👇。
  参考马丁项目（martin-ads-MY / SG / CALIFORNIA）的写法：emoji 带节奏（✅ 列点、📍 课程、⏰ 名额、👇 报名），标题 🔴 开头。
  写完先自查敏感字眼（个人财务/年龄的断定、和 FD 利息比较的回报暗示、收益字眼）。
- **结构**：新视频测试用 **ABO**（CBO 只给要 scale 的赢家）。每个受众一个 campaign，里面每支视频一个 ad set，各 RM50/天。
  受众按 **Paid Student List 按国家的成交排名**选，不凭空建议 Broad。
- **Monitor**：名字含 `NEW VIDEO` 的 campaign 用 `kpi.campaign_overrides`——**RM80**（owner 11/11「不想那么快判死刑」，PR #89，原 RM50 / PR #88）：
  花满 RM80 才判；0 报名花满 RM80 就关；花满 RM80 后 CPL > RM80 就关。11/11 RM50 线一天关掉 30 支里的 22 支，其中 8 支有 1 个报名（部分是关后才回传）。
- **新广告不急着关（owner 11/11「新广告还没有跑出 learning phase，不急着关」）**：报告 / 建议里不要因为新广告前几天 0 报名或 CPL 偏高
  就提议关掉或排除——交给 monitor 的 RM80 规则判。11/12 00:00 owner 选 A：0 报名的新视频也全部开回（周四窗口归零后各自重新花满 RM80 才判）。
- **11/12 周四复盘（owner 本人破例「不要看周四窗口归零，看新视频从开始跑到现在」）**：按上线以来累计花费套 RM80 规则，
  owner「关 20 支」→ 留 10 支（MY News V2/V4/V5、MY Luxury V1/V2/V4、MY Broad V2、SG Broad V2/V4、SG Golf V1），
  SG Travel 新视频 5 支全关（`execute_nv_cut20_1112.py`）。这 20 支 = owner 决定关的，不得自动开回。
  累计结论：受众 MY News CPL 41 / MY Luxury 45 / SG Broad 66 好，MY Broad 117 / SG Golf 128 / SG Travel 268 差（落地页→报名仅 6–11%）；
  视频 V4 决定变少 CPL 43 最好，V3 越认真盯盘 150 / V5 不适合你 119 最差。
- **11/12 复盘其它定案**：周期（11/12–11/18）总预算上限 **RM6,250**（owner）；BROAD MY campaign RM275 → RM150（korea 10/29 起 43 报名只 1 单）；
  BUSINESS OWNER 年纪大、BROAD SG 照跑（11/11 场 2 单都来自这两个）。预算方案 owner 选「沒事繼續跑…monitor 會關掉一些廣告」：
  不暂停、不降预算（约 RM900/天），靠 monitor CPL 规则砍；周期累计过 RM5,500 时再报给 owner 问要不要收。
  **11/13 owner「我只看成绩」**（回应「改周一开回可省约 RM400」的建议）：只按成绩（报名 / CPL / 成交 · CPA）判断，
  不因预算提议改动作、到 RM5,500 也不问要不要收；周六 00:00 开回照原定。汇报成绩优先，花费 / 预计到周三只留最后一行。
  （11/12 22:15 说的「预计约 RM6,400」算少了——停 4 支实际只省周五一天约 RM200，不是 RM400；11/13 09:49 重算约 RM6,800。）
  **11/13 owner「OK」**：MY NEW VIDEO · Broad › Broad | MY 28+ · V2 · ad 120251840432100329（周四起 7 报名 CPL 14）
  「明天还稳」就把 ad set 120251840426800329 RM50 → RM60（+20%）。稳 = 11/13 全天 ≥1 报名且 CPL ≤30、周四起 CPL ≤30、三层 ACTIVE、预算仍 RM50；
  11/14 00:10 自动判（`execute_nv_broadv2_60_1114.py`，send_later trig_01W7kvNPoCMreWhxBJSmBnvE），不稳就不加。SG 11/13 判断：在跑 4 支都在线内，不调。
  **11/13 10:2x owner「👌🏼 广告先不动」**（回应「问题在出席不在 CPL」的建议：4 场 CPL 都 43–48，每学员成本 RM470–2,195）：
  这期除了周六两件已排程的事（00:00 开回 4 支、00:10 Broad V2 稳就 +20%，owner 再确认「照原定做」）之外不再改广告、不提加减建议；
  monitor 照常自动判。重点转到报名后的提醒 / Zoom link 流程（等 owner 给设定截图）。
  **11/13 10:14 owner 本人在 Ads Manager（activity log：Thelyin Siew）**：开回 BROAD MY | 1-1-5 | 1017 campaign + Broad | MY 28+ · freestyle: korea ·
  ad 120251456191090329（11/12 他「关」的，这次他本人开回 = 有效，在跑）；关掉 NEW VIDEO · Luxury Goods | 1-5-1 | 1110 campaign（120251840064210329）
  = 定案。→ 周六 00:00 开回脚本遇到 campaign 关着会跳过 Luxury V1/V2/V4，只开 News V5（不替他开 campaign）。MY 日预算 → RM585。
  monitor 对 BROAD MY korea 看到 0 原位成交（UTM 对不上；robust-UTM 是 10/29 起 1 单 / CPA RM1,747），所以不会触发 CPA 硬线，只按 CPL 判。
  **11/14 00:15 周六两件已执行**（排程迟到，我手动照 owner 已批的内容跑，排程随后停用）：News V5 · ad 120251840063080329 开回（回读 ACTIVE）；
  Luxury V1/V2/V4 因 campaign 被 owner 关着 → 跳过；Broad V2 ad set 120251840426800329 RM50 → RM60（11/13 全天 RM65 / 6 报名 CPL 11，周四起 CPL 12）。
  另：owner 11/13 22:06 本人把 SG NEW VIDEO · Broad › Broad | SG 28+ · V4 的 ad set 120250544545020521 RM50 → RM60。日预算 → 约 RM835（MY 645 / SG 190）。
  **11/14 owner「周一加」**（问「有没有需要加预算的？」后选我的方案）：**周一 11/16 00:05** 两支 MY 新视频各 +20%，各自周六+周日 CPL ≤30（≥1 报名）才加：
  News V4 · ad 120251840059300329 → ad set 120251840057130329 RM50 → RM60；Broad V2 · ad 120251840432100329 → ad set 120251840426800329 RM60 → RM72
  （`execute_nv_raise_1116.py`，send_later trig_012FRNoWMohGVbyStMNDifCY）。选周一的理由：上一场周一–周三报名出席 30%、周四–周日 4%。
  SG 不加（现有预算都花不完）；无成交或 CPA 太贵的（DAY TRADING korea、BROAD MY korea、News V5）不加。
  **11/16 00:06 已执行**：Broad V2 周六+周日 RM141 / 5 报名 CPL 28 → ad set 120251840426800329 RM60 → RM72（回读 RM72）；
  News V4 周六+周日 RM91 / 2 CPL 46 → 不加（仍 RM50）。日预算 → 约 RM847（MY 657 / SG 190）。
  **11/16 10:14 owner「关盖电脑和 BROAD MY korea」= 定案**（晨报：周日 BUSINESS OWNER RM148 / 0 报名、BROAD MY RM161 / 1；korea 10/29 起 CPA RM2,201）：
  BUSINESS OWNER › Business Owner | MY 28+ · 盖电脑 · ad 120251454701640329、BROAD MY › Broad | MY 28+ · korea · ad 120251456191090329 ad 层 PAUSED
  （`execute_close_bo_broadmy_1116.py`，回读 PAUSED）。两个 CBO（RM120 / RM150）已无在跑 ad。日预算 → 约 RM577（MY 387 / SG 190）。不得自动开回。
  ⛔ **11/17 教训（owner「有些星期四到现在的广告，cpl 便宜的被关了」）**：11/16 晨报我只列**周日单日**数字（BO 盖电脑 RM148/0、BROAD MY korea RM161/1），还写了「想关…跟我说」——但两支**周四起** CPL 33 / 35 都在线内 → 违反死忌 3（看数范围 = 周四到现在）和「广告先不动」。以后：关停 / 开回建议只能用周四起窗口；单日数字只当背景，**绝不配关停邀约**。
  11/16–17 CPL 飙高诊断（`report_cpl_spike_1117.py`）：不是关停造成的（各 campaign 自己的预算，关了不会把钱推给别人），而是整体投放变贵——MY CPM 111→169→203、链接 CTR 3.6%→2.7%、落地页访问成本 RM4→RM9.5、落地页→报名 11.6%→6.5%；SG CPM 253→530。11/17 11:40 monitor 按线关 News V2 · ad 120251840053010329（周四起 CPL 82）。
  **11/17 owner 三个决定（AskUserQuestion）**：① 照跑到周三 15:00（周三上午历来最便宜：MY 周三 CPL 10–26；周一到周三报名出席 30%）；② 版位这期不改（变贵主因 = Meta 把钱推到 Facebook 动态，MY 占比 15–18% → 42–51%、feed CPM 101–146 → 392–503；SG feed 67% / CPM 1,483；频次 1.1–1.5 不是看腻；多数 ad 质量排名 BELOW_AVERAGE_20/35）；③ 周四一起开：**11/19 00:01** 只开 BUSINESS OWNER › Business Owner | MY 28+ · 盖电脑 · ad 120251454701640329 的 ad 层（`execute_reopen_bo_gaidiannao_1119.py`，send_later trig_014pJDRYCWy8BhqoJDiohJJt），campaign 层留给 owner；BROAD MY korea 不开。owner 偏好：要他决定的事一题一题给、附我的推荐。
  **11/18 11:21–11:22 owner 本人在 campaign 层关掉全部 7 个 campaign**（MY DAY TRADING / NEW VIDEO · News / NEW VIDEO · Broad / BUSINESS OWNER / BROAD MY；SG BROAD SG / NEW VIDEO · Broad）——「花够钱了…这两天报名异常 我提早关了」= 定案，只有他开回。11/19 00:01 的盖电脑脚本只开 ad 层，要等他开 BO campaign 才跑。
  **11/18 复盘（`report_cycle_review_1118.py` / `report_cycle_trend_1118.py`）**：周期 RM7,028 / 145 报名 CPL 48（MY 4,823/119=41；SG 2,205/26=85），超上限 RM6,250 约 RM780。Register 每天报名 周四 30 · 周五 57 · 周六 22 · 周日 17 → 周一 4 · 周二 6 · 周三 4（真掉，非追踪）。历场：10/21 RM470/人 · 10/28 1,704 · 11/04 583 · 11/11 RM941（7 单）。有单（10/29 起 robust-UTM 原位）：BO 盖电脑 CPA 581、News V4 CPA 427、SG BROAD SG 年纪大 · ad 120250144813480521 CPA 685、用我的方法 1,185、BROAD MY korea 2,205；DAY TRADING（korea+年纪大）10/29 起 RM2,386 原位 0 单。⚠️ monitor 的成交比对比 robust-UTM 严：SG 年纪大 11/14 被当成 0 单、CPL 80.21 关掉（有单本应 CPA 保护）——修 monitor 比对待 owner 定。
  ⚠️ **11/13 机器人假报名（owner 11/18「好像被人针对，都是马来人」，`report_fake_regs_1118.py` / `report_placement_quality_1118.py`）**：Register 11/13 共 57 笔，**40 笔是机器人**（Experience 栏 = 名字打两次、电邮和名字无关；11/11 另 1 笔；11/14 起 0）。全部带 UTM Placement = Facebook_Mobile_Feed，分散在 11 个广告位置（BO 盖电脑 10 · BROAD MY korea 10 · NV Broad V2 4 · DT korea 4 · SG V4 3 · SG 我跟你讲 3 · News V4 2 · News V2 2 · DT 年纪大 1 · SG 用我的方法 1 · 已关的 Golf V3 1）= 真的点了 feed 广告、Meta 像素也算成报名（11/13 MY feed 34 报名 CTR 7.0%、SG feed 8 报名 CTR 10.7%）。**这期 CPL 被灌水**：MY 119 报名约 33 笔是假的 → 真 CPL 约 56；BO 盖电脑真实 3 报名 CPL 约 145（不是 33）、BROAD MY korea 12 报名 CPL 约 65。推测 Meta 因此把预算推进 FB 动态（11/16 起 42–51%）。版位成绩（10/29 起 Register）：Audience Network 28 报名 0 买家（CTR 7–15%）· FB Reels 83 报名 0 买家 · FB Mobile Feed 96 报名（41 假）5 买家。以后报告 / 复盘一律剔除 S1 假报名。
  **11/18 owner 对假报名的三个决定**：① Audience Network **不排除**（版位照旧）；② 盖电脑 11/19 00:01 **照原定开 ad 层**（知道真实 CPL 约 145，看的是那 1 单 CPA 581）；③ 报名页防机器人（reCAPTCHA / 隐藏栏位）**owner 团队自己处理**，不用我写步骤。
  **11/18 ~22:3x owner「等下 00:00 开完我今天 11:20am 左右关的广告」**：11/19 00:00 只在 campaign 层开回他 11/18 关的 7 个 campaign（`execute_reopen_campaigns_1119.py`，send_later trig_01S2kqdVTsnWfSo3Y2SwPTJp；有禁跑/被拒 ad 上膛的 campaign 不开）。ad / ad set 层不动：会跑的只有 DT 年纪大 + korea（CBO RM165）、News V4 / V5（各 RM50）、MY Broad V2（RM72）、SG Broad V4（RM60）≈ RM397；00:01 盖电脑 ad 层开后 + BO CBO RM120 ≈ RM517。BROAD MY / BROAD SG 底下没有开着的 ad，开了不花钱。
  **11/18 ~23:0x owner「你要确保有开到哦！有时候 campaign 开了，ad set/ ad 没有开到」**：00:00 脚本改成对 7 支应跑的 ad（含盖电脑）三层都确保 ACTIVE、读回 effective_status；原 00:01 盖电脑排程停用（并入 00:00）；01:00 再跑一次只读检查（trig_01VrQhJueSUm856uYQD2kRUp）确认 🟢 + 开始花钱。**以后凡是开回，都要读回 ad 的实际投放状态，不能只看 campaign 开关。**
  **11/18 ~22:5x owner 先说「有成交记录的都一起开」，随即撤回「这个成交不是 webinarkit 的，当我没说」**：`execute_reopen_sales_ads_1119.py` 只 dry-run 过、**没有排程、没有写入**。Paid Student List 11/18 新加的 12 行（10 行 Channel/Source/UTM 全空）**不是 Webinarkit 成交**——算每场成交 / 每学员成本时不能计入。00:00 开回 7 个 campaign + 00:01 盖电脑 ad 层照原定。
  **11/19 新周期（直播后）owner 决定（AskUserQuestion）**：① DAY TRADING 两支「两支都关」——Day Trading | MY 28+ · korea · ad 120251455974450329
  （10/29 起 RM1,584 / 35 UTM 报名 / 0 单）、年纪大 · ad 120251454717600329（RM850 / 22 / 0 单）10:57 ad 层 PAUSED（`execute_close_dt_1119.py`，回读 PAUSED）=
  owner 定案，不得自动开回；DAY TRADING campaign 仍 ACTIVE（CBO RM165）但无在跑 ad。② owner 10:55 本人在 campaign 层关掉 SG BROAD SG、SG NEW VIDEO · Broad
  （含 V4 · ad 120250544546540521）和 MY BROAD MY = 定案；随后选「SG 先全停，年纪大也不开」——SG 0 支在跑，SG 年纪大 · ad 120250144813480521 不开。
  ③ monitor 成交比对照修 → **PR #93**（报名表 UTM 原位成交 ∪ Paid 行自带 UTM，按 Paid 行去重；待 owner 看过再合并）：实测 News V4 0→1 单（CPA 458）、
  SG 年纪大 0→1（685）、BROAD MY korea 0→1（2,582）。在跑：MY 4 支（BO 盖电脑 CBO RM120、NV Broad V2 RM72、News V4 / V5 各 RM50）≈ RM292/天。
  11/18 场成交 11/19 早上还没入 Paid 表（webinar_nov18 只有 11/12 一笔 bank transfer）。11/18 Register 40 笔，0 机器人（多为周三回头报名）。
  **11/19 11:4x owner「先修好 PR #93，一定要看完 campaign、ad set、ad」→ 收紧后「合并」**：报名表比对与 Paid 比对用同一把严格的 key
  （campaign 只忽略「| 1-x-y |」 › ad set › ad 名字一字不差，只忽略 🌟/🚫/大小写/空格），每笔成交只认买前**最后一次**报名的位置，按 Paid 行去重。
  逐笔核对（`report_pr93_audit_1119.py`）60 天 60 笔：认到的全部三层 ✅，没有一个 key 落在两支 ad。PR #93 已 squash 合并（52a0ee4），
  合并后 main 上 dry-run：News V4 CPA=459(1 sale)、BO 盖电脑 740(1 sale)，无报错。
  **11/19 11:50 owner「可以开。只是要确保现在的都是带去 webinarkit 的广告」**：SG BROAD SG › Broad | SG 28+ · 年纪大 · ad 120250144813480521
  三层开回（BROAD SG campaign 只有它一支，CBO RM130；`execute_reopen_sg_laonian_1119.py`，回读 ACTIVE）。两账户在投放 5 支，campaign 全部带 (Webinarkit)。
  日预算 ≈ RM422（MY 292 / SG 130）。SG NEW VIDEO · Broad 仍是 owner 关的，不开。**以后开任何广告都要确认 campaign 名前面有 (Webinarkit)。**
  **11/19 复盘 11/12–11/18（owner「新广告是不是不给力…才一位，而且还是以前的广告报名的」，`report_cycle_deep_1119.py`）**：
  11/18 场 Paid 有电邮电话的 2 笔都是**旧名单**（7/19 SG INVESTMENT、9/14 BROAD MY 25+ 旧广告进来，11/18 用不带 UTM 的链接重新报名）→
  本周 Webinarkit 广告 91 真报名 0 单。新旧素材真 CPL（去机器人）MY 68 vs 59、SG 143 vs 184，这一场都 0 单 → 不是新视频特别差。
  真正差别 = 报名落在哪天：广告真报名 周四–日 / 周一–三 = 11/04 42/32（9 单）· 11/11 48/52（6 单）· 11/18 **81/10**（广告 0 单）；
  11/11 出席 周四–日 4% vs 周一–三 30% → 11/18 估计只有约 6 个广告报名进场。最近三场 17 笔可对上成交：旧名单 10、新名单 7（首报名即 Webinarkit 广告 4：
  BO 盖电脑、BO 年纪大、SG BROAD SG、News V4）。⚠️ DT korea 的报名表 UTM ad 名「Video：freestyle korea」≠ Meta「freestyle: korea」，严格比对认不到（已关）。
  owner 对「周五–日降 30%、周一起加」选 **「不变」**：照 RM422/天跑到周三，monitor 照判。待 owner：11/18 Webinarkit 出席名单 CSV、提醒 / Zoom link 设定截图。
  **11/19 14:1x owner「我们把 40 个机器人报名的假象数字移除掉」+「这一场广告费控制（花到星期三 3PM）在 RM6000 硬规矩。如果提早花完就关广告」→「合并」= PR #94（e257e5d）**：
  ① `spend_cap`（两个 config）：monitor 每 20 分钟加总 MY 5.0 + SG 自 11/19 00:00 MYT 起的花费，到 **RM5,950**（6,000 − 缓冲 50）就在 **campaign 层**
  关掉该账户所有 ACTIVE campaign、跳过 CPL 判定（日志 `SPEND CAP` / `CAP-PAUSE`，reason `spend_cap`）；11/25 15:00 后不动作。到线后周三 15:00 前
  owner 手动开回也会被再关——要例外 = 调高 cap_myr。读不到花费那一次跳过、下一次再查。合并后 main dry-run：周期花费 RM426（两边一致）。
  ② `kpi.exclude_bots: true`：报名表 S1 机器人从每支 ad 的 Meta 报名数扣掉（周四窗口 + 老将判定，严格 campaign › ad set › ad）。
  影响：BO 盖电脑 · ad 120251454701640329 去掉 10 个机器人后 10/16 起 12 报名 CPL≈60 → **不再是老将**（RM150 宽限没了），周四起 CPL 85 超线但
  1 单 CPA ~RM764 受成交保护 → 不关。按 RM1,200 硬线，它 60 天花费再加约 RM440 仍只有 1 单就会被 monitor 关（既有规则）。
  **以后每个周期的上限要 owner 重新给数字，并改 spend_cap 的 start / end / cap_myr。**
  **11/19 14:4x owner「day trading（webinarkit）里有什么需要值得开的吗？没有的话，campaign 就关掉」+「旧 1008 那 3 支开着的 ad 关掉」= 定案**：
  DT 1017 里 5 支 ad 全关、上线以来约 RM3,900 原位 0 单（年纪大 1,092/41 · korea 1,783/57 · 盖电脑 105/0 · 用我的方法 646/13 · 🚫赚美金 296/9；`report_dt_worth_1119.py`）
  → campaign 120251454713670329 关掉（`execute_close_dt_campaign_1119.py`，回读 PAUSED）。旧 STOCKBLOOM | DAY TRADING | 1-1-5 | 1008（campaign 120251329144280329，
  已关、非 Webinarkit）里 ad 层还开着的 3 支——盖电脑 · ad 120251329149060329、年纪大 · ad 120251329157060329、freestyle korea · ad 120251329160210329——
  ad 层 PAUSED（`execute_close_dt1008_ads_1119.py`，回读 PAUSED，1008 里 ad 层开着的 = 0）。都不得自动开回。
  同一轮 owner 质疑「为什么要加 News V4？」：News V4 唯一一单 = Paid 第 834 行 11/12 银行转账（11/11 经 News V4 报名 11/11 场、11/12 再无 UTM 报名 nov18）；
  这周它 RM37/0 报名 → 加预算建议**收回**；「V4→Business Owner、年纪大→News」新组合建议也收回（两支在 MY 的成交成本 RM1,500–2,100）。预算不变、无新建。
  **11/19 owner 新建法测试（「一个一个来」）· 第 1 个 = 两个 1-1-3（owner「两个 1-1-3…Broad MY 28+，预算 RM100/天，建好后是 PAUSED」+ 分组「按成绩分」）**：
  6 支素材（10/29 起有单 / 低 CPL，`report_top_creatives_1119.py`；post 链接全核对 = webinarkit-register-wed，`report_post_links_1119.py`）。
  15:39 建好（`execute_build_113_1120.py`，复用原 ad 的 creative = 同一个 Webinarkit post + 同 url_tags；SG 的用我的方法 post 在 MY 新建 creative 1506221654740169）：
  ① (Webinarkit) STOCKBLOOM | BEST CPA · Broad | 1-1-3 | 1120 · campaign 120251993979260329 · CBO RM100 · PAUSED › Broad | MY 28+ ·
     V4 决定变少 ad 120251993980970329 · 年纪大 ad 120251993983160329 · 盖电脑 ad 120251993984490329；
  ② (Webinarkit) STOCKBLOOM | LOW CPL · Broad | 1-1-3 | 1120 · campaign 120251993985380329 · CBO RM100 · PAUSED › Broad | MY 28+ ·
     korea ad 120251993988780329 · V2 炒了五年 ad 120251993989200329 · 用我的方法 ad 120251993990070329。
  ad set / ad 已 ACTIVE（审核中），只等 owner 开 campaign。owner「跟新视频一样 RM80」→ PR #95（aa37b2c）`kpi.campaign_overrides` 加 `match: "1-1-3 | 1120"`（RM80/80/80）。
  **15:53 owner 本人（Power Editor）开了这两个 campaign**，同时两个 ad set 版位去掉 Instagram Explore（受众仍 Broad MY 28+）。6 支 ad Meta 15:41–15:45 已过审。
  → 在跑 MY 4 + 6 + SG 1 = 11 支，日预算 ≈ RM622（MY 492 / SG 130）。
  **第 2 个建法 CBO**：owner 先要「怎么判断好的受众」（`report_audiences_1119.py`：标准 = ①成交/CPA ≤1,200 ②报名→成交率 ③花够 ~RM1,200 才判 0 单 ④4 月起 Paid 历史 ⑤CPL 只看量；
  10/29 起 MY Luxury CPA 1,010 / 7.7%、BO 1,258 / 5.6%、News 1,513；MY Broad CPL 55 但 1.4%、CPA 4,050 = 陷阱）→ owner 选「Luxury + Beer + Omakase」。
  16:00 建好（`execute_build_cbo_1120.py`）：(Webinarkit) STOCKBLOOM | CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · campaign 120251995650640329 · CBO RM150 · PAUSED，
  3 个 ad set（Luxury Goods / Beer / Omakase | MY 28+，兴趣硬锁 28–65）× 3 支 BEST CPA ad（V4 · 年纪大 · 盖电脑，复用原 creative）。
  ⚠️ 11/10 的「Luxury Goods」兴趣里已混了酒类 + 日料（41 个兴趣）→ 改用 MY 3.0 纯 luxury 的「LUXURY GOODS 30-55 | 0910 › Luxury Goods 30-55」(120248787849960575)，三组不重叠。
  owner「跟 1-1-3 一样 RM80」→ PR #96（d53b917）`match: "1-3-3 | 1120"`（RM80/80/80）。
  **SG 1-1-3**：owner 先选 Purchase LAL 5% SG，随即改「我觉得还是 broad 吧！让 meta 自己挑对的人报名」（LAL 版没写也没建）。16:06 建好（`execute_build_sg113_1120.py`）：
  (Webinarkit) [SG] STOCKBLOOM | BEST · Broad | 1-1-3 | 1120 · campaign 120250705800700521 · CBO RM80 · PAUSED › Broad | SG 28+（Advantage+，建议 28–65，模板 SG BROAD SG 1030）·
  决定变少 ad 120250705802880521（MY News 有成交的 post，新建 SG creative 2674375702989899）· 年纪大 ad 120250705803610521（SG post）· 用我的方法 ad 120250705804890521。
  SG 一般规则本来就是 RM80/80/80，不用加 override。跟在跑的 SG BROAD SG 年纪大同受众（owner 知道会互抢）。
  **SG 第 2 个建法 CBO**（owner「SG 那边建 第二个建法」→「Purchase LAL + Investment + Luxury」）：16:20 建好（`execute_build_sgcbo_1120.py`）
  (Webinarkit) [SG] STOCKBLOOM | CBO · LAL INVEST LUX | 1-3-3 | 1120 · campaign 120250705919180521 · CBO RM100 · PAUSED，3 个 ad set：
  Purchase LAL 5% | SG 28+（来源 = 出过单的 1017 LAL 组 120249918199040521，不是 10/26 ALL LANG）· Investment | SG 28+（WINNERS 1020 交易/投资兴趣）·
  Luxury | SG 28+（SG LUXURY GOODS 1017，纯 luxury）× 决定变少 · 年纪大 · 用我的方法（SG creatives）。SG 规则 RM80，不用 override。
  **owner「MY CBO 预算 100 · SG 1-1-3 也是 100」**：16:3x 执行（`execute_budget_tests_1119.py`，回读 RM100 / RM100，仍 PAUSED）。
  **owner「SG 1-1-3 应该还有一个才对呀」→「建」**：16:51 建好（`execute_build_sg113b_1120.py`）(Webinarkit) [SG] STOCKBLOOM | LOW CPL · Broad | 1-1-3 | 1120 ·
  campaign 120250706566080521 · CBO RM100 · PAUSED › Broad | SG 28+ · korea ad 120250706569340521 · 炒了五年 ad 120250706569810521 · 盖电脑 ad 120250706571120521
  （MY 那三个 Webinarkit post，SG 新建 creative）。⚠️ korea / 盖电脑 11/05 在 SG 有旧副本被拒——若被拒立刻报告、建议 DELETE、不申诉。
  owner：「有些我可以安排在周六 / 周日开。你等下，再建议我吧」→ 全部建完后给开启时间建议。
  **owner「先不要建，等周日，你再问我」**：第 3 个建法起暂停；原排周日 11/22 10:30 再问——**owner 11/19 17:3x「取消」**（send_later 已删）：第 3 个建法起不再主动问，等 owner 自己提。
  owner 打算自己检查并开 4 个 PAUSED（MY CBO、SG 1-1-3 ×2、SG CBO）：全开后日预算 ≈ RM1,022（MY 592 / SG 430）。
  **owner 先选「方案 B，我排程自动开」（周六 MY CBO + SG 1-1-3 BEST、周日 SG CBO），17:1x 改主意「sg 我会先开 2 个 1-1-3，因为 sg 现在没有什么 campaign 在跑」**：
  WK 本人开了 SG 1-1-3 BEST · campaign 120250705800700521 + SG 1-1-3 LOW CPL · campaign 120250706566080521（17:1x 读回 6 支 ad 实际 ACTIVE）。
  接着「周六你看看到时候的成绩和预算，建议和问我要不要开 MY CBO SG CBO」→ **自动开启排程全部取消**（4 个 send_later 已删）。
  **周六 11/21 10:30** send_later（trig_01JnjKLdEHMsfsDBG1HeVPSS）：看**全部在跑的广告**的周四起成绩（owner「不是只给我 4 个 1-1-3 而是全部在跑的广告」）+ 周期花费推到周三 15:00，一个一个问 MY CBO · campaign 120251995650640329、
  SG CBO · campaign 120250705919180521 开不开；WK 说开才跑 `execute_open_tests_1121.py`（MY CBO）/ `execute_open_tests_1122.py`（SG CBO）——只开 campaign 层、读回每支 ad、
  有被拒 / 禁跑 ad 或周期花费已到 RM5,950 就拒绝。在投放日预算 → 约 RM822（MY 492 / SG 330）；照这样到周三 15:00 约 RM5,350。
  ⚠️ MY CBO + SG 1-1-3 + SG CBO 全开 ≈ RM950/天 → 约周三早上碰 RM5,950 上限被 monitor 全关（已告知 owner）。⚠️ 用我的方法、盖电脑、korea 11/05 有旧副本被拒（owner 例外 C）——这次若被拒，立刻报告、建议 DELETE、不申诉。
  **11/19 ~21:00 owner「CPL 都太高了，要做点什么」→ 选「MY 拿掉 AN」**（`report_cpl_now_1119.py`：MY 当天 AN RM135 = 26% / 0 报名；10/29 起 AN 28 报名 0 买家）。
  ⛔ **教训（我搞砸）**：`execute_my_drop_an_1119.py` 用 API 改版位——v21 API 读不到 owner 在 Ads Manager 设的版位排除（显示成自动版位），我写成明确版位后：
  23:38 实际写进 9 组（owner 叫停时已执行），顺带拿掉 WhatsApp Status / IG Explore home、还把 4 组原本没有的 IG Explore 打开，并让 9 组所有 ad（含 BO 里关着的 🚫 赚美金）重新送审。
  owner「你刚改的都复原」→ 23:44 `execute_my_restore_placements_1119.py` 写回不指定版位，但 IG Explore 变成全开（API 表达不了「关 Explore 留 Explore home」）→
  **owner 00:05–00:11 本人在 Ads Manager 手改**：9 组（BO、NV Broad V2、News V4/V5、MY 1-1-3 BEST/LOW CPL、MY CBO 3 组）= facebook + instagram + whatsapp + threads，
  无 Audience Network、无 IG Explore（留 Explore home），并取消「Allow limited spending to excluded placements」（勾着时被排除的版位仍会花约 5%/个）。
  核对用 META MCP 读 adset targeting（新版 API 看得到 publisher_platforms）。审核：全部重新过审，无被拒（🚫 赚美金 审完 Inactive）。SG 没改（SG 11/19 唯一报名来自 AN）。
  **以后版位一律 owner 在 Ads Manager 改；我不用 API 写版位**（只读核对）。
  **11/20 00:1x owner「不关」**：SG BROAD SG › Broad | SG 28+ · 年纪大 · ad 120250144813480521 周四起 RM122 / 1（CPL 122 > 80）但 1 单 CPA ~RM780 = SG 唯一有单 → 照跑；
  monitor RM1,200 CPA 硬线约再花 RM420 无第 2 单会自动关。
  **11/20 00:2x owner 本人在 SG BROAD SG（campaign 120250144810670521，CBO RM130 不变）开回 4 支「开完试试看」= 有效**：
  用我的方法 · ad 120250144813920521、我跟你讲 · ad 120250144814180521、不选 forex 不选黄金 · ad 120250144812470521、freestyle: korea · ad 120250144811900521
  （+ 原本在跑的年纪大 · ad 120250144813480521，5 支都 ACTIVE）。korea / 用我的方法 / 不选 forex 在 SG 有 11/05 被拒的旧副本（例外 C）——被拒立刻报告、建议 DELETE。
  用我的方法 60 天 RM1,185 / 1 单 → 再花约 RM15 无第 2 单会被 monitor CPA 硬线关；owner「照规则，让 monitor 关」= 不加 cpa.hold，被关后不得自动开回。
  **随即 owner「我关掉三个吧」= 定案**：用我的方法 · ad 120250144813920521、不选 forex · ad 120250144812470521、korea · ad 120250144811900521 ad 层 PAUSED（owner 本人，读回 PAUSED）。
  BROAD SG 在跑剩 年纪大 · ad 120250144813480521 + 我跟你讲 · ad 120250144814180521（CBO RM130）。
  **11/20 owner「你要来干嘛呢？你是负责广告而已」**：不再索取 Webinarkit 出席名单 CSV、报名后提醒 / Zoom link 设定截图；晨报 / 盘中检查不再问。只管广告。
  **11/21 owner「华语」**（我 11:47 汇报误用英文）：所有汇报 / 回复 / AskUserQuestion 一律用华语（简体中文），不用英文。
  **11/20 ~10:3x owner「sg 的很贵，都没有什么 leads」→「照跑，交给 monitor RM80」**：SG 周四起 RM432 / 1（CPM 190–320 ≈ MY 2 倍；37 LPV → 1 报名 ≈ 3%，上期 8–28%）。
  两个 SG 1-1-3 RM187 / 0（korea · ad 120250706569340521 已被 monitor 按 RM80 关），其余照跑到各自 RM80 由 monitor 判；BROAD SG 照跑。
  **11/20 ~10:2x–10:3x owner「因为 29/10 - 4/11 的成交不错（10人），所以我会开回 MY & SG 那段期间跑到不错的广告」→「我都开好了」**（owner 本人开回 = 有效，
  这些位置离开「owner 关 = 定案」名单；`report_live_budget_1120.py` 10:38 读回）：
  MY 开回 BROAD MY / BUSINESS OWNER / DAY TRADING / LUXURY MY / WINNERS MY 1022 的 9 支（BROAD MY korea · ad 120251456191090329、用我的方法 · ad 120251456458520329；
  BO 用我的方法 · ad 120251456457820329、年纪大 · ad 120251454702680329；DT korea · ad 120251455974450329、年纪大 · ad 120251454717600329；LUXURY 盖电脑 · ad 120251454697280329；
  WINNERS MY korea · ad 120251533795060329、盖电脑 · ad 120251533792260329），BO / BROAD MY / DT 的 CBO 现在都是 RM100；
  SG 开回 PURCHASE LAL 5% 1017（CBO RM60：用我的方法 · ad 120249918410030521、我跟你讲 · ad 120249918410840521）、TRAVEL SG 1030（CBO RM100：年纪大 · ad 120250144816380521）、
  WINNERS 1020（Investment › 用我的方法 · ad 120249964899250521 RM80、LAL 5% › 盖电脑 · ad 120250008788460521 RM65）。🚫 赚美金副本全部仍 ad 层 PAUSED；开着的 campaign 里 0 支禁跑 / 被拒 ad 上膛。
  **10:40 monitor 按 CPA 硬线关掉 3 支刚开回的** → owner「保护这两支到周三」+「三支都保护，合并后开回」→ **PR #97（dc0b15f）`cpa.hold_ad_until`**（只认 ad ID、到期自动失效、CPL 规则照判）：
  MY BROAD MY korea · ad 120251456191090329（60 天 CPA 2,584 / 1 单）、BO 年纪大 · ad 120251454702680329（1,646 / 1）、SG PURCHASE LAL 用我的方法 · ad 120249918410030521（1,206 / 1）都到 11/25；
  10:45 ad 层开回（`execute_reopen_cpa_hold3_1120.py`，回读三层 ACTIVE），main dry-run 三支 = `cpa_manual_hold`。
  在投放日预算 **RM1,425（MY 760 / SG 665）**；周期 11/19 起 RM1,312 → 照这个预算约 **周一 11/23 17:00 碰 RM5,950**，monitor 会在 campaign 层关掉两个账户全部 campaign 到周三 15:00。
  **11/20 ~11:xx owner「现在广告的规矩是什么？…首要目的：降低 CPL，拿到名单，报名的人都要是对的人」**：
  ① 我发现 PR #97 的保护**没有**让 CPL 照判（`combined_decision` 先回硬线、保护再改成留）→ 认错，死忌 4；**PR #98** 修（保护只免硬线）。
  ② owner「照建议」= 成交保护加上限 `cpa.rescue_max_x: 1.5`（CPL > 线×1.5 或 0 报名花到门槛×1.5，有成交也关；reason `cpa_rescue_over_cap`），并进 PR #98。
     分支 dry-run（11:33）：只有 SG BROAD SG › Broad | SG 28+ · 年纪大 · ad 120250144813480521（RM167/1，CPL 167 > 120）会关；BO 盖电脑 CPL 68、News V4 RM81/0 留。
     **owner「合并」→ PR #98 squash 合并（1372028）**；main dry-run 11:47：SG 年纪大 `cpa_rescue_over_cap` 会关，BO 盖电脑 6 报名 CPL 56 在线内，News V4 / 三支 CPA 保护留。
     **12:00 live monitor（1372028）已关 SG BROAD SG 年纪大 · ad 120250144813480521**（RM176 / 1，CPL 176，`cpa_rescue_over_cap`）= 新规则执行，不得自动开回；MY 0 支关。BROAD SG 里 我跟你讲 · ad 120250144814180521 照跑。
  ③ owner 提议 SG + 全部测试 campaign 改 RM60 门槛 / RM60 线（「没办法接受 CPL 整体超过 RM60」）并请我反驳 → `report_line_backtest_1120.py`（真实每小时数据，三期，扣机器人）：
     RM60 比 RM80 提早关掉的那一段 = RM1,546 / 42 真报名，CPL 37（比这些广告整体 65 便宜）→ 拿掉后 CPL 65 → 77。整体真 CPL：11/05–11/11 MY 41 / SG 60 / 合计 47；
     11/12–11/18 MY 46 / SG 74 / 合计 52（门槛与现在相同）；11/19–11/20 11:31 MY 86 / SG 504 / 合计 121。**owner「门槛维持 RM80」= 定案**
     （MY 一般 60/60、SG 80/80、测试 campaign 80/80 不变）。
  **11/20 12:0x owner「查一下这一期 CPL 为什么到 121」**（`report_cpl_why_1120.py` / `report_cpl_why2_1120.py` / `report_learning_1120.py`，同样经过时间 周四 00:00→周五 12:00）：
  这一期 RM1,564 / 15 报名 = CPL 104（11:31 的 121 是 Meta 报名还没回传完）vs 10/29 期 56 · 11/05 期 53（11/12 期有机器人不比）。追踪正常（Meta vs 报名表 11/19 MY 10/8、11/20 3/3）、CPM 正常、0 机器人。
  ① SG 最大：RM588 / 2（CPL 294），无 AN 的落地页→报名 3.3%（30 LPV→1）vs 13.6% / 22.0%；② MY 无 AN = CPL 63（= 11/05 期）、落地页→报名 12.3% 正常，
  多出来的是 11/19 AN RM153 / 39 LPV / 0 报名；③ 11/20 00–10 时 MY RM297 / 34 LPV / 1 报名——5 组 00:05–00:11 重大修改（我 23:38 API 改版位 + owner 手改）后回学习期；
  11/20 才开始投放的 7 支（owner 开回）RM103 / 5 LPV / 0。**owner 12:02 SG 8 组 + 12:04 MY 4 组拿掉 Audience Network、12:05 SG BEST 1-1-3 / LOW CPL 1-1-3 / TRAVEL SG CBO RM100 → RM80**
  （Power Editor，owner 本人 = 有效；这 12 组学习期重置、ad 重新送审，12:11 查 0 被拒 0 审核中）。日预算 → **RM1,365（MY 760 / SG 605）**，仍约周一 17:00 碰 RM5,950。
  ⚠️ ops.sh 不能同时跑两个（会抓错 run 的日志）。
  **11/20 12:2x owner「你再帮我盯紧一点」**：盘中检查改成**每小时 10:47–23:47 MYT**（trig_01KLefTqUatTBvX1135EcxPX，原 14/17/20/23 点）+ 09:52 晨报照旧；
  每次跑 `scripts/report_watch_hourly.py`（monitor 自己的判定逐支列、门槛/线、下一轮会关谁、被拒、学习期重置、报名表 vs Meta、机器人、预算 + 上限推算、ALERTS）
  + monitor 日志 + activity log。有事才报（monitor 关了什么 / 被拒 / 人为改动 / 下一轮会关 / 新 ALERTS），没事一行。只读，不替 owner 动广告。
  **11/20 17:1x owner「频密一点汇报我」**：排程器最短间隔 1 小时（30 分钟被拒，不绕过），改成**每小时 :47、07:47–00:47 MYT 每次都发简短汇报**（不再只有一行）：
  上次以来新报名、今天花费 / 报名、周四起 CPL、monitor 关了什么、下一轮会关 / 接近门槛、被拒、人为改动、ALERTS、最后一行在跑支数 / 日预算 / 周期花费。
  **11/20 15:01 monitor 按 SG 0 报名门槛 RM80 关**：WINNERS › Investment | SG 28+ · 用我的方法 · ad 120249964899250521（RM81.63 / 0，60 天 0 单）、
  WINNERS › LAL 5% · 盖电脑 | SG 28+ · 盖电脑 · ad 120250008788460521（RM82.79 / 0，60 天 0 单）= 规则正确（owner 早上开回的两支），不得自动开回。SG 在跑 10 支、日预算 → RM1,220（MY 760 / SG 460）。
  **16:13 owner 本人（Power Editor）关掉 SG WINNERS | 1-8-8 | 1020 campaign（120249964890710521）= 定案**（里面两支 15:01 已被 monitor 关）。
  **16:40 monitor 按 MY 0 报名门槛 RM60 关 LUXURY MY › Luxury | MY 28+ · 盖电脑 · ad 120251454697280329**（RM60.37 / 0，60 天 0 单）= 规则正确；LUXURY MY campaign（CBO RM60）已无在跑 ad。
  **17:12 owner 本人（Power Editor）关掉 LUXURY MY | 1-1-5 | 1017 campaign（120251454680840329）= 定案**（里面已无在跑 ad，日预算不变）。
  **18:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] PURCHASE LAL 5% | 1-1-5 | 1017 › Purchase LAL 5% | SG 28+ · 用我的方法 · ad 120249918410030521**（周四起 RM81.96 / 0，`zero_results_over_min_spend`；60 天 CPA 1,288 / 1 单）= 规则正确（hold_ad_until 只免 CPA 硬线，PR #98），不得自动开回。同 campaign 的 我跟你讲 · ad 120249918410840521 照跑，CBO RM60 不变。
  **19:20 monitor 按 SG 0 报名门槛 RM80 关 [SG] TRAVEL SG | 1-1-2 | 1030 › Travel | SG 28+ · 年纪大 · ad 120250144816380521**（周四起 RM86.56 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回；TRAVEL SG campaign（CBO RM80）已无在跑 ad。日预算 → RM1,080（MY 700 / SG 380），约周二 11/24 08:00 碰 RM5,950。
  **19:5x owner「有没有要我做决定的，要关的？」→ News V4 选「交给 monitor」**：NEW VIDEO · News › News | MY 28+ · V4 · ad 120251840059300329 周四起 RM89.67 / 0 报名、60 天 CPA 517 / 1 单（`cpl_high_but_cpa_ok`）→ 不手动关，照 rescue_max_x 上限花到 RM120 仍 0 报名由 monitor 关。下一题待问：3 支 60 天 0 单的老将（WINNERS MY 盖电脑 · ad 120251533792260329、DT korea · ad 120251455974450329、DT 年纪大 · ad 120251454717600329）RM150 宽限——等它们过 RM60 仍 0 报名再问 owner 要不要提早关。
  **21:40 monitor 按线关 LOW CPL · Broad | 1-1-3 | 1120 › Broad | MY 28+ · 用我的方法 · ad 120251993990070329**（周四起 RM80.01 / 1，CPL 80.01 > 线 80，`cpl_over_threshold`，60 天 0 单）= 规则正确，不得自动开回；同 campaign 的 korea / 炒了五年照跑，CBO RM100 不变。
  **22:00 monitor 按 MY 0 报名门槛 RM60 关 WINNERS MY | 1-6-6 | 1022 › Broad · korea | MY 28+ · freestyle: korea · ad 120251533795060329**（周四起 RM61.84 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回。日预算 → RM1,030（MY 650 / SG 380），约周二 11/24 11:30 碰 RM5,950。
  **22:5x owner「现在关」= 定案**（22:47 汇报后 AskUserQuestion）：WINNERS MY | 1-6-6 | 1022 › Broad · 盖电脑 | MY 28+ · 盖电脑 · ad 120251533792260329（周四起 RM67.54 / 0，60 天 0 单，老将 RM150 宽限中）ad 层 PAUSED（`execute_close_winners_gdn_1120.py`，dry-run → 执行，回读 PAUSED）；该 ad set（RM50）已无在跑 ad。不得自动开回。日预算 → RM980（MY 600 / SG 380）。DT korea（RM62 / 1）/ DT 年纪大（RM42 / 0）仍在老将宽限内，过 RM60 仍 0 报名再问。
  **23:0x owner「如果 campaign 里 ad set 都关完了，请帮我把 campaign 也关掉」= 常设规则**：`execute_close_empty_campaigns_1120.py`（两账户扫所有 status=ACTIVE 的 campaign，0 支「ad ACTIVE 且 ad set ACTIVE」的 ad → campaign 层 PAUSED；ad / ad set 不动；PAUSED 的 campaign 不碰）。dry-run → 执行，关了 2 个（回读 PAUSED）：WINNERS MY | 1-6-6 | 1022 · campaign 120251533789970329、[SG] TRAVEL SG | 1-1-2 | 1030 · campaign 120250144814410521。其余 12 个 ACTIVE campaign 都还有在跑 ad。以后每小时汇报若有 ad 被关，先 dry-run 这支脚本，有 EMPTY 就关并在汇报里写（trig_01KLefTqUatTBvX1135EcxPX 已加第 4 步）。日预算不变（空 campaign 本来就不花）。
  **23:00 monitor 按线关 [SG] BEST · Broad | 1-1-3 | 1120 › Broad | SG 28+ · 决定变少 · ad 120250705802880521**（周四起 RM80.13 / 1，CPL 80.13 > 80，`cpl_over_threshold`，60 天 0 单）= 规则正确，不得自动开回；同 campaign 还有 用我的方法 / 年纪大 在跑（空 campaign 检查 0 个）。
  **11/21 夜里 monitor 关了 3 支（都 60 天 0 单，规则正确，不得自动开回）**：01:20 [SG] BEST · Broad | 1-1-3 | 1120 › Broad | SG 28+ · 用我的方法 · ad 120250705804890521（RM82.44 / 1，CPL 82.44 > 80）；
  03:20 BUSINESS OWNER | 1-1-5 | 1017 › Business Owner | MY 28+ · 用我的方法 · ad 120251456457820329（RM60.11 / 1，CPL 60.11 > 60）；07:40 [SG] PURCHASE LAL 5% | 1-1-5 | 1017 › Purchase LAL 5% | SG 28+ · 我跟你讲 · ad 120249918410840521（RM83.32 / 0）。
  **07:5x 常设规则关空 campaign**：[SG] PURCHASE LAL 5% | 1-1-5 | 1017 · campaign 120249918198320521（CBO RM60，dry-run → 执行，回读 PAUSED）。日预算 → RM920（MY 600 / SG 320）。
  **08:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] NEW VIDEO · Broad | 1-5-1 | 1110 › Broad | SG 28+ · V4 · ad 120250544546540521**（周四起 RM81.06 / 0，60 天 0 单）= 规则正确，不得自动开回；**08:5x 常设规则关空 campaign** [SG] NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120250544490730521（ABO，回读见当次日志）。日预算 → RM860（MY 600 / SG 260）。
  **11/21 10:12 / 10:18 Meta 拒审 SG 两支（Meta 未给原因；activity log：之前无人修改）**：[SG] LOW CPL · Broad | 1-1-3 | 1120 › Broad | SG 28+ · 炒了五年 · ad 120250706569810521、[SG] BROAD SG | 1-1-5 | 1030 › Broad | SG 28+ · 我跟你讲 · ad 120250144814180521（`report_rejected_1121.py`）。我推荐按 9/23 全禁（DELETE + 副本 ad 层 PAUSED + 🚫），**owner 选「C 先不动」= 本人例外**：两支被拒 ad 留在账户、不 DELETE、不申诉；同母带副本（MY LOW CPL 1-1-3 › 炒了五年 · ad 120251993989200329 在跑；我跟你讲 MY 1 + SG 9 支 ad 层开着、上层关着）照旧，不进 banned_creatives、不加 🚫。BROAD SG campaign（CBO RM100）已无可投放的 ad。以后报告照列「被拒」但不再建议处理，除非 owner 再提。**11:5x owner：「被 reject 的那两个我已经 request review 了，所以先不要做任何东西先」**＝owner 本人申诉（同 10/8 不选 forex、10/25 赚美金的本人例外，我们不代为申诉）——两支不动；复审结果（转 ACTIVE 或仍 DISAPPROVED）出来第一时间报告 owner。
  **11/25 owner「SG 申诉 ad 就不用再汇报了，已经 review 后被 rejected 了」**：两支复审仍被拒（`report_rejected_copies_1125.py` 读回 effective_status DISAPPROVED）→ 每小时汇报 / 晨报不再提这两支（不列在「被拒」、不算新被拒）。同次读回的副本（ad 层 ACTIVE 的都只被上层压住，0 支在投放）：MY 炒了五年 4 支（ad 层 ACTIVE 1：LOW CPL · Broad | 1-1-3 | 1120 › Broad | MY 28+ · ad 120251993989200329，CAMPAIGN_PAUSED）· MY 我跟你讲 1 支（ad 层 ACTIVE：WINNERS MY | 1-6-6 | 1022 › Broad · 我跟你讲 | MY 28+ · ad 120251548154030329，ADSET_PAUSED）· SG 炒了五年 4 支（只有被拒那支 ad 层 ACTIVE）· SG 我跟你讲 18 支（ad 层 ACTIVE 10，含被拒那支）。→ **owner 选「只删 2 支被拒的」= 本人例外（同 11/05 C）**：11/25 只 DELETE 这 2 支（`execute_sg_delete_rejected_1125.py`，dry-run → 执行，两支回读 DELETED；两个 campaign 本来就 PAUSED，空 campaign 规则不适用）；其余副本照旧——不 PAUSE、不加 🚫、不进 banned_creatives。这些副本若再被拒，立刻报告 owner、建议 DELETE、不申诉。
  **11/21 10:30 周六复盘（owner「现在开」×2，我两次都推荐不开：周末报名出席 4%、会把 RM5,950 上限提前到周二下午）**：周四起 MY RM1,627 / 21 = CPL 77、SG RM1,261 / 12 = CPL 105（`report_double_check_1108.py` / `report_morning_watch.py`）。10:41 开 MY CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · campaign 120251995650640329（`execute_open_tests_1121.py`，dry-run → 执行，9 支回读 ACTIVE）；10:45 开 SG CBO · LAL INVEST LUX | 1-3-3 | 1120 · campaign 120250705919180521（`execute_open_tests_1122.py`，dry-run → 执行，9 支回读 ACTIVE）。日预算 → **RM960（MY 700 / SG 260）**；周期 11/19 起 RM2,890 → 照这个预算约 **周二 11/24 15:15 碰 RM5,950**（线性推算，未验证），monitor 会在 campaign 层关两个账户全部 campaign 到周三 15:00。11:45 send_later（trig_01E63piv6CiEYNeBjeiWKjUx）只读 `report_open_tests_check_1121.py` 确认 18 支在花钱。11:45 实测：18 支都实际 ACTIVE、0 被拒；开了约 1 小时 MY CBO RM21 / SG CBO RM18，各有 1 支还是 RM0（MY Beer › 盖电脑 · ad 120251995665060329、SG Purchase LAL 5% › 决定变少 · ad 120250705922330521），CBO 正常分配。（两支分别 12:19 / 11:55 开始投放。）**12:50 发现**（`report_sg_an_1121.py`）：SG CBO 的 Luxury | SG 28+ · adset 120250705933050521、Investment | SG 28+ · adset 120250705927390521 是自动版位、含 Audience Network（11/20 owner 拿掉 SG 8 组 AN 时这个 campaign 还关着，没改到），今天 AN 花 RM9.01 / RM0.10；已报 owner，版位只由 owner 在 Ads Manager 改。**13:53 owner 本人（Power Editor）拿掉 SG CBO 3 组的 AN**（Purchase LAL 5% · adset 120250705920790521、Investment · 120250705927390521、Luxury · 120250705933050521 → facebook + instagram + whatsapp + threads，IG 只留 Explore home；META MCP 读回确认）= 有效。13:54 9 支 ad 换了新 creative ID、回到 IN_PROCESS（重新处理 / 送审），学习期重置；下一次汇报确认回到 ACTIVE、无被拒。（13:57–13:58 Meta 9 支全部重新过审 → ACTIVE，0 被拒。）
  ⚠️ **14:49 更正**：BUSINESS OWNER › Business Owner | MY 28+ · 年纪大 · ad 120251454702680329 是**老将 + CPA 保护**，门槛 RM150 不是 RM60——`cpa_manual_hold` 会把 `veteran_wait` 盖掉，`report_watch_hourly.py` 因此误显示「门槛 60」（12:47 / 13:47 汇报照抄了「离 RM60 差 RMx」，误导）；RM61 / 0 时 monitor 实际判「留」。脚本已修（4dac3ed）。按代码到 RM150 仍 0 报名会关（未实测）。
  **11/21 ~15:0x owner「CPL 太高了」→「3 支都关」= 定案**：周四起 MY RM1,787 / 27 = CPL 66 拆开 = 已关 ad RM542 / 3（CPL 181）+ 在跑 RM1,245 / 24（CPL 52）；SG 已关 RM1,136 / 9 + 在跑 RM231 / 6（CPL 38）。在跑里靠老将 / CPA 保护活着的 3 支 RM239 / 2（CPL 120）ad 层 PAUSED（`execute_close_3drags_1121.py`，dry-run → 执行，回读 PAUSED）：DAY TRADING | 1-1-5 | 1017 › Day Trading | MY 28+ · freestyle: korea · ad 120251455974450329（RM124 / 2，10/29 起 0 单）、BUSINESS OWNER | 1-1-5 | 1017 › Business Owner | MY 28+ · 年纪大 · ad 120251454702680329（RM61 / 0，60 天 CPA 1,242，原有 cpa.hold 到 11/25）、DAY TRADING › Day Trading | MY 28+ · 年纪大 · ad 120251454717600329（RM54 / 0，10/29 起 0 单）。常设规则关空 campaign：DAY TRADING | 1-1-5 | 1017 · campaign 120251454713670329（CBO RM100，回读 PAUSED）。BUSINESS OWNER 只剩盖电脑 · ad 120251454701640329（CBO RM100 全给它，周四起 CPL 58）。都不得自动开回。日预算 → RM810（MY 550 / SG 260）。DT 年纪大的待问题已结案。
  **17:20 monitor 关 BEST CPA · Broad | 1-1-3 | 1120 › Broad | MY 28+ · 决定变少 · ad 120251993980970329**（周四起 RM80.78 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回；BEST CPA 还有年纪大 / 盖电脑在跑（空 campaign 检查 0 个）。
  **11/22 00:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] BEST · Broad | 1-1-3 | 1120 › Broad | SG 28+ · 年纪大 · ad 120250705803610521**（周四起 RM81.32 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回；**00:50 常设规则关空 campaign** [SG] BEST · Broad | 1-1-3 | 1120 · campaign 120250705800700521（CBO RM80，dry-run → 执行，回读 PAUSED）。SG 在跑 10 支、日预算 → RM730（MY 550 / SG 180），约周三 11/25 07:40 碰 RM5,950（推算）。
  **11/22 13:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] CBO · LAL INVEST LUX | 1-3-3 | 1120 › Investment | SG 28+ · 用我的方法 · ad 120250705932290521**（周四起 RM80.48 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回；SG CBO 还有 8 支在跑（空 campaign 检查 0 个）。
  **11/22 14:1x owner「有沒有要建議我的？」→ 上限选「维持 RM6,000」= 定案**（`report_wed_morning_1122.py`：过去三期周三 00:00–15:00 RM2,489 / 43 报名 CPL 58 ≈ 周四–周日 61；11/11 期周一–周三报名出席 30% vs 周末 4%）。推算约周二 11/24 23:20 碰 RM5,950、到周三 15:00 两边全关，owner 知情接受。这期不再提加上限 / 调预算。
  **11/21 13:40（activity log 时间；不是 11/22）monitor 关 NEW VIDEO · News | 1-5-1 | 1110 › News | MY 28+ · V4 · ad 120251840059300329**（周四起 RM120.13 / 0，60 天 CPA 547 / 1 单，`cpa_rescue_over_cap`）= owner 11/20「交给 monitor」的结果，规则正确，不得自动开回；NEW VIDEO · News 还有 V5 在跑（空 campaign 检查 0 个）。日预算 → RM910（MY 650 / SG 260），约周二 11/24 17:00 碰 RM5,950。
  **11/23 02:20 monitor 按线关 [SG] CBO · LAL INVEST LUX | 1-3-3 | 1120 › Luxury | SG 28+ · 用我的方法 · ad 120250705940700521**（周四起 RM81.11 / 1，CPL 81.11 > 80，`cpl_over_threshold`，60 天 0 单）= 规则正确，不得自动开回；SG CBO 还有 7 支在跑（空 campaign 检查 0 个）。⚠️ 日志里这行写成「[PAUSE (carrier CPL 64 ok — budget kept)]」——grep 要用 `\[PAUSE`，不能用 `\[PAUSE\]`（00:47→07:47 那轮一开始漏看）。
  **11/23 10:xx owner「SG 那边我还可以怎么搞？怎么建」→ AskUserQuestion 选「建好后今天就开」**（`report_audiences_1119.py` / `report_top_creatives_1119.py` 11/23 10:07，10/29 起、报名表真报名去机器人：SG Broad RM4,596 / 57 真报名 / 2 单 / CPA 2,298 = SG 唯一有量有单的受众；SG 兴趣受众合计 5 真报名 0 单；SG Travel RM1,527 / 13 / 0 单；SG 素材有单 = 用我的方法 2、年纪大 1；决定变少 真 CPL 76；MY 同期约 RM2,965/单、SG 约 RM3,000/单）。10:17 建好（`execute_build_sgpool_1123.py`，dry-run → 执行）：(Webinarkit) [SG] STOCKBLOOM | BROAD POOL | 1-1-4 | 1123 · campaign 120250754563820521 · CBO RM100 · PAUSED › Broad | SG 28+ · adset 120250754564410521（Advantage+，建议 28–65，模板 SG BROAD SG 1030）· 4 支 ad 直接复用 SG 原 creative（同 post、同动态 url_tags）：年纪大 · ad 120250754565380521、用我的方法 · ad 120250754566010521（原 BROAD SG 那位 11/20 owner 关的，这是新位置）、决定变少 · ad 120250754566360521、盖电脑 · ad 120250754568750521。盖电脑的 post 1001334883061622_122126499021286543 现在读不到链接（token 缺 pages_read_engagement），用 11/19 核对记录 + nov25 报名表 6 笔 SG LOW CPL 报名作证据。版位没写（建好时 META MCP 读回 = 自动版位含 audience_network / IG explore）。**owner 本人（Power Editor）10:25 拿掉 IG Explore、10:26 开 campaign、10:29 拿掉 Audience Network = 有效**（META MCP 读回：facebook + instagram + whatsapp + threads，IG 只留 explore_home，无 AN）；改版位让 3 支 ad 换了新 creative ID、重新送审，10:3x 读回 4 支 PENDING_REVIEW / IN_PROCESS、RM0——下一次汇报确认转 ACTIVE、开始花钱、无被拒。`execute_open_sgpool_1123.py` 没用到（owner 自己开）。SG 规则 RM80/80，不用 override。⚠️ 盖电脑 / 用我的方法 11/05 在 SG 有旧副本被拒（例外 C）——被拒立刻报告、建议 DELETE、不申诉。（10:32–10:34 4 支重新过审 ACTIVE，10:38–10:39 开始投放。）
  **11/23 ~11:0x owner「MY 那边还可以怎么建？还是不建议建？」→ 选「这期不建，下期再调」= 定案**：理由（死忌 4 已标推测）：上限 RM6,000 固定，再开只是把周二之后的钱提前花；MY 在跑 17 支周四起 CPL 42，本期 MY 新建 3 个测试（BEST CPA / LOW CPL 1-1-3、CBO · LUX BEER OMAKASE，含已关）合计 RM1,221 / 28 = CPL 44 ≈ 在跑；MY 问题在成交：10/29 起 Broad RM5,430 / 101 真报名 / 1 单（1.0%）vs Business Owner 4.4% · Luxury 6.7% · News 4.3%（样本 1–2 单）。**待办：周三前把下期（周四 11/26 开）MY 结构写好给 owner 批——钱从 Broad 往 Business Owner / Luxury / News 移；批了才建；下期上限要 owner 给新数字。**
  **11/24 20:3x 下期 MY 结构数据（`report_next_cycle_my_1124.py`，10/29 起、严格 campaign › ad set › ad、含已删除 ad）**：MY RM15,536 / 269 真报名 / 5 单 = CPA 3,107；Business Owner RM3,076 / 45 / 2 单（4.4%）· News RM1,864 / 25 / 1（4.0%）· Broad RM5,868 / 110 / 1（0.9%）· Day Trading RM2,980 / 62 / 0 · Beer RM198 / 6 / 0 · Omakase RM188 / 5 / 0。⚠️ **Luxury 的 1 单（11/03）= 已删除的 🚫赚美金 · ad 120251454699130329**——干净素材在 Luxury RM1,052 / 13 真报名 / 0 单，11/23「往 Luxury 移」的依据不成立。5 单位置：BROAD MY korea · ad 120251456191090329（11/09）、BO 年纪大 · ad 120251454702680329（11/11）、BO 盖电脑 · ad 120251454701640329（11/06）、News V4 · ad 120251840059300329（11/12）、🚫赚美金（11/03）。本期（11/19 起）MY 广告 0 单；Paid 11/19 起新行 12（10 行无电邮电话，2 行认不到 MY 广告）。
  **11/24 20:4x 我提的下期 MY 结构**（新建 BO + NEWS | 1-2-3 | 1126 CBO RM250〔Business Owner / News × 年纪大 · V4 · V5〕+ 照开 CBO · LUX BEER OMAKASE RM100 + Broad 只留 BEST CPA RM100，其它 MY campaign 周四不开，RM450/天）→ **owner「先观察星期三直播成交成绩」**：不建、不改；等 11/25 场成交进 Paid 表后重跑 `report_next_cycle_my_1124.py`，带新成绩再问一次。
  **11/25 23:xx 更正（owner「你建议我之前，先看看我新加入的 paid student list」，`report_live_sales_1125.py` / `report_paid_fields_1125.py`）**：11/25 场**实际 3 笔**，不是 10 笔——第 846–852 行只有 No / Date / 勾选框 / Purchase Amount，没有名字电邮电话 = 预先拉好的空白行，不是成交（22:3x 我照行数报 10 笔 = 错，以后先看有没有名字再算）。3 笔：第 843 行 DAY TRADING | 1-1-5 | 1017 › Day Trading | MY 28+ · 年纪大 · ad 120251454717600329（旧名单 04/22 首报名）· 第 844 行 BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · 用我的方法 · ad 120251456458520329（新名单 11/22）· 第 845 行 [SG] BROAD SG | 1-1-5 | 1030 › Broad | SG 28+ · 我跟你讲 · ad 120250144814180521（新名单 11/20 首报名；这支就是 11/21 被拒、owner 申诉仍被拒、11/25 18:47 已 DELETE 的那支）。
  **11/25 23:0x–23:3x owner 下期决定（AskUserQuestion，一题一题）**：① 下期 MY「不建新的」→ 11/25 23:1x BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · freestyle: korea · ad 120251456191090329 ad 层 PAUSED（`execute_prep_my_1126.py`，dry-run → 执行，回读 PAUSED；korea 10/29 起 RM2,259 / 1 单，60 天 CPA 2,637）。② owner「之前跑到成绩不错的，都开」→ `report_reopen_candidates_1125.py`（10/29 起，单按「这一场报名带 UTM」规则；monitor 60 天 CPA）：有单不会马上被关 = SG BROAD SG › 年纪大 · ad 120250144813480521（RM862 / 1 单 / 60 天离硬线 RM338）、MY BROAD MY › 用我的方法；有单但 60 天 CPA 已超 RM1,200（开了下一轮就被硬线关，不开）= BO 盖电脑 1,208 · BO 年纪大 1,708 · BROAD MY korea 2,637 · SG PURCHASE LAL 用我的方法 1,290；10/29 起有 17 笔成交是旧名单无 UTM 重报。owner 选开 SG BROAD SG 年纪大 + SG LOW CPL 1-1-3 + MY BEST CPA 1-1-3，并「我 00:00 开」。③ owner「我不是一天都会合计花上 800-1000 吗？我要确保到下个星期三可以花到 6250」→ 选「预算不变，多开几个」= 再加 MY LOW CPL 1-1-3、SG BROAD POOL 1123、SG CBO · LAL INVEST LUX。→ **11/26 00:00 send_later trig_013mjSJZvpPKpkpSab9MTwge 跑 `execute_open_1126.py`**（守门：全部 (Webinarkit)、会跑的 ad 必须刚好是预期 25 支、无禁跑/被拒、周期花费未到线；先 ad 层开 SG 年纪大，再开 campaign 层，读回 25 支）：MY BROAD MY 120251454704570329 · CBO · LUX BEER OMAKASE 120251995650640329 · BEST CPA 1-1-3 120251993979260329 · LOW CPL 1-1-3 120251993985380329（各 RM100，MY 13 支）；SG BROAD SG 120250144810670521（RM100）· LOW CPL 1-1-3 120250706566080521（RM80）· BROAD POOL 1123 120250754563820521（RM100）· CBO · LAL INVEST LUX 120250705919180521（RM100）（SG 12 支）。11/25 23:2x dry-run 通过。日预算 MY RM400 / SG RM380 = **RM780**，到 12/02 15:00 约 RM5,170（推算）——owner 想花到 RM6,250，还差约 RM1,000，要加需 owner 再给字。
  **11/26 00:0x 已开（路径 B = META MCP；这个 session 的 GitHub 通道 23:47 起回 502/503，githubstatus 正常，ops.sh 用不了）**：先读 8 个 campaign 底下全部 ad / ad set——会跑的刚好是预期 25 支（MY 13 / SG 12，含要开回的 SG 年纪大）、0 禁跑 / 被拒、全部 (Webinarkit)、0 staged 草稿；再 ads_activate_entity 开 8 个 campaign + SG BROAD SG › Broad | SG 28+ · 年纪大 · ad 120250144813480521（ad 层）。读回：8 个 campaign ACTIVE，日预算 MY RM100×4 / SG RM100·RM80·RM100·RM100 = **MY RM400 / SG RM380**；24 支 ad effective_status ACTIVE，SG 年纪大 IN_PROCESS（刚开回在处理）。`execute_open_1126.py` 没跑（GitHub 不通），结果等同。
  **11/26 00:09–00:11 owner 本人（Power Editor）再开 = 有效**：campaign NEW VIDEO · Broad | 1-5-1 | 1110 · 120251840367640329 + ad 层 Broad | MY 28+ · V2 · 炒了五年 · ad 120251840432100329（ad set RM72，只有它会跑）；campaign NEW VIDEO · News | 1-5-1 | 1110 · 120251840045110329（只有 News | MY 28+ · V5 · ad 120251840063080329 会跑，ad set RM50）；ad 层 BROAD MY › Broad | MY 28+ · freestyle: korea · ad 120251456191090329（23:1x 照 owner 选项关的，这次他本人开回）；ad 层 CBO · LUX BEER OMAKASE › Luxury Goods | MY 28+ · 决定变少 · ad 120251995655320329（11/24 monitor 关的）。读回 4 支都 ACTIVE。日预算 → **MY RM522 / SG RM380 = RM902**，到 12/02 15:00 约 RM5,960（推算）。⚠️ BROAD MY korea 60 天 CPA 2,637 > 1,200（monitor 自己算法，23:15 `report_reopen_candidates_1125.py`）→ 按代码 monitor 下一轮会按硬线关（未实跑）；保护要 owner 点名 + 改 config。
  **11/26 00:40 monitor 按 CPA 硬线关 BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · freestyle: korea · ad 120251456191090329**（RM0.05 / 0；60 天 CPA 2,637 / 1 单，`cpa_hard_stop`）= 规则正确（owner 00:10 本人开回的那支，跟预告一致），不得自动开回；BROAD MY 还有用我的方法在跑（空 campaign 检查 0 个）。在跑 28 支（MY 16 / SG 12），日预算不变 RM902。GitHub 00:4x 恢复，未推的 commit 已推上。
  **11/26 09:00–09:20 monitor 关 4 支（规则正确，不得自动开回）**：09:00 NEW VIDEO · Broad | 1-5-1 | 1110 › Broad | MY 28+ · V2 · 炒了五年 · ad 120251840432100329（RM80.23 / 0，`zero_results_over_min_spend`，owner 00:10 本人开回的）· [SG] BROAD POOL | 1-1-4 | 1123 › Broad | SG 28+ · 决定变少 · ad 120250754566360521（RM91.83 / 0）· [SG] LOW CPL · Broad | 1-1-3 | 1120 › Broad | SG 28+ · 盖电脑 · ad 120250706571120521（RM82.20 / 0）；09:20 [SG] BROAD SG | 1-1-5 | 1030 › Broad | SG 28+ · 年纪大 · ad 120250144813480521（RM122.20 / 0，60 天 CPA 984 / 1 单，`cpa_rescue_over_cap` = 0 报名花过门槛 ×1.5）。
  **09:50 常设规则关空 campaign**（`execute_close_empty_campaigns_1120.py`，dry-run → 执行，三个回读 PAUSED）：NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120251840367640329、[SG] LOW CPL · Broad | 1-1-3 | 1120 · campaign 120250706566080521、[SG] BROAD SG | 1-1-5 | 1030 · campaign 120250144810670521。在跑 24 支（MY 15 / SG 9），日预算 → **RM650（MY 450 / SG 200）**，到 12/02 15:00 约 RM4,788（推算）vs owner 目标 RM6,250。
  ⚠️ 这一期 Register 的 Source 标签是 `webinar_dec2`（不是 dec02）——`report_utm_cycle.py` 已设 SRC "dec2" / START (2026,11,26)；以后换期先用 `report_register_sources_1126.py` 看标签再改。11/26 09:55 报名表 webinar_dec2 9 笔全带 Webinarkit UTM（BROAD MY 4 · MY LOW CPL 2 · News V5 1 · BEST CPA 1 · SG CBO Investment 1）。
  **11/26 10:2x owner「SG 要建广告了，有什么 CBO 1-1-3 可以建」+「成交赢家 3 ads 搭配 winning ad 受众」→ 选「先不建」= 定案**（`report_audiences_1119.py` / `report_top_creatives_1119.py` 11/26 10:12，10/29 起真报名去机器人）：SG 赢家受众 = Broad（RM5,163 / 59 真报名 / 3 单 / CPA 1,721）> Purchase LAL（RM1,514 / 10 / 1 / 1,514）；成交赢家 3 支 = 用我的方法（3 单，CPA 1,632）· 年纪大（按「这一场报名带 UTM」规则 2 单）· 决定变少（1 单）；我跟你讲 SG 11/21 被拒不放。⚠️ 同组合 × Broad SG 11/20 已建过（[SG] BEST · Broad | 1-1-3 | 1120）RM246 / 2 真报名 / 0 单、3 支被 monitor 关。没有建、没有排程。
  **11/26 10:22–10:27 owner 本人（Power Editor）SG 改动 = 有效**：开回 [SG] NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120250544490730521 + Broad | SG 28+ · V4 · 决定变少 · ad 120250544546540521（ad set RM60，在跑）；开 [SG] BROAD SG | 1-1-5 | 1030 · campaign 120250144810670521，随后 10:27 关掉其 ad set Broad | SG 28+ · 120250144811110521（年纪大 ad 仍 PAUSED）→ 这个 campaign 里 0 支在跑、不花钱。
  **11/26 owner「winning ads try different ads set / winning ad set try different ads…我不希望 SG 只有两个 campaigns 在跑，却很贵」→ AskUserQuestion 选「① ② 都建」**（`report_sg_new_audiences_1126.py`：Business Owner / News / Beer 在 SG 10/29 起 RM0）。10:3x 建好，campaign 层 PAUSED（owner 审过再开；dry-run → 执行）：
  ① `execute_build_sgnewaud_1126.py`：(Webinarkit) [SG] STOCKBLOOM | CBO · BO NEWS BEER | 1-3-3 | 1126 · campaign 120250808660410521 · CBO RM100 · 3 个 ad set（兴趣硬锁 28–65、Advantage+ 关）：Business Owner | SG 28+ · adset 120250808661210521（来源 SG BUSINESS OWNER SG 1023 › 120250027167510521）· News | SG 28+ · adset 120250808666560521（来源 SG NEWS 1-1-4 单图 › 120248231209470521）· Beer | SG 28+ · adset 120250808668450521（来源 SG BEER ALCOHOL 1-1-3 › 120248577893780521）× 用我的方法 / 年纪大 / 决定变少（复用 SG BROAD SG 1030 用我的方法 · 年纪大〔有成交的位置〕、SG NEW VIDEO · Broad V4 的 SG creative，同 post）= 9 支 ad：BO 120250808662680521 / 120250808663920521 / 120250808665630521 · News 120250808667530521 / 120250808667920521 / 120250808668110521 · Beer 120250808669380521 / 120250808670970521 / 120250808671160521。
  ② `execute_build_sgbroadads_1126.py`：(Webinarkit) [SG] STOCKBLOOM | BROAD · NEW ADS | 1-1-3 | 1126 · campaign 120250808675050521 · CBO RM100 › Broad | SG 28+ · adset 120250808675200521（Advantage+ 开、建议 28–65，模板 SG BROAD SG 1030）· korea ad 120250808675560521 · 盖电脑 ad 120250808676600521 · V5 不适合你 ad 120250808677680521（复用 SG LOW CPL 1-1-3 / SG NEW VIDEO · Broad V5 的 SG creative；korea / 盖电脑 的链接用同 post 的 MY 5.0 creative 核对 = webinarkit-register-wed）。
  两个都没写版位 → META MCP 读回 4 组都是自动版位（含 audience_network、IG explore）——版位由 owner 在 Ads Manager 改。SG 规则 RM80/80，不用 override；新位置没有自己的成交 = 没有成交保护。⚠️ korea / 盖电脑 11/05 在 SG 有旧副本被拒（例外 C）——这次若被拒，立刻报告、建议 DELETE、不申诉。
  **10:43–10:49 owner 本人（Power Editor）= 有效**：10:43 关掉 [SG] BROAD SG | 1-1-5 | 1030 · campaign 120250144810670521（空 campaign，定案）；10:44 4 个新 ad set 拿掉 IG Explore（留 Explore home）——⚠️ META MCP 10:5x 读回 **Audience Network 仍开着**（effective_publisher_platforms 含 audience_network）；10:48 开 BROAD · NEW ADS 1126、10:49 开 CBO · BO NEWS BEER 1126。12 支 ad 改版位后换 creative、PENDING_REVIEW。SG 日预算 → RM460（BROAD POOL 100 · CBO LAL 100 · NV Broad V4 60 · 两个新 CBO 各 100），合计 RM910（MY 450）。
  **11:0x owner「AN 我拿掉了」**：META MCP 读回 4 个新 ad set（BO / News / Beer / Broad 1126）publisher_platforms = facebook + instagram + whatsapp + threads，IG 只留 explore_home，**无 Audience Network** ✅。12 支 ad 改版位后再处理：9 支 IN_PROCESS、3 支 PENDING_REVIEW（korea · ad 120250808675560521、BO 决定变少 · ad 120250808665630521、BO 年纪大 · ad 120250808663920521），0 被拒、RM0。
  **11/26 11:1x owner「MY 那边还可以怎么建？」→ 我提「赢家 3 支（用我的方法 / 年纪大 / 决定变少）× Business Owner + News | MY 28+」CBO 1-2-3（10/29 起 MY BO 45 真报名 / 2 单 / 4.4%、News 27 / 1 / 3.7%，两者现在都没在跑；Broad 121 / 2 / 1.7% 占 MY 每天 RM300；Luxury 那 1 单 = 已删 🚫赚美金；Day Trading 那 1 单 = 11/25 旧名单无 UTM 重报）；Broad MY × 换 ad 不建议（剩 V1/V3/V5 弱）→ **owner「你先待定，星期日再问我建不建，我们存子弹，看情况，不要一下子在这两天就加大预算」= 定案**：不建、不提加预算；**周日 11/29 10:30 MYT send_later trig_01FdDuJCNxwnQhEDo7YdUWi2 再问一次**（先跑 report_watch_hourly + report_audiences_1119）。
  **11/26 12:1x owner「改成每两个小时 才汇报 1 次」**：汇报排程 trig_01KLefTqUatTBvX1135EcxPX 改成 **每两小时 :47（07:47、09:47 … 23:47 MYT）**，每次比对两小时前那次汇报；09:52 晨报照旧；下一次 13:47。
  **11/26 14:3x owner「密切留意 SG」**：加一个 SG 专用检查 trig_01Qe7BnvZVHtCZcCdaLnbRAB——**偶数整点 :47（08:47–22:47 MYT）**，夹在两小时汇报（奇数整点）之间，SG 等于每小时看一次；**有变化才发**（SG 新报名 / monitor 关 SG ad〔+ 空 campaign 常设规则〕/ 被拒 / 人为改动 / 新「下一轮会关」），没变化不发。两小时汇报里 SG 放前面。SG 11/26 14:3x 当天（在跑 5 个 campaign，Meta）：CPM RM197–304，链接 CTR 2.4–5.1%，LPV 32，报名 3（落地页→报名约 7%，MY 约 20%）。
  **11/26 17:20 monitor 按线关 [SG] NEW VIDEO · Broad | 1-5-1 | 1110 › Broad | SG 28+ · V4 · 决定变少 · ad 120250544546540521**（周四起 RM80.91 / 1，CPL 80.91 > 80，`cpl_over_threshold`，60 天 0 单；WK 10:22 本人开回的）= 规则正确，不得自动开回。**17:5x 常设规则关空 campaign** [SG] NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120250544490730521（ABO，dry-run → 执行，✅ 回读 PAUSED/PAUSED）。在跑 36 支（MY 15 / SG 21），日预算 → **RM850（MY 450 / SG 400）**，到 12/02 15:00 约 RM6,161（推算）。
  **11/27 06:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] BROAD · NEW ADS | 1-1-3 | 1126 › Broad | SG 28+ · freestyle: korea · ad 120250808675560521**（周四起 RM81.10 / 0，60 天 0 单，`zero_results_over_min_spend`）= 规则正确，不得自动开回；BROAD · NEW ADS 还有 盖电脑 / V5 在跑（空 campaign 检查 0 个）。在跑 35 支（MY 15 / SG 20），日预算 RM850 不变。
  **11/27 09:5x owner「保护到周三」→「合并，原因是，现在的cpl 低，而且才刚有成交」= PR #102（76959ab）**：BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · 用我的方法 · ad 120251456458520329（周四起 RM182 / 5，CPL 36；11/25 场 MY 唯一经广告报名的成交）60 天 CPA 到 RM1,200（1 单）→ main dry-run `WOULD PAUSE · cpa_hard_stop`（run 45924781336）。`config.my5.yaml` `cpa.hold_ad_until` 加 `"120251456458520329": "2026-12-02"`（只免 CPA 硬线，CPL / 0 报名照判；到 12/02 当天为止）；新测试 `test_live_my5_cpa_hold_broad_my_yongwode_through_dec02`（旧 config 失败、新 config 通过，全部 106 测试过）；分支 dry-run `[keep] … CPA=1201 (cpa_manual_hold)`（run 45925386664）。PR 在 10:00 那轮 monitor 之前合并。工作分支已 merge main（ops 脚本读同一份 config）。
  同一轮：08:01 monitor 按 0 报名门槛 RM80 关 NEW VIDEO · News | 1-5-1 | 1110 › News | MY 28+ · V5 · ad 120251840063080329（RM80.92 / 0，规则正确，不得自动开回）；09:5x 常设规则关空 campaign NEW VIDEO · News | 1-5-1 | 1110 · campaign 120251840045110329（✅ 回读 PAUSED/PAUSED）。
  ⚠️ 报名表 vs Meta（11/27 08:4x，`report_sg_regs_dec2.py`）：SG 报名表本期 4 笔 vs Meta 3——[SG] BROAD · NEW ADS › Broad | SG 28+ · freestyle: korea 报名表 1（11/26 IG 动态）Meta 0（monitor 06:40 按 0 报名关了）；[SG] BROAD POOL › 年纪大 Meta 1 报名表 0。monitor 用 Meta 数。
  **11/27 10:5x owner「你会建议我不跑 SG 吗」→「那照跑 SG，交给 monitor，我要耐心点，可能周末比较多人报名」= 定案**（`report_sg_value_1127.py`，近四场 10/29–11/25，每场周四→周三花费、报名表真报名去机器人、成交按 11/25 规则「这一场报名带该账户 Webinarkit UTM」）：MY RM15,715 / 273 真报名（CPL 58）/ 5 单 = **每学员 RM3,143**、报名→成交 1.8%；SG RM9,379 / 89（CPL 105）/ 4 单 = **每学员 RM2,345**、4.5%。分场 SG 2,191 · 1,372 · 0 单 · 2,237；MY 1,529 · 1,921 · 0 单 · 3,984。样本小（各 4–5 单）；两边都超过 owner 11/02「>RM2,000 砍」线。→ SG 照跑、预算不动、不提停 SG，交给 monitor RM80。
  **11/27 14:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] CBO · LAL INVEST LUX | 1-3-3 | 1120 › Luxury | SG 28+ · 决定变少 · ad 120250705935790521**（周四起 RM80.03 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 14:40 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；SG CBO · LAL INVEST LUX 还有 6 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 33 支（MY 14 / SG 19），日预算 RM800（MY 400 / SG 400，CBO）不变。
  **11/27 16:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] BROAD POOL | 1-1-4 | 1123 › Broad | SG 28+ · 盖电脑 · ad 120250754568750521**（周四起 RM80.36 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 16:40 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；BROAD POOL 还剩 年纪大 · ad 120250754565380521 在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 32 支（MY 14 / SG 18），日预算 RM800 不变。
  **11/27 18:40 monitor 按线关 [SG] BROAD POOL | 1-1-4 | 1123 › Broad | SG 28+ · 年纪大 · ad 120250754565380521**（周四起 RM80.41 / 1，CPL 80.41 > 80，`cpl_over_threshold`，本位 60 天 0 单；activity log 18:40 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回。**18:5x 常设规则关空 campaign** (Webinarkit) [SG] STOCKBLOOM | BROAD POOL | 1-1-4 | 1123 · campaign 120250754563820521（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。在跑 31 支（MY 14 / SG 17），日预算 → **RM700（MY 400 / SG 300）**，到 12/02 15:00 约 RM5,522（推算）vs 目标 RM6,250。报名表 SG 11/27 多 1 笔 CBO · LAL INVEST LUX › Purchase LAL 5% | SG 28+ · 决定变少（Instagram Reels），Meta 该 ad 0 报名。
  **11/27 20:01 monitor 按 SG 0 报名门槛 RM80 关 [SG] BROAD · NEW ADS | 1-1-3 | 1126 › Broad | SG 28+ · V5 不适合你 · ad 120250808677680521**（周四起 RM81.26 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 20:01 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；BROAD · NEW ADS 还剩 盖电脑 · ad 120250808676600521 在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 30 支（MY 14 / SG 16），日预算 RM700 不变。
  **11/27 23:20 monitor 按 SG 0 报名门槛 RM80 关 [SG] CBO · LAL INVEST LUX | 1-3-3 | 1120 › Purchase LAL 5% | SG 28+ · 用我的方法 · ad 120250705926400521**（周四起 RM82.32 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 23:20 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；SG CBO · LAL INVEST LUX 还有 5 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 29 支（MY 14 / SG 15），日预算 RM700 不变。
  **11/28 09:5x 晨报：Paid 第 846 行 11/27 银行转账 = 11/25 场的新成交（经广告）**（`report_buyer_regs_1128.py`，不印个资）：这位买家唯一一次报名 = 11/19 webinar_nov25 · (Webinarkit) STOCKBLOOM | NEW VIDEO · Broad | 1-5-1 | 1110 › Broad | MY 28+ · V2（`report_double_check_1108.py` 当次对上 ad 120251840432100329 · 炒了五年 · 原位成交 1 · 10/29 起 RM740 / CPA 740）。该 ad 11/26 09:00 被 monitor 按 0 报名门槛关（周四起 RM81.64 / 0，成交 11/27 才进 Paid 表，当时关 = 规则正确）。11/25 场经广告成交 → 3 笔（MY BROAD MY 用我的方法、MY NV Broad V2、SG BROAD SG 我跟你讲〔已删〕）+ 1 笔旧名单无 UTM 重报；11/25 第 6 行 Channel 空白的 = 空白行。
  **11/28 10:1x owner「开」= 本人点名开回**（理由：上面那笔新成交）：NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120251840367640329 + ad 层 Broad | MY 28+ · V2 · 炒了五年 · ad 120251840432100329（ad set 120251840426800329 RM72）开回（`execute_reopen_nv_broadv2_1128.py`，dry-run → 执行，✅ 回读 campaign / ad set / ad ACTIVE、effective_status ACTIVE）。campaign 里 V1 / V3 / V4 / V5（owner 11/12 关）ad 层仍 PAUSED，0 支跟着上线。10:20 正式 monitor：`[keep] … spend=81.64 complete_registration=0 CPA=740(60d 1 sale) (cpl_high_but_cpa_ok)`。按 rescue_max_x 1.5（NEW VIDEO 门槛 RM80）周四起花到 RM120 仍 0 报名会被 `cpa_rescue_over_cap` 关（同规则实例：11/21 News V4 RM120.13 / 0）。日预算 → **RM772（MY 472 / SG 300）**，周期 11/26 起 RM2,630（10:20 SPEND CAP 行）→ 到 12/02 15:00 约 RM5,868（推算）vs 目标 RM6,250。
  **11/28 11:20 monitor 关 NEW VIDEO · Broad | 1-5-1 | 1110 › Broad | MY 28+ · V2 · 炒了五年 · ad 120251840432100329**（周四起 RM120.64 / 0，60 天 CPA 779 / 1 单，`cpa_rescue_over_cap`；activity log 11:20 STOCKBLOOM-ADS 对得上）= 规则正确（跟 10:1x 预告一致；开回后约 1 小时花了 RM39），不得自动开回。**11:50 常设规则关空 campaign** NEW VIDEO · Broad | 1-5-1 | 1110 · campaign 120251840367640329（ABO，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。在跑 29 支（MY 14 / SG 15），日预算 → **RM700（MY 400 / SG 300）**，周期 RM2,717 → 到 12/02 15:00 约 RM5,611（推算）。
  **11/28 18:01 monitor 按 SG 0 报名门槛 RM80 关 [SG] BROAD · NEW ADS | 1-1-3 | 1126 › Broad | SG 28+ · 盖电脑 · ad 120250808676600521**（周四起 RM81.23 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 18:01 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回。**18:49 常设规则关空 campaign** (Webinarkit) [SG] STOCKBLOOM | BROAD · NEW ADS | 1-1-3 | 1126 · campaign 120250808675050521（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。在跑 28 支（MY 14 / SG 14），日预算 → **RM600（MY 400 / SG 200）**，周期 RM2,864 → 到 12/02 15:00 约 RM5,168（推算）vs 目标 RM6,250。
  **11/29 10:3x 周日问 MY 建不建（AskUserQuestion 被拒）→ owner「你看看我的预算 建议我该不该建？」→ 我推荐建、RM200/天、周一 00:00 开（周期 RM3,282，照 RM600/天到 12/02 15:00 约 RM5,194 = 还有约 RM1,050 用不到；+RM200 约 RM5,720，离关停线 RM6,200 剩约 RM480；推算）→ owner 先问「CBO 为什么不要分开 2 个 ad set？一个 ad set 100」，最后定「我要 CBO NEWS 1 个、CBO BO 1 个」**。11:xx 建好（`execute_build_my_bonews_1130.py`，dry-run → 执行，campaign 层 PAUSED 读回）：
  ① (Webinarkit) STOCKBLOOM | CBO · BO | 1-1-3 | 1130 · campaign 120252152142080329 · CBO RM100 · PAUSED › Business Owner | MY 28+ · adset 120252152142560329（兴趣 18 个复制自 BUSINESS OWNER 1017 › 120251454700740329，硬锁 28–65，Advantage+ 关）· 用我的方法 ad 120252152143240329 · 年纪大 ad 120252152143340329 · 决定变少 ad 120252152143500329；
  ② (Webinarkit) STOCKBLOOM | CBO · NEWS | 1-1-3 | 1130 · campaign 120252152143790329 · CBO RM100 · PAUSED › News | MY 28+ · adset 120252152143900329（兴趣 26 个复制自 NEW VIDEO · News V5 › 120251840061020329，含股市 / 交易策略 / Day trading 等投资兴趣，不是纯新闻；硬锁 28–65，Advantage+ 关）· 用我的方法 ad 120252152144550329 · 年纪大 ad 120252152144930329 · 决定变少 ad 120252152145070329。
  creative 复用有成交的位置（同 post、同 url_tags，链接 = webinarkit-register-wed）：用我的方法 = BROAD MY 1017 ad 120251456458520329 · 年纪大 = BO 1017 ad 120251454702680329 · 决定变少 = NEW VIDEO · News V4 ad 120251840059300329。转化 WED WEBINARKIT REGISTER（模板 BO 1017 ad set）。版位没写（自动版位含 AN / IG Explore，由 owner 在 Ads Manager 改）。monitor：「1-1-3 | 1130」不在 campaign_overrides（只有 NEW VIDEO / 1-1-3 | 1120 / 1-3-3 | 1120）→ MY 一般规则 RM60/60（按 config，未实跑）；新位置无成交保护。开启时间等 owner 说（我推荐周一 00:00）。
  **11/29 12:0x owner「周一 00:00 开，你开。」**：`execute_open_bonews_1130.py`（复用 open_tests_lib_1121：只开 campaign 层、时间 ≥ 11/30 00:00、周期花费 < RM6,200、(Webinarkit)、无禁跑/被拒、被人关的 ad set / ad 不替他开、读回每支 ad；另印两组版位，只读）。12:01 dry-run 通过（周期 RM3,351；两个 campaign 各 3 支 ad 会投放）。send_later trig_01LytFaEFjoKqUArftsvbCqm **11/30 00:00 MYT** 执行 confirm=true。开后日预算预期 RM800（MY 600 / SG 200）。两组版位 12:01 读回 = 自动版位（含 AN / IG Explore），已告知 owner，版位只由他改。**12:01–12:02 owner 本人（Power Editor）两组拿掉 IG Explore + Audience Network = 有效**（META MCP 13:5x 读回：Business Owner | MY 28+ · adset 120252152142560329、News | MY 28+ · adset 120252152143900329 = facebook + instagram + whatsapp + threads，IG 只留 explore_home，无 AN）；6 支 ad 换了 creative、重新送审，12:04 Meta 全部过审（campaign 仍 PAUSED，等周一 00:00）。
  ⚠️ **11/29 17:16–17:25 Meta 拒审 SG 3 支「用我的方法」（Meta 未给原因；activity log 之前无人修改）**：[SG] CBO · BO NEWS BEER | 1-3-3 | 1126 › Business Owner | SG 28+ · ad 120250808662680521、› Beer | SG 28+ · ad 120250808669380521、› News | SG 28+ · ad 120250808667530521（15:47 读数合计 RM290 / 8 报名 = SG 当时最好的 3 支）。用我的方法 11/05 在 SG 已有旧副本被拒（例外 C）→ 17:5x 报告 owner、建议 DELETE、不申诉，等 owner 的字。同母带副本（17:5x META 读回）：MY 在投放 BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · ad 120251456458520329；周一 00:00 要开的 CBO · BO 1130 › ad 120252152143240329、CBO · NEWS 1130 › ad 120252152144550329（ad 层 ACTIVE、campaign PAUSED）；其余 SG 6 支 / MY 2 支 ad 层 ACTIVE 但上层关着，0 支被拒。**11/30 owner「删」→ 09:42 3 支已 DELETE**（activity log：STOCKBLOOM-ADS 09:42 Not Approved → Permanently Removed ×3）（`execute_sg_delete_rejected_1130.py`，dry-run → 执行，三支 ✅ 回读 DELETED；不申诉）。CBO · BO NEWS BEER 1126 campaign 照跑，剩 6 支（年纪大 ×3、决定变少 ×3）ad 层 ACTIVE、实际 ACTIVE。
  **11/29 22:00 monitor 按 0 报名门槛 RM80 关 CBO · LUX BEER OMAKASE | 1-3-3 | 1120 › Beer | MY 28+ · 年纪大 · ad 120251995664050329**（周四起 RM81.35 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 22:00 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；MY CBO 还有其他 ad 在跑（23:5x 空 campaign 检查 dry-run 0 个 EMPTY）。在跑 24 支（MY 13 / SG 11），日预算 RM600 不变。
  **11/30 00:01 已开（send_later trig_01LytFaEFjoKqUArftsvbCqm，`execute_open_bonews_1130.py` confirm=true）**：只开 campaign 层 (Webinarkit) STOCKBLOOM | CBO · BO | 1-1-3 | 1130 · campaign 120252152142080329、CBO · NEWS | 1-1-3 | 1130 · campaign 120252152143790329（各 CBO RM100）；6 支 ad ✅ 回读三层 ACTIVE、effective_status ACTIVE（BO › 用我的方法 120252152143240329 / 年纪大 120252152143340329 / 决定变少 120252152143500329；News › 用我的方法 120252152144550329 / 年纪大 120252152144930329 / 决定变少 120252152145070329）；版位读回 = facebook + instagram + whatsapp + threads，IG 只留 explore_home，无 AN。开时周期花费 RM3,655。owner 21:47 被告知两支「用我的方法」副本会一起开、00:00 前没回 = 照原定。在跑 30 支（MY 19 / SG 11），日预算 **RM800（MY 600 / SG 200）**，到 12/02 15:00 约 RM5,755（推算）。
  **11/30 09:5x 晨报：Paid 第 847 行（11/25 银行转账，之前没有电邮电话 = 当空白行）owner 已补上联系资料 → 是 11/25 场的新成交（经广告）**（`report_korea_sale_1130.py`，不印个资）：这位买家唯一一次报名 = 11/23 webinar_nov25 · (Webinarkit) STOCKBLOOM | LOW CPL · Broad | 1-1-3 | 1120 › Broad | MY 28+ · freestyle: korea（Instagram_Stories）= 新名单，按 11/25 规则算这支 ad 的成交。monitor 09:40 读到 `[keep] … ad 120251993988780329 … CPA=951(60d 1 sale,11d) (within_threshold)`（周四起 RM451 / 17，CPL 27，在跑）。11/25 场经广告成交 → **4 笔**（MY BROAD MY 用我的方法 · MY NV Broad V2 炒了五年 · MY LOW CPL korea · SG BROAD SG 我跟你讲〔已删〕）+ 1 笔旧名单无 UTM 重报。Paid 另有 6 行日期 12/02、无 Channel / Source = 空白行。
  **11/30 10:xx owner「照建议」（SG 3 支「用我的方法」被拒删掉后，MY / SG 其余副本怎么处理）= 定案**：在投放的 MY 3 支照跑——BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · ad 120251456458520329、CBO · BO | 1-1-3 | 1130 › Business Owner | MY 28+ · ad 120252152143240329、CBO · NEWS | 1-1-3 | 1130 › News | MY 28+ · ad 120252152144550329；没在投放、只靠上层关着的 8 支 ad 层 PAUSED（`execute_pause_yongwode_copies_1130.py`，守门 = 「用我的方法」ad 层 ACTIVE 减 3 支留的必须刚好是这 8 支、都没在投放；dry-run → 执行，✅ 回读 META MCP 8 支 PAUSED / PAUSED、3 支留的 ACTIVE / ACTIVE）：MY PURCHASE LAL 5% MY | 1-1-5 | 1022 › Purchase LAL 5% | MY 28+ · ad 120251533792600329、WINNERS MY | 1-6-6 | 1022 › Broad · 用我的方法 将多 | MY 28+ · 将多 · ad 120251548162210329；SG ANDRO POOL 30+ | 0922 › Broad Pool SG 30+ · ad 120249526330110521、TRAVEL | 1-1-5 | 1017 › Travel | SG 28+ · ad 120249918412340521、BUSINESS OWNER SG | 1-1-5 | 1023 › Business Owner | SG 28+ · ad 120250027168150521、DAY TRADING SG · ALL LANG | 1-1-4 | 1026 · ad 120250072523590521、PURCHASE LAL 5% · ALL LANG | 1-1-4 | 1026 · ad 120250072527730521、BROAD SG · ALL LANG | 1-1-4 | 1026 · ad 120250072533550521。不加 🚫、不进 banned_creatives（同例外 C）；这 8 支 = owner 决定关的，不得自动开回。campaign 本来都 PAUSED，空 campaign 规则不适用；日预算不变。3 支在跑的若被拒，立刻报告、建议 DELETE、不申诉。
  **11/30 ~10:4x owner「有需要加预算的吗」→「两个都加」= 定案**（META MCP 11/26–11/30 campaign 每天数据）：(Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017 · campaign 120251454704570329（周四起 RM474 / 17，CPL 28，在跑只剩 用我的方法 · ad 120251456458520329，1 单，cpa.hold 到 12/02）、LOW CPL · Broad | 1-1-3 | 1120 · campaign 120251993985380329（RM484 / 18，CPL 27，korea · ad 120251993988780329 1 单 CPA 951；周日起变慢 RM160 / 2）CBO **RM100 → RM120（+20%）**（`execute_raise_2_1130.py`，守门 = 名字 / ACTIVE / 现预算刚好 RM100；dry-run → 执行，✅ 回读两个 RM120、campaign ACTIVE；3 支 ad 改预算后 effective_status IN_PROCESS，待确认回 ACTIVE）。不加：BEST CPA 1120（CPL 44 / 0 单）、CBO · LUX BEER OMAKASE（CPL 68 / 0 单）、两个 1130 CBO（才开 10 小时）、SG 两个 CBO（CPL 89；BO NEWS BEER 剩 6 支 RM100 / 0）。日预算 → **RM840（MY 640 / SG 200）**，到 12/02 15:00 约 RM5,830（推算，未验证）vs 关停线 RM6,200。
  **12/01 ~10:1x owner「有什麼需要我做決定的嗎」→ AskUserQuestion 选「两个各加到 RM120」（我推荐 RM150）= 定案**：(Webinarkit) STOCKBLOOM | CBO · BO | 1-1-3 | 1130 · campaign 120252152142080329（11/30–12/01 RM180 / 5）、CBO · NEWS | 1-1-3 | 1130 · campaign 120252152143790329（RM181 / 4；11/30 两个都花超 RM100）CBO **RM100 → RM120**（`execute_raise_1130cbos_1201.py`，dry-run → 执行，✅ 回读两个 RM120、campaign ACTIVE；6 支 ad 改预算后 IN_PROCESS，11:03 META 读回 6 支 ACTIVE）。日预算 → **RM880（MY 680 / SG 200）**，到 12/02 15:00 约 RM5,920（推算，未验证）vs 关停线 RM6,200。
  **12/01 11:01 monitor 关 MY 2 支（规则正确，不得自动开回；activity log 11:01 STOCKBLOOM-ADS 对得上）**：CBO · LUX BEER OMAKASE | 1-3-3 | 1120 › Omakase | MY 28+ · 决定变少 · ad 120251995668060329（周四起 RM81.14 / 0，60 天 0 单，`zero_results_over_min_spend`）、BEST CPA · Broad | 1-1-3 | 1120 › Broad | MY 28+ · 盖电脑 · ad 120251993984490329（RM80.71 / 1，CPL 80.71 > 80，`cpl_over_threshold`，60 天 0 单）。空 campaign 检查 dry-run 0 个 EMPTY（BEST CPA 剩 年纪大 · ad 120251993983160329；LUX BEER OMAKASE 剩 7 支）。在跑 28 支（MY 17 / SG 11），日预算 RM880 不变。
  **12/01 owner 转来 Meta 邮件「Your ad will remain rejected」**（Video：用我的方法 · [SG] MTC X SB · Beer | SG 28+）= [SG] CBO · BO NEWS BEER | 1-3-3 | 1126 › Beer | SG 28+ · 用我的方法 · ad 120250808669380521（ad set 120250808668450521）：11/29 17:17 被拒、11/30 09:42 我们已 DELETE（activity log），复审（owner 那边申请）结果 = 仍被拒。我们不申诉。12/01 META 读回：SG 25 支「用我的方法」全部 PAUSED、0 被拒；MY 3 支在跑的仍 ACTIVE、0 被拒。**owner 选「照跑到周三 15:00」= 定案**：MY 3 支（BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · ad 120251456458520329、CBO · BO | 1-1-3 | 1130 › Business Owner | MY 28+ · ad 120252152143240329、CBO · NEWS | 1-1-3 | 1130 › News | MY 28+ · ad 120252152144550329）照跑，不 PAUSE、不加 🚫；若被拒立刻报告、建议 DELETE、不申诉。**直播后问 owner：下期要不要把「用我的方法」放进禁跑名单。**
  **12/01 16:00 monitor 按 SG 0 报名门槛 RM80 关 [SG] CBO · BO NEWS BEER | 1-3-3 | 1126 › Business Owner | SG 28+ · 决定变少 · ad 120250808665630521**（周四起 RM80.60 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 16:00 STOCKBLOOM-ADS 对得上；15:47 汇报已预告）= 规则正确，不得自动开回；CBO · BO NEWS BEER 还有 5 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 27 支（MY 17 / SG 10），日预算 RM880 不变。
  **12/01 18:00 monitor 按线关 CBO · LUX BEER OMAKASE | 1-3-3 | 1120 › Luxury Goods | MY 28+ · 决定变少 · ad 120251995655320329**（周四起 RM80.83 / 1，CPL 80.83 > 80，`cpl_over_threshold`，60 天 0 单；activity log 18:00 STOCKBLOOM-ADS 对得上；17:47 汇报已预告）= 规则正确，不得自动开回；LUX BEER OMAKASE 还有 6 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 26 支（MY 16 / SG 10），日预算 RM880 不变。
  **12/02 07:20 monitor 按 SG 0 报名门槛 RM80 关 [SG] CBO · BO NEWS BEER | 1-3-3 | 1126 › Business Owner | SG 28+ · 年纪大 · ad 120250808663920521**（周四起 RM80.74 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 07:20 STOCKBLOOM-ADS 对得上；12/01 23:47 汇报已预告）= 规则正确，不得自动开回；Business Owner | SG 28+ 组已无在跑 ad，campaign 还有 News / Beer 在跑（空 campaign 检查见当次 dry-run）。在跑 25 支（MY 16 / SG 9），日预算 RM880 不变（CBO）。
  **12/02 08:40 monitor 按线关 CBO · LUX BEER OMAKASE | 1-3-3 | 1120 › Omakase | MY 28+ · 年纪大 · ad 120251995670340329**（周四起 RM160.38 / 2，CPL 80.19 > 80，`cpl_over_threshold`；activity log 08:40 STOCKBLOOM-ADS 对得上；12/01 汇报连续预告「接近线」）= 规则正确，不得自动开回；LUX BEER OMAKASE 还有 5 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。在跑 24 支（MY 15 / SG 9）。09:48 周期花费 RM6,041，report_watch_hourly 线性推算约 14:08 碰关停线 RM6,200（未验证）。
  **12/02 13:40 周期花费碰 RM6,200 关停线（monitor SPEND CAP：RM6,201.74）→ monitor `CAP-PAUSE` 两个账户全部 8 个 ACTIVE campaign**（activity log 13:40 STOCKBLOOM-ADS 8 条 Active→Inactive 对得上；13:5x META 读回两账户 0 个 ACTIVE campaign、0 支在投放）：MY BROAD MY | 1-1-5 | 1017 · 120251454704570329、BEST CPA · Broad | 1-1-3 | 1120 · 120251993979260329、LOW CPL · Broad | 1-1-3 | 1120 · 120251993985380329、CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · 120251995650640329、CBO · BO | 1-1-3 | 1130 · 120252152142080329、CBO · NEWS | 1-1-3 | 1130 · 120252152143790329；SG CBO · LAL INVEST LUX | 1-3-3 | 1120 · 120250705919180521、CBO · BO NEWS BEER | 1-3-3 | 1126 · 120250808660410521。ad / ad set 层没动。到周三 15:00 前有人开回会被下一轮再关；15:00 后 cap 不再动作，campaign 保持 PAUSED，下期由 owner 自己开。这期最终（周四 11/26 起，Meta，report_watch_hourly 13:49）：MY RM3,976 / 94 报名 CPL 42、SG RM2,227 / 28 CPL 80，合计 RM6,203 / 122 = CPL 51。两小时汇报改回「有变化才发」；owner 开新一期后恢复完整汇报（要先给新上限数字）。
  **12/02 15:2x owner「星期四 0:00 重开这些关掉的广告」= 上面 13:40 被上限关的 8 个 campaign** → AskUserQuestion 一题一题：① 3 支 MY「用我的方法」（BROAD MY 1017 › ad 120251456458520329、CBO · BO 1130 › ad 120252152143240329、CBO · NEWS 1130 › ad 120252152144550329）选「照开 24 支」= 一起开，不禁、不加 🚫（12/01「照跑到周三 15:00」的延续；若被拒立刻报告、建议 DELETE、不申诉）；② 新一期上限选「RM6,250」→ **PR #103（c663cb4）** 两个 config `spend_cap` start **2026-12-03** · end **2026-12-09 15:00** · cap 6250 / buffer 50 = 关停线 **RM6,200**（MY 5.0 + SG 合计）；新测试 `test_live_configs_cap_window_is_the_dec09_cycle` 读正式 config（12/03 00:00 前不生效、只算 12/03 起花费、12/09 15:00 停），旧 config 失败、新 config 通过，全部 106 测试过；分支 monitor dry-run MY 46833919564 / SG 46833922512 成功。重开脚本 `execute_reopen_cap8_1203.py`（只开 campaign 层、ad / ad set 不开、守门 = (Webinarkit) / 无禁跑被拒上膛 / 周期花费未到线 / 12/03 00:00 前不写、读回每支 ad）12/02 15:38 dry-run 通过：8 个 campaign、24 支会投放（MY 15 / SG 9），CBO 合计 RM880（MY 680 / SG 200）。**12/03 00:00 send_later trig_01T7SD9D8ffTApn4yZ9KH2Zx 执行**，01:00 只读检查 trig_017usbCFTkD5FKTUBFuq5JH1。⚠️ BROAD MY › 用我的方法 · ad 120251456458520329 的 cpa.hold_ad_until 12/02 到期（测试证明 12/03 起硬线照判；会不会被关看实际 60 天 CPA，未验证）；LOW CPL › korea · ad 120251993988780329 12/03 满 14 天（cpa.conversion_days 14），60 天 CPA 约 1,229 / 1 单 → 可能被硬线关（未验证）。被 monitor 关 = 规则执行，不得自动开回。
  **12/02 ~21:5x owner「我这里有了新的视频剪好了」→「全部 9 支」→「你先建在 SG 试试看 能不能降低 CPL，但是建之前，先 propose 给我建构」+ 给了 9 支脚本**：剪辑师文件夹「9月份新拍脚本」(18HMl3DOaLf29Uhrv6IjpNw6ueqgYECkb) 里还没建过的 9 支，SA 可读副本「DEC build · …」在 1j4jWK5qVxL3mGM5WrU6TloHP-tV4kzmy：SC 09=Video 9 1分钟说服你(1seB81miBQtuvnVecyt_DuDfTXV-fByTx) · SC 10=Video 10 怕的不是交易(1BdxkSuPB08BRTA3bOwSfcfTVVDV4cRoy) · SC 11=Video 11 我操盘的钱不是我的钱(106-iy3QvHHc1QyTU9OY7eJysjY0xMS69) · SC 12=Video 12 星期二下午两点(1mTc4gOYjpFQoTmmSX7gVbz-Wofdv0QHn) · SC V3(II)#=Video 3 怕的其实是不懂(133v2TDOoPEyrJBPeVh7OFspHDKg6uXNB) · SC SEP 06#=Video 6 如果你收入不错(1mJQfWZJztDpmIz0JdMNobA9BorzeBIJN) · SC SEP 07#=Video 7 收入会停(1fg9odmlGNrzh6mKBu0udaAea88tMczCP) · SC SEP H1#=Hook 1 接 SEP 03 正文(1GrlyuIK2Nxvne0ft1clBlGz7KbpXj8ST) · SC SEP Freestyle#=考的是纪律(1nHSUJAopY6VeI-4bBspPhDrPgdK8Ygku)。`report_video_frames_1202.py`（每 3 秒一帧）+ `report_video_hook_1202.py`（H1 / SEP 06 前 5 秒）逐支核对：9 支文件 ↔ 脚本全部对上。合规：只有 Video 6、Video 12 抽样干净；Video 11 有「去创造交易盈利」+ 数美金；其余 6 支有学员赚钱 / 出金截图、「每周盈利」、「Propfirm 其实很容易」「考试没有那么难」等（V3(II) 是「不是怕交易」角度）。**owner「我要你全部都建，不要理什么禁用内容」= 本人例外**：9 支都建（照新视频规则先 propose 结构 + 文案，approve 才建，PAUSED）；~~我们写的文案仍照合规写~~（作废，见下）。若被拒：立刻报告、建议 DELETE、不申诉（照旧）。⚠️ SC 09 / SC 10 / SEP 07 截图里有旧场次「11 月 11 号（星期三）7:45PM」，已告知 owner。
  **12/02 文案定案**：owner「全部重写。你没有跟着我原本的文案方式写给我。很随便！」→ 改照 11/10 Video 57–61 格式（🔴 标题 = Meta Headline，视频下方报名按钮旁；文案 = 视频上方 Primary text，从 emoji 句开始）→ owner「我不要你 文案按合规写！！！」= **本人例外：这 9 支文案照脚本卖点写**（学员 withdraw 4k、每周盈利、Prop Firm 很容易、用别人的资金规模去创造交易盈利等）→ owner「approve」。Notion Video 62–70 已写（`execute_notion_rows_1203.py`，回读 9/9 ✅）；spec `scripts/specs_newvideo_1203.json`。结构 owner「只建 Broad」：SG 1 个 campaign、9 个 ad set Broad | SG 28+ · V6/V7/H1/FS/V9/V10/V3/V11/V12 各 RM50（ABO）。
  ⛔ **12/02 22:4x owner「先暂停，全部换去 http://soochenginvesting.com/ 下一场换老师直播」**：我把 00:00 重开排程 trig_01T7SD9D8ffTApn4yZ9KH2Zx + 01:00 检查 trig_017usbCFTkD5FKTUBFuq5JH1 **停用（enabled=false，未删）**→ 12/02 13:40 被上限关的 8 个 campaign / 24 支（Webinarkit 链接）**12/03 00:00 不开**，等 owner 另外决定。范围 AskUserQuestion → **「只有 9 支新视频」**换新链接；旧 24 支保持关着。
  新页实测（curl，只读）：soochenginvesting.com 不带参数 → /register-page，带 UTM → /1-page-187152?utm…（UTM 保留）；两页都是 12 月 9 号（星期三）7:45PM 报名表、有同一段 UTM tracking code（Custom Field 2–5）、表单 redirectUrl = https://soochenginvesting.com/thank-you；/thank-you 有 pixel 1338380974889410 + 2602956993413536 PageView。现有报名转化（SG 1614065190214320 / MY 1048291251556714 «WED WEBINARKIT REGISTER»，pixel 1338380974889410）规则 = URL 含 webinarkit-thankyou-327933 → 新页报名**不会**被算（推论）。→ 新建 SG 转化 «LIVE REGISTER (SG) · thank-you»（pixel 1338380974889410 · PageView · URL 含 https://soochenginvesting.com/thank-you）。未验证：/thank-you 是否只有这个报名页在用。
  ⚠️ monitor 只判 promoted_object.custom_conversion_id 在 `meta.custom_conversions` 里的 ad（monitor_cpl.py 323–327，否则 skip）→ 新转化 id 要加进 config.sg.yaml，monitor 才会对这 9 支套 RM80。build 时 dry-run 抓到模板 ad set 的 promoted_object 带旧 pixel_rule（webinarkit-thankyou）→ 改成新建 promoted_object、每个 ad set 回读转化。
  owner「照 dry-run 建」→ `execute_build_newvideo_1203.py`：(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203（不再带 (Webinarkit)；含 NEW VIDEO → override RM80）· 链接 https://soochenginvesting.com/ · 版位不写（owner 在 Ads Manager 改）。
  **12/02 22:5x owner「0:00 定好的开广告任务不要开了。等我调整好后台，我才手动自己开」= 定案**：00:00 重开 / 01:00 检查两个排程读回 enabled=false；8 个被上限关的 campaign（含 24 支 Webinarkit 链接 ad）**只由 owner 本人手动开**，我不开、不排程开；两小时汇报排程 trig_01KLefTqUatTBvX1135EcxPX 已改：保持「有变化才发」，owner 开了才恢复完整汇报（先确认新一期 Register Source 标签）。spend_cap（PR #103，12/03 00:00 → 12/09 15:00，关停线 RM6,200）照旧生效。
  新转化已建：SG «LIVE REGISTER (SG) · thank-you» **1030018549410749**（第一次 build run 46905764702：转化 + V6 / V7 creative 建好后，H1 creative 遇 Meta「Something went wrong. Please try again later」400 → 加等视频 ready + 重试，第二次 run 续建）。monitor 认新转化 = **PR #104**（config.sg.yaml custom_conversions 加 1030018549410749；新测试旧 config 失败 / 新 config 通过；107 测试过）——**等 owner 说合并**；合并前 monitor 不判这 9 支。
  **12/02 23:2x 建好（第三次 run，`execute_build_newvideo_1203.py`；第二次 run 46906776998 建 ad set 时 Meta「promoted object invalid combination」→ 改成照 Ads Manager 模板格式：pixel_id + OTHER + pixel_rule（新转化的规则）+ custom_conversion_id；另：Meta 会在 API 建的 creative 名字后面加「 日期-hash」，复用改成「名字开头 + 文案/标题/链接完全一致」）**：
  (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · campaign **120250907821230521** · ABO · 回读 PAUSED › 9 个 ad set 各 RM50（Advantage+，建议 28–65，SG，版位没写 = 自动，含 AN / IG Explore，由 owner 在 Ads Manager 改）：
  V6 如果你收入不错 · adset 120250907871140521 · ad 120250907871940521｜V7 收入会停 · adset 120250907873100521 · ad 120250907874290521｜H1 交易 Prop Firm 其实很容易 · adset 120250907874940521 · ad 120250907876290521｜FS 考的是纪律 · adset 120250907877270521 · ad 120250907878320521｜V9 1 分钟说服你 · adset 120250907879300521 · ad 120250907880240521｜V10 怕的不是交易，是不懂 · adset 120250907880620521 · ad 120250907881300521｜V3 怕的其实是「不懂」 · adset 120250907882420521 · ad 120250907883520521｜V11 我操盘的钱，不是我的钱 · adset 120250907885010521 · ad 120250907885920521｜V12 星期二下午两点 · adset 120250907886280521 · ad 120250907887020521。
  ad 层 ACTIVE（送审中），campaign PAUSED = 不花钱；每个 ad set 回读转化 = 1030018549410749、无 webinarkit。前两次 run 留下的重复视频 / creative 没挂在任何 ad 上（无害）。campaign 只由 owner 开；开之前 PR #104 要先合并。
  **12/02 23:2x owner「合并」→ PR #104 squash 合并（5bf6658）**：config.sg.yaml custom_conversions = 1614065190214320（Webinarkit）+ 1030018549410749（LIVE /thank-you）。main 上 SG monitor dry-run run 46914851842 成功（当时 0 支在跑 → evaluated 0）；这 9 支开了以后照 NEW VIDEO RM80 判 = 测试 `test_live_sg_config_judges_the_live_register_conversion` 证明（还没实跑）。工作分支已 merge main。campaign 120250907821230521 仍由 owner 自己开。
  **12/02 23:12–23:21 Meta 9 支全部过审**（activity log：Pending Review → Active，0 被拒）；campaign 仍 PAUSED、RM0。23:47 检查：两账户 0 个 ACTIVE campaign、无人为改动；Paid 表 12/02 场 7 行（第 849–855 行）都没有电邮电话 = 暂时 0 笔可认成交（第 849 行写了银行转账，补上资料后再认）。
  **12/03 07:47 检查：12/02 场第 1 笔经广告成交**（`report_buyer_regs_1128.py`，不印个资）：Paid 第 850 行（12/02，stripe）这位买家唯一一次报名 = 11/30 webinar_dec2 · (Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · Video：用我的方法 · ad 120251456458520329（META 读回：11/26–12/02 RM784.83 / 28 报名）= 这支 ad 继 11/25 场后第 2 单。第 849 行（12/02 银行转账）= 旧名单（05/28 webinar_jun3 经 WhatsApp 首报名，12/02 报 webinar_dec9 不带 UTM）→「旧名单无 UTM 重报」，不算广告。第 851–855 行仍无电邮电话 = 空白行。周期 11/26–12/02 RM6,206 / 1 笔经广告成交（暂时）。报名表已出现下一场 Source 标签 `webinar_dec9`（12/02 已有 5 笔，都不带 UTM）→ 12/03 09:5x `report_utm_cycle.py` 改成 SRC "dec9" / START (2026,12,3)；`report_register_sources_1126.py` 的日期过滤修好（原本用字串比较，漏掉 12 月的行）。两账户 0 个 ACTIVE campaign、无人为改动；monitor 夜间全部成功、SPEND CAP 12/03 起 RM0。
  **12/03 11:05–11:12 owner 本人（Power Editor）开新一期 = 有效**（activity log 读回）：MY 开 5 个旧 campaign（非 Webinarkit，各 CBO RM200 = **MY RM1,000**）——STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 · 120251391222070329、LUXURY MY | 1-1-4 | 1012 · 120251390705930329、BROAD MY 30+ | 1-1-5 | 1008 · 120251329174460329、BUSINESS OWNER | 1-1-5 | 1008 · 120251329164100329、DAY TRADING | 1-1-5 | 1008 · 120251329144280329，每个 3 支在投放（korea / 盖电脑 / 年纪大，共 15 支；🚫 赚美金副本 ad 层仍 PAUSED）；(Webinarkit) BROAD MY 1017 开了又关。SG 开 (LIVE) NEW VIDEO 1203（9 组各 RM50 = RM450；11:08 9 组改了受众/版位、11:09 换新 creative，11:12 Meta 过审）+ [SG] ANDRO POOL 30+ | 0922 · 120249526319970521（CBO RM65：video 1：用我的方法 · ad 120249526330110521〔11/30 照建议关的那支，owner 11:11 本人 ad 层开回〕、重拍：Video 6：我跟你讲！ · ad 120249526328340521）+ [SG] BROAD SG 25+ | 0911 HOOK 重拍 · 120249390872620521（Broad SG 30+ · adset 120249390885590521 RM195：HOOK：Video 12：不选 forex 不选黄金 · ad 120249390893070521）；SG 另有 5 个旧 campaign 11:10 开、11:11 又关。合计 **RM1,710/天（MY 1,000 / SG 710）**。旧 campaign 报名转化 = pixel 2602956993413536 的 CompleteRegistration 标准事件（monitor 照判：11:20 MY 15 支线 RM60、SG 12 支线 RM80）；新报名页表单 formSubmissionEvent = CompleteRegistration、两个 pixel 都有 init → 应该会算到（未验证，等第一笔真报名）。链接：SG 0911 HOOK / LIVE 读回 = soochenginvesting.com；MY 15 支 + SG ANDRO POOL 2 支是 page post，token 读不到链接（未验证）。
  **12/03 ~11:3x owner「建新广告在 MY，受众你建议我」→ AskUserQuestion 一题一题：受众「News | MY 28+」（我推荐；`report_audiences_1119.py` 12/03 11:25：MY News 10/29 起 RM2,338 / 33 真报名 / 1 单，Paid 4 月起 52 单；MY 在跑的 5 个受众不重叠）→ 视频「SG 那 9 支新视频」→ 结构「9 组各 RM50」**。dry-run 通过后建好（`execute_build_newvideo_my_1203.py`，adbot-ops run 47032989154）：
  (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · campaign **120252220777470329** · ABO · 回读 PAUSED › 9 个 ad set News | MY 28+ · <label> 各 RM50（兴趣 26 个复制自 CBO · NEWS 1130 › News | MY 28+ · 120252152143900329，硬锁 28–65，Advantage+ 关；版位没写 = 自动，含 AN / IG Explore，由 owner 在 Ads Manager 改）：
  V6 adset 120252220786290329 · ad 120252220786780329｜V7 120252220787670329 · 120252220788490329｜H1 120252220788700329 · 120252220789140329｜FS 120252220789310329 · 120252220790090329｜V9 120252220791070329 · 120252220794210329｜V10 120252220796780329 · 120252220799650329｜V3 120252220799910329 · 120252220800290329｜V11 120252220800580329 · 120252220801300329｜V12 120252220801580329 · 120252220802570329。
  文案 / 标题 = Notion Video 62–70（同 SG，owner 例外；文案本来就写马来西亚 / RM）；视频重新上传到 MY；链接 https://soochenginvesting.com/；page / IG / url_tags 来自 config.my5.yaml。新 MY 转化 «LIVE REGISTER (MY) · thank-you» **1743307477365180**（pixel 1338380974889410 · PageView · URL 含 /thank-you），9 组回读转化都是它。读回：3 支已过审（CAMPAIGN_PAUSED）、6 支审核中。monitor 认新转化 = **PR #105**（config.my5.yaml custom_conversions 加 1743307477365180；新测试旧 config 失败 / 新 config 通过；108 测试过）→ **owner「合并」→ 12:4x squash 合并（48bd28c）**；main 上 MY monitor dry-run run 47037686568 成功（15 支旧 ad 照判、0 支会关；周期花费 12/03 起 RM128.52 = 已开始花钱）。新 campaign 仍 PAUSED，只由 owner 开；开了以后照 NEW VIDEO RM80 判 = 测试证明（还没实跑）。
  **12/03 13:14–13:47 owner 本人（Power Editor）= 有效**：13:14 MY 5 个旧 campaign（ENGAGED SHOPPER 1012 / LUXURY MY 1012 / BROAD MY 30+ 1008 / BUSINESS OWNER 1008 / DAY TRADING 1008）CBO RM200 → **RM100**；SG [SG] BROAD SG 25+ | 0911 HOOK 重拍 › Broad SG 30+ · adset 120249390885590521 RM195 → RM60 → RM50。13:46 MY NEW VIDEO 1203 的 9 组拿掉 IG Explore（留 Explore home；**Audience Network 仍开着**）→ 9 支换新 creative、重新送审；13:47 开 (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · campaign 120252220777470329。13:58 读回 9 支过审、RM0。
  **12/03 13:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] BROAD SG 25+ | 0911 HOOK 重拍 › Broad SG 30+ · HOOK：Video 12：不选 forex 不选黄金 · ad 120249390893070521**（RM89.25 / 0，60 天 0 单，`zero_results_over_min_spend`；activity log 13:40 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回。**13:5x 常设规则关空 campaign** [SG] BROAD SG 25+ | 0911 HOOK 重拍 · campaign 120249390872620521（ABO，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。日预算 → **RM1,465（MY 950 / SG 515）**，周期 12/03 起 RM392（13:58）→ 约 12/07 周一 13:00 碰 RM6,200（推算）。
  **12/03 14:0x owner AN 决定（AskUserQuestion）**：两账户在跑 24 组（MY 新视频 9 / MY 旧 5 / SG 新视频 9 / SG ANDRO POOL 1）META 读回都开着 Audience Network → owner 选 **「只拿掉 MY 新视频 9 组」**，其余照旧保留 AN。owner 问「你自己改还是我改？」→ 照 11/19 规则 **owner 在 Ads Manager 改**（我不用 API 写版位），改完我用 META MCP 读回。
  ⚠️ **报名表 vs Meta（12/03 13:54，`report_dec9_regs_1203.py`，今天、同 campaign + 同 ad 名）**：MY 报名表 7 笔 vs Meta 标准报名 3——BROAD MY 30+ 1008 › 年纪大 · ad 120251329247760329 报名表 2 / Meta 0、LUXURY MY 1012 › 盖电脑 · ad 120251390711070329 1 / 0、DAY TRADING 1008 › korea · ad 120251329160210329 2 / 1；SG (LIVE) H1 · ad 120250907876290521 报名表 1 / Meta 自订转化 0。13:58 Meta 账户层 MY 升到 5（Meta 晚回传在补，未验证）。monitor 只看 Meta 数 → 报名表有报名的 ad 可能在 RM60 被当 0 报名关（未发生）。另：旧 1008 ad 的 UTM ad set 名是「… | MY 30+」、Meta 是「… | MY 28+」→ monitor 严格成交比对认不到这些位置的成交（按代码推论，未验证）。
  **12/03 14:2x owner「确保现在的广告都是带去 https://soochenginvesting.com/register」→ 实测（curl 各 6 次，只读）**：`soochenginvesting.com/` 和 `/register` 都随机跳到同两页 /1-page-187152 或 /register-page（两页都是 12 月 9 号 7:45PM 报名表、表单 CompleteRegistration、跳 /thank-you、两个像素）——疑似网站分流轮换（未验证是不是故意）。新视频 18 支（MY 9 + SG 9）链接 = `https://soochenginvesting.com/`（META 读回 creative link_url）→ 落地页跟 /register 同一组。旧 17 支（MY 1008/1012 15 + SG ANDRO POOL 2）是专页贴文，链接读不到（权限不足，未验证）；报名表今天 7 笔旧广告报名都在 webinar_dec9。旧贴文若仍是 `/webinarkit-register-wed` → 现跳 …-527570-516624 / …-511072-968125（也是 12/9）。**owner 选「不改」**：新视频 18 支链接不动。
  **12/03 14:3x owner「AN 我拿掉了」→ META 读回 ✅**：(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 的 9 组 publisher_platforms = facebook + instagram + whatsapp + threads（IG 只留 explore_home），**无 Audience Network**。9 支 ad 换了新 creative、IN_PROCESS（重新处理 / 送审），RM0–0.25；下一次汇报确认回 ACTIVE、无被拒。「允许在已排除版位少量花费」这一项读回看不到（未验证）。
  **12/03 14:49 新报名页在 SG 第一次对上（`report_dec9_regs_1203.py`）**：(LIVE) [SG] NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · H1 · ad 120250907876290521 RM7.30 → Meta 自订转化 1030018549410749 = 3、像素标准 CompleteRegistration = 2、报名表 webinar_dec9 = 2（FB 动态 / FB Reels）→ 新转化会算到报名（这一支实测）；3 vs 2 原因未验证。MY 旧 1008/1012 仍是报名表 7 / Meta 标准 3（每支 ad 口径）。
  **12/03 15:0x owner「每 2 个小时才汇报我」**：只剩两小时汇报（trig_01KLefTqUatTBvX1135EcxPX，07:47–23:47 奇数整点）会发讯息；SG 偶数整点检查（trig_01Qe7BnvZVHtCZcCdaLnbRAB）和 09:52 晨报（trig_01Fm8uXBedWod4DYsfNgRf9t）都停用（enabled=false，未删）。SG 变化、monitor 关停、被拒、人为改动、报名表 vs Meta 全部放进下一次两小时汇报；09:47 那次另加晨报项目（Paid 成交归属 `report_buyer_regs_1128.py`、夜间总结）。owner 在对话里问，照常随时回答。
  **12/03 16:01 monitor 按 MY 0 报名门槛 RM60 关 STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1008 › Business Owner | MY 28+ · Video：freestyle korea · ad 120251329171570329**（RM60.25 / 0，报名表也 0，60 天 0 单，`zero_results_over_min_spend`；activity log 16:01 STOCKBLOOM-ADS 对得上；15:47 汇报已预告）= 规则正确，不得自动开回；BUSINESS OWNER 1008 还有 盖电脑 / 年纪大 在跑（空 campaign 检查 dry-run 0 个 EMPTY）。17:50 报名表 vs Meta（每支 ad）：MY 10 vs 6（MY 新视频 V9 · ad 120252220794210329 第一笔被新 MY 转化 1743307477365180 算到 ✅）；SG 2 vs 3。在跑 34 支（MY 23 / SG 11），日预算 RM1,465 不变。
  **12/03 19:20 monitor 按线关 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 › Engaged Shopper | MY 28+ · Video：freestyle korea · ad 120251391222090329**（RM60.53 / 1，CPL 60.53 > 60，报名表也 1，60 天 0 单，`cpl_over_threshold`；activity log 19:20 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；ENGAGED SHOPPER 1012 还有 盖电脑 / 年纪大 在跑（空 campaign 检查 dry-run 0 个 EMPTY）。19:51 报名表 vs Meta（每支 ad）：MY 10 vs 8（V3 · ad 120252220800290329 Meta 补上 1）；SG 2 vs 3。SG ANDRO POOL › 用我的方法 · ad 120249526330110521 RM63 / 0，monitor 记 60 天 1 单 CPA 303 → 按代码到 RM80 应是成交保护、RM120 才按上限判（未实跑）。在跑 33 支（MY 22 / SG 11）。
  **12/03 23:4x 检查（monitor 15:40Z 实跑判词）**：ANDRO POOL › 用我的方法 · ad 120249526330110521 RM91.38 / 1，CPL 91 > 80 → `[keep] … CPA=331(60d 1 sale) (cpl_high_but_cpa_ok)` = 成交保护已实证（CPL > 120 才按上限关）。19:47–23:47 monitor 0 支关、两账户 activity log 无人为改动。报名表 vs Meta（每支 ad）：MY 19 vs 17、SG 4 vs 5；已关的 ENGAGED SHOPPER korea · ad 120251391222090329 Meta 晚回传变 2 报名（RM62.34）。DAY TRADING 1008 › korea · ad 120251329160210329（RM53 / Meta 1 / 报名表 2）、BROAD MY 30+ › korea · ad 120251329250020329（RM51 / Meta 1 / 报名表 2）都是 60 天 0 单、门槛 60——monitor 只看 Meta，过 RM60 仍 1 报名会按线关（同 19:20 先例，这两支未实跑），已告知 WK。
  **12/04 夜里 monitor 关 2 支（规则正确，不得自动开回；activity log STOCKBLOOM-ADS 对得上）**：05:20 [SG] STOCKBLOOM | ANDRO POOL 30+ | 0922 › Broad Pool SG 30+ · video 1：用我的方法 · ad 120249526330110521（周四起 RM122.05 / 1，CPL 122 > 80×1.5，60 天 CPA 362 / 1 单，`cpa_rescue_over_cap`）；06:20 STOCKBLOOM | DAY TRADING | 1-1-5 | 1008 › Day Trading | MY 28+ · Video：freestyle korea · ad 120251329160210329（RM62.89 / Meta 1，CPL 62.89 > 60，60 天 0 单，`cpl_over_threshold`；报名表 12/03 有 2 笔 = 23:47 已预告的情况，WK 没说保）。07:5x 空 campaign 检查 dry-run 0 个 EMPTY（ANDRO POOL 剩 我跟你讲、DAY TRADING 1008 剩 盖电脑 / 年纪大）。在跑 31 支（MY 21 / SG 10），日预算 RM1,465 不变。
  **12/04 07:47 晨报 Paid**（`report_buyer_regs_1128.py`，不印个资）：第 851 行（12/03 银行转账）= 旧名单（03/28、05/22 带旧 UTM，11/19 nov25 无 UTM，没有 dec2 报名）→ 不算广告；第 852 行（12/03 stripe）= 旧名单（最后一次带 UTM 报名 11/06 nov11 · (Webinarkit) [SG] TRAVEL SG | 1-1-2 | 1030 › Travel | SG 28+，没有 dec2 报名）→ 不算本场广告；第 850 行日期现为 12/03（同一位，BROAD MY 1017 › 用我的方法 · ad 120251456458520329，已记）；第 853–855 行（12/04）无电邮电话 = 空白行。12/02 场经广告成交仍 1 笔。⚠️ MY 旧 1012 LUXURY MY › 盖电脑 · ad 120251390711070329 12/04 00:00–07:48 RM6.51 → Meta 标准报名 3、报名表 1（原因未验证）。
  **12/04 08:40–09:40 monitor 关 6 支（规则正确，不得自动开回；activity log STOCKBLOOM-ADS 对得上）**：SG (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · 08:40 V6 · ad 120250907871940521（RM81.53 / 0，`zero_results_over_min_spend`；09:5x Meta 补算 1 个报名 → 周四起 CPL 81.5 仍 > 80）· 09:20 V7 · ad 120250907874290521（RM81.60 / 0）· V11 · ad 120250907885920521（RM83.02 / 0）· 09:40 V9 · ad 120250907880240521（RM81.45 / 0）· V3 · ad 120250907883520521（RM81.73 / 1，CPL 81.73 > 80，`cpl_over_threshold`）；MY 09:40 STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1008 › Business Owner | MY 28+ · Video：盖电脑，喂！ · ad 120251329166600329（RM60.10 / 0，报名表也 0，`zero_results_over_min_spend`）。都 60 天 0 单。⚠️ 00:40Z 那轮 `gh run view --log` 只回 177 行、没有判词——用 `gh api repos/…/actions/jobs/<job>/logs` 才拿到 V6 那行。09:5x 空 campaign 检查 dry-run 0 个 EMPTY（SG NEW VIDEO 剩 H1 / V12 / FS / V10，BUSINESS OWNER 1008 剩 年纪大）。在跑 25 支（MY 20 / SG 5），日预算 → **RM1,215（MY 950 / SG 265）**；周期 RM2,132 → 约 12/07 周一 18:00 碰 RM6,200（推算）。
  ⛔ **12/04 ~10:5x owner「我发现 live 那个，你建错了，建错 pixel 了。我要你重新建一个。不要我截图给你的。你看我原本的」+「我要 Website completed registration / Per complete registration」+「MY SG 的全部都要重新建。关掉旧的，你昨天建的。」**
  读回（`report_original_setup_1204.py` / `report_original_setup_sg_1204.py`）：owner 原本的 campaign（MY BROAD MY 30+ 1008 / LUXURY MY 1012 / ENGAGED SHOPPER 1012、SG ANDRO POOL 30+ 0922）= 像素 **2602956993413536「STOCK BLOOM X MTC」标准事件 COMPLETE_REGISTRATION**（Ads Manager 结果 = Website completed registrations），广告追踪也是这个像素；我 12/02–12/03 建的两个 (LIVE) 1203 用了像素 1338380974889410 + 自订转化（MY 1743307477365180 / SG 1030018549410749）= 建错。**以后新建 campaign 的报名转化一律照 owner 原本的：pixel 2602956993413536 + COMPLETE_REGISTRATION，不自建自订转化。**
  重建（dry-run → 执行，campaign PAUSED，素材沿用 1203 同文案/标题/链接，受众同 1203，版位没写 = 自动含 AN / IG Explore，由 owner 在 Ads Manager 改）：
  MY `execute_build_newvideo_my_1204.py` → (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · campaign **120252236198990329** · 9 组 News | MY 28+ 各 RM50：V6 adset 120252236199360329 · ad 120252236200070329｜V7 120252236200420329 · 120252236201230329｜H1 120252236201800329 · 120252236202740329｜FS 120252236203560329 · 120252236204450329｜V9 120252236204740329 · 120252236205060329｜V10 120252236205710329 · 120252236206540329｜V3 120252236206850329 · 120252236207380329｜V11 120252236207680329 · 120252236208070329｜V12 120252236208740329 · 120252236209370329。
  SG `execute_build_newvideo_sg_1204.py` → (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · campaign **120250930263150521** · 9 组 Broad | SG 28+ 各 RM50（Advantage+ 开、建议 28–65）：V6 adset 120250930264970521 · ad 120250930266810521｜V7 120250930267860521 · 120250930269800521｜H1 120250930270350521 · 120250930273030521｜FS 120250930273650521 · 120250930274710521｜V9 120250930275300521 · 120250930276700521｜V10 120250930278330521 · 120250930279130521｜V3 120250930279940521 · 120250930280700521｜V11 120250930281590521 · 120250930282530521｜V12 120250930283130521 · 120250930283930521。
  18 组回读报名转化 = {pixel 2602956993413536, COMPLETE_REGISTRATION}、18 支 ad 追踪像素 = 2602956993413536，ad 层 ACTIVE 送审中。monitor 照 NEW VIDEO RM80 判（offsite_conversion.fb_pixel_complete_registration）= 新测试 `test_live_my5_new_video_on_standard_complete_registration_uses_rm80` / `test_live_sg_new_video_on_standard_complete_registration_uses_rm80`（110 测试过；不用改 config）。
  旧的两个 campaign 层关掉（`execute_close_live1203_1204.py`，dry-run → 执行，✅ 回读 PAUSED/PAUSED、0 支在投放）：MY (LIVE) … News | 1-9-1 | 1203 · 120252220777470329（关前 9 支在投放）、SG (LIVE) [SG] … Broad | 1-9-1 | 1203 · 120250907821230521（关前 3 支在投放）= owner 定案，不得开回。新的两个只由 owner 开。日预算 → 在投放 RM565（MY 500 / SG 65）；两个 1204 开了 +RM900。
  `report_watch_hourly.py` 12/03 改：报名按 campaign 类别取（(LIVE) = /thank-you 自订转化、旧 1008/1012 = 像素 CompleteRegistration 标准事件、(Webinarkit) = 旧转化），报名表 MY / SG 改成「带 STOCKBLOOM UTM」，AN 提醒只看 MY NEW VIDEO 1203，「不是 (Webinarkit)」提醒改成「在投放的是旧 (Webinarkit) 链接」。
  **12/04 10:20 monitor 按 SG 0 报名门槛 RM80 关 (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · V10 · ad 120250907881300521**（RM83.57 / 0，60 天 0 单，`zero_results_over_min_spend`，SG run 47250792329）= 规则正确；该 campaign 10:5x 已整个关掉（owner 定案）。
  **12/04 11:00–11:23 owner 本人（Power Editor）= 有效**（activity log 读回）：11:00 MY 1204 9 组版位改动（9 支换新 creative）· 11:02 MY 9 组拿掉 Audience Network + 开 MY 1204 campaign · 11:03 MY campaign 改名去掉「(LIVE) 」→ **STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329** · 11:23 开 **[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521**（名字同样没有「(LIVE)」）。META 读回：两个 campaign ACTIVE；18 组 = facebook + instagram + whatsapp + threads，IG 只留 explore_home，**两边都无 Audience Network**（SG 新视频也拿掉了）；18 支过审、在投放（11:28 都还 RM0）。monitor 的 NEW VIDEO（RM80）按名字子串认，改名不影响（11:28 `report_watch_hourly.py` 读到线 80 / 门槛 80）。日预算 **RM1,465（MY 950 / SG 515）**，周期 RM2,229 → 约 12/07 周一 04:30 碰 RM6,200（推算）。
  `report_watch_hourly.py` 12/04 改（6297af5）：只有已关的两个 1203（MY 120252220777470329 / SG 120250907821230521）按 campaign ID 取 /thank-you 自订转化；1204 + 旧 1008/1012 = 像素 2602956993413536 完成报名标准事件；(Webinarkit) 仍按名字前缀。AN 提醒改看两个 1204。
  **12/04 11:40 monitor 按线关 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 › Engaged Shopper | MY 28+ · Video：盖电脑，喂！ · ad 120251391222100329**（RM60.80 / 1，CPL 60.80 > 60，60 天 0 单，`cpl_over_threshold`，MY run 47260905137；activity log 11:40 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；ENGAGED SHOPPER 1012 还剩 年纪大 · ad 120251391222110329（空 campaign 检查 dry-run 0 个 EMPTY）。11:40 那轮 monitor：MY 判 20 支（含 1204 的 9 支）、SG 判 10 支（1204 的 9 支 + ANDRO 我跟你讲）= 1204 已按像素完成报名进 monitor（实跑）。SG 1204 9 支 11:25–11:27 过审，11:34 起陆续投放。在跑 29 支（MY 19 / SG 10），日预算 RM1,465 不变。
  **12/04 11:4x owner：「以后所有老师的直播都是 STOCK BLOOM 开头的。只有录播 是 webinarkit 开头的」+ 排程「9 号、16 号，直播；23 号 webinarkit」= 常设规则**：
  - **campaign 命名**：老师直播周期 → campaign 名以 `STOCKBLOOM` / `[SG] STOCKBLOOM` 开头（不带 `(LIVE)`、不带 `(Webinarkit)`）；录播周期 → `(Webinarkit)` 开头。取代 11/19「开任何广告都要确认 campaign 名前面有 (Webinarkit)」——那条只适用于录播周期。
  - **排程**：12/09（周三）直播 · 12/16（周三）直播 · 12/23（周三）录播 Webinarkit。直播周期（到 12/16 15:00）在投放 (Webinarkit) campaign = 要报给 owner；12/17 起的 12/23 周期才是 (Webinarkit)。`report_watch_hourly.py` 的 (Webinarkit) 提醒只在 12/16 15:00 前生效（`LIVE_CYCLES_END`）。
  - 未定（等 owner 说）：12/23 录播周期的报名转化用哪个（旧 (Webinarkit) 自订转化 1048291251556714 / 1614065190214320，还是像素 2602956993413536 完成报名）、直播 campaign 在录播周期开不开。12/16 前要问。
  **12/04 ~12:0x owner「新视频 4 支，也帮我上在 MY & SG」→ 文案 owner「我感觉你的文案都是我的脚本来的…我要吸睛，高转化…很注重开头前两句的 hook…根据 Meta andromeda 前面就给到我精准受众人群」→ 用 fb-ad-copy-soocheng 格式重写 → 结构 owner「直接在刚刚的 campaign 里，加 ad set + ad，不要开多一个 campaign」→「approve，建完 4 支」**：
  文件核对（get_file_metadata + `report_video_frames_1204.py` 每 3 秒抓帧，4 支 ↔ 脚本全部对上；SA 可读副本「DEC build · …」在 1j4jWK5qVxL3mGM5WrU6TloHP-tV4kzmy）：SC V5(II)# = Video 71 喂！你的单子（141HX0FhNafLxw08EVwyJyczTdc4fEXzu → 副本 1T0eN_gY1ckRgv_3bnx34w8VjHjX8BR4D）· SC V2(II)# = Video 72 60 秒，你试过吗（1_m0WOMKILjjbbn70gqpjTmtiC1aJn_kd → 1gAsLiC1cjSFPewwWkKq69KRueyMljZtN）· SC V5交易老师都不敢讲的事实# = Video 73（1TP8vvdhWCLuGuWagzMLP5m1K6q_iOdoT → 1VXcKdAAZhW41m6AyFtVESQuPb1Zppx7Q）· SC V12# = Video 74 为什么我做期货（1jwMyI76bYXsgAGx8xpqIBGj_AqYKHekW → 1hf9cHd7VWqEAooEV3dqtRAseD3o2CJvc）。
  风险已先告知 owner（他仍要 4 支都建 = 本人例外）：V2(II) 画面有 300 美金道具钞票 +「你敢」角度（名单 B 的 video 2：你敢吗？同角度，新片）；两支 V5 有「0本金」字幕 / 美金钞票 / 横幅「1分钟获利」；V12 是名单 A「炒过那么多，累而且不稳定」同角度的重拍白板版（内容干净）。名字都不在 banned_creatives。若被拒：立刻报告、建议 DELETE、不申诉。
  Notion Video 71–74 已写（`execute_notion_rows_1204b.py`，回读 4/4 ✅；spec `scripts/specs_newvideo_1204b.json`，标题 = 每支第一个 🔴）。建置 `execute_build_newvideo2_1204.py`（dry-run → 执行，adbot-ops run 47268212283）：加进两个在跑的 1204 campaign，**新 ad set 全部 PAUSED**（campaign 本来 ACTIVE；owner 开了才花），ad ACTIVE（送审中）；受众 / 优化 / 报名转化照各自 V6 ad set（像素 2602956993413536 完成报名，回读 ✅）；版位没写 = 自动（含 AN / IG Explore），**owner 开之前要在 Ads Manager 拿掉**；page / IG / url_tags 照 V6 ad；链接 https://soochenginvesting.com/。
  MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329 › News | MY 28+（硬锁 28–65、兴趣 26）· 各 RM50：V5(II) adset 120252237484360329 · ad 120252237486190329｜V2(II) 120252237488170329 · 120252237488980329｜V5 老师 120252237489540329 · 120252237491990329｜V12 期货 120252237492870329 · 120252237493520329。
  SG [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521 › Broad | SG 28+（Advantage+ 开、建议 28–65）· 各 RM50：V5(II) adset 120250931401900521 · ad 120250931402840521｜V2(II) 120250931404170521 · 120250931405380521｜V5 老师 120250931406000521 · 120250931406990521｜V12 期货 120250931407840521 · 120250931409460521。
  8 个 ad set 都开了 = 每天多 RM400（MY 200 / SG 200）。monitor 按 NEW VIDEO RM80 判（名字子串，同 campaign）。
  审核：MY 4 支 12:49–12:53、SG 4 支 13:01–13:04 Meta 全部过审，0 被拒。**13:47 owner 本人（Power Editor）开了 MY 4 个新 ad set**（V5(II) / V2(II) / V5 老师 / V12 期货），同时拿掉 IG Explore（留 Explore home）——⚠️ META MCP 13:5x 读回 **4 组仍有 Audience Network**（effective_publisher_platforms 含 audience_network）；4 支换 creative、重新送审。SG 4 个新 ad set 仍 PAUSED。MY 日预算 → RM1,150（合计 RM1,665），周期 RM2,559 → 约 12/06 周日 18:00 碰 RM6,200（推算）。
  **13:49–13:51 owner 本人开了 SG 4 个新 ad set**（同样只拿掉 IG Explore，activity log 新版位仍列 Audience Network；4 支换 creative 重新送审）。14:0x owner「AN 我拿掉了」→ META MCP 读回 MY 4 组 effective_publisher_platforms **仍含 audience_network**，13:49 后 MY 无版位改动记录、两账户无未发布草稿（我这边看得到的）→ 已请 owner 再确认 Audience Network 取消勾选并按「发布」。日预算 → RM1,865（MY 1,150 / SG 715）。
  **14:2x owner「好了，再帮我查一次 AN」→ 再读回：8 组（MY 4 + SG 4）effective_publisher_platforms 仍含 audience_network（classic + rewarded_video）**；两账户 activity log 13:51 之后 0 条版位 / 受众改动（WK 13:47 MY、13:49 SG 那次只拿掉 IG Explore）= 拿掉 AN 的修改没有存进 Meta。8 支都已过审、14:02–14:15 开始投放（AN 现在会花钱）。已请 WK 在 Ads Manager 再改一次（取消勾选 Audience Network → 发布）；我不用 API 写版位。
  **12/04 15:47 汇报**：13:47 → 15:47 monitor 0 支关（MY / SG 各 6 轮 success，SPEND CAP 07:40Z RM2,793.80）；两账户 activity log 13:51 后 0 条人为改动（8 组新 ad set 仍有 AN）；8 支新 ad 全部过审、在投放（MY V12 期货 14:02 · V5(II) 14:20 · V5 老师 14:26 · V2(II) 14:27；SG 14:12–14:15），0 被拒。⚠️ `report_dec9_regs_1203.py`：SG 1204 报名表的 UTM campaign 名仍是「(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204」（url_tags 用 {{campaign.name}}，Meta 带的是改名前的名字），Meta 现在叫「[SG] STOCKBLOOM | …」→ V9 / V3 / V7 报名表各 1 对不上（数量跟 Meta 一致）；MY 1204 › V5 老师（改名后才建）报名表名字 = 新名字、对得上。影响：monitor 认成交按 campaign 名严格比对 → SG 1204 这 9 支以后的成交可能认不到（按代码推论，未验证）；CPL / 0 报名判定用 Meta 数，不受影响。
  **12/04 17:40 monitor 按线关 STOCKBLOOM | DAY TRADING | 1-1-5 | 1008 › Day Trading | MY 28+ · Video：盖电脑，喂！ · ad 120251329149060329**（周四起 RM64.87 / 1，CPL 64.87 > 60，60 天 0 单，`cpl_over_threshold`，MY run 47308695938；activity log 17:40 STOCKBLOOM-ADS 对得上；15:47 汇报已预告）= 规则正确，不得自动开回；DAY TRADING 1008 还剩 年纪大 · ad 120251329157060329（空 campaign 检查 dry-run 0 个 EMPTY）。15:47–17:47 两账户无人为改动（8 组新 ad set 仍有 AN）。17:50 `report_dec9_regs_1203.py`：MY 1204 原本 9 支的报名 UTM 也带旧名「(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204」（H1 报名表 1 / Meta 0）——两边 1204 原本 18 支都是这样；新加的 8 支（改名后才建）是新名字。在跑 36 支（MY 22 / SG 14），日预算 RM1,865 不变，周期 RM3,022。
  **12/04 ~20:0x owner「AN 我拿掉了，再帮我查一次」→ 第三次读回：8 组仍含 audience_network**；两账户 activity log 19:40 后 0 条改动（13:51 后都没有版位改动）、我这边看得到的草稿 0（草稿只看得到我自己的）。今天 AN 花费：MY 4 组 RM1.77（V5(II) 1.14 · V2(II) 0.44 · V5 老师 0.19 · V12 期货 0）、SG 4 组 RM3.41（V5(II) 3.19 · V2(II) 0.22）。推测 WK 的修改停在 Ads Manager 草稿没发布、或改到了原本 9 组（本来就没 AN）——未验证；已请 WK 看右上角「检查并发布」。
  **12/04 ~21:3x owner「没事 不重要」= 定案**：这 8 组新视频 ad set 的 Audience Network 就这样留着，汇报不再提醒、不再列 AN 花费（两小时汇报排程 trig_01KLefTqUatTBvX1135EcxPX 已更新）。
  **12/04 21:28–21:29 owner 本人（Power Editor）在 SG (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · campaign 120250907821230521（错像素那个，10:5x 已关）ad 层开回 6 支**（早上被 monitor 关的 V6 · 120250907871940521、V7 · 120250907874290521、V9 · 120250907880240521、V10 · 120250907881300521、V3 · 120250907883520521、V11 · 120250907885920521）= owner 本人 = 有效。21:5x META 读回：这个 campaign 9 支 ad 层都 ACTIVE，但 campaign 仍 PAUSED → effective_status 全部 CAMPAIGN_PAUSED、0 投放。campaign 层我不开（10:5x owner 定案）。若 owner 自己开 campaign，这 9 支报名转化仍是像素 1338380974889410 自订转化 1030018549410749（monitor 认得，config.sg.yaml）。19:47–21:47 monitor 0 支关；SG ANDRO POOL › 我跟你讲 · ad 120249526328340521 RM79 / 0（离 RM80 差 RM1）。
  **12/04 22:01 monitor 按 SG 0 报名门槛 RM80 关 [SG] STOCKBLOOM | ANDRO POOL 30+ | 0922 › Broad Pool SG 30+ · 重拍：Video 6：我跟你讲！ · ad 120249526328340521**（周四起 RM80.03 / 0，60 天 0 单，`zero_results_over_min_spend`，SG run 47349398370；activity log 22:01 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回。**23:5x 常设规则关空 campaign** [SG] STOCKBLOOM | ANDRO POOL 30+ | 0922 · campaign 120249526319970521（CBO RM65，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。21:47–23:47 两账户无人为改动；MY 0 支关。在跑 35 支（MY 22 / SG 13），日预算 → **RM1,800（MY 1,150 / SG 650）**，周期 RM3,521 → 约 12/06 周日 11:30 碰 RM6,200（推算）。
  **12/05 夜里 monitor 关 MY 2 支（都 60 天 0 单，`zero_results_over_min_spend`，规则正确，不得自动开回；activity log STOCKBLOOM-ADS 05:40 / 06:40 对得上）**：05:40 STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1008 › Business Owner | MY 28+ · Video：年纪大的人做不了交易？ · ad 120251329170530329（周四起 RM60.26 / 0，MY run 47430865475）；06:40 STOCKBLOOM | DAY TRADING | 1-1-5 | 1008 › Day Trading | MY 28+ · Video：年纪大的人做不了交易？ · ad 120251329157060329（RM61.44 / 0，MY run 47440214417）。**07:5x 常设规则关空 campaign**（dry-run EMPTY → 执行，✅ 两个回读 PAUSED/PAUSED）：STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1008 · campaign 120251329164100329、STOCKBLOOM | DAY TRADING | 1-1-5 | 1008 · campaign 120251329144280329（各 CBO RM100）。23:47–07:47 两账户无人为改动；SG 0 支关。在跑 33 支（MY 20 / SG 13），日预算 → **RM1,600（MY 950 / SG 650）**，周期 RM4,047 → 约 12/06 周日 16:00 碰 RM6,200（推算）。
  **12/05 08:20 monitor 按线关 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 › Engaged Shopper | MY 28+ · Video：年纪大的人做不了交易？ · ad 120251391222110329**（周四起 RM72.33 / 1，CPL 72.33 > 60，60 天 0 单，`cpl_over_threshold`，MY run 47453617095；activity log 08:20 STOCKBLOOM-ADS 对得上；07:47 汇报已预告）= 规则正确，不得自动开回。**09:5x 常设规则关空 campaign** STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 · campaign 120251391222070329（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。07:47–09:47 两账户无人为改动；SG 0 支关。09:5x 晨报 Paid（`report_buyer_regs_1128.py`）：跟 12/04 一样，12/02 场经广告成交仍 1 笔（第 850 行），第 853–855 行仍是空白行。⚠️ 报名表 vs Meta（今天）：MY 1204 › V12 · ad 120252236209370329 报名表 1（旧名 UTM）/ Meta 0，周四起 Meta RM61 / 0（门槛 80）；BROAD MY 30+ 1008 › korea · ad 120251329250020329 报名表 1 / Meta 0，周四起 Meta RM168 / 3（线 60）；SG 1204 › FS · ad 120250930274710521 报名表 1 / Meta 0（周四起 Meta 1）。在跑 32 支（MY 19 / SG 13），日预算 → **RM1,500（MY 850 / SG 650）**，周期 RM4,333 → 约 12/06 周日 15:40 碰 RM6,200（推算）。
  **12/05 10:51–10:53 owner 本人（Power Editor）= 有效，「只要 tracking 对，去到对的报名链接，我就试试看开回去，因为 cpl 低」**：开回两个 1203 campaign——(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · 120252220777470329（9 支 ad 都 ACTIVE）、(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · 120250907821230521（9 支 ad 都 ACTIVE，含 12/04 21:28 他 ad 层开回的 6 支）= 推翻 12/04 10:5x「1203 不得开回」（owner 本人）；开 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 · campaign 120251391222070329（我 09:50 按空 campaign 规则关的；里面 4 支 ad 都 PAUSED，含 🚫赚美金 → 0 投放）；关 MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V7 · ad 120252236201230329（周四起 RM66 / 0）= 定案。核对（只读）：1203 素材链接 = https://soochenginvesting.com/、url_tags = utm_source/medium/campaign/content 动态参数（META 读回）；curl 3 次都落到 /register-page 或 /1-page-187152 = 12 月 9 号（星期三）7:45PM 报名表、表单跳 /thank-you、两个像素都在；18 个 ad set 报名转化 = 像素 1338380974889410 PageView + URL 含 /thank-you（自订转化，monitor 认得，PR #104 / #105）；报名表 12/04 已有带「(LIVE) …1203」UTM 的报名。**11:00 monitor 实跑**（MY run 47470790090 / SG run 47470796612）：MY 1203 9 支全留（周四起 RM57–67，未到 RM80，Meta 报名 V6 5 · V9 4 · V10 3 · FS / V3 / V11 / V7 各 1 · V12 / H1 0）；SG 1203 关 5 支（规则正确，不得自动开回）——V11 · ad 120250907885920521 RM87.45 / 0、V7 · ad 120250907874290521 RM92.62 / 0、V9 · ad 120250907880240521 RM83.14 / 0（`zero_results_over_min_spend`）、V10 · ad 120250907881300521 RM84.15 / 1、V6 · ad 120250907871940521 RM85.40 / 1（`cpl_over_threshold`）；留 V3 · ad 120250907883520521 RM86.65 / 2（CPL 43）、H1 · ad 120250907876290521 RM81.46 / 5（CPL 16）、V12 · ad 120250907887020521 RM77.46 / 1、FS · ad 120250907878320521 RM76.68 / 1。ENGAGED SHOPPER 1012（owner 本人开的 campaign，里面 4 支 ad 都关着）→ AskUserQuestion，**owner 选「只开 korea」**：dry-run（campaign / ad set 都 ACTIVE、只有 korea PAUSED、0 草稿）→ META MCP 开 ad 层 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 › Engaged Shopper | MY 28+ · Video：freestyle korea · ad 120251391222090329（周四起 Meta RM62.37 / 2，CPL 31；12/03 19:20 monitor 按 RM60.53 / 1 关的，之后 Meta 补算到 2）；✅ 读回 ACTIVE / IN_PROCESS，盖电脑 / 年纪大 / 🚫赚美金 仍 PAUSED。monitor 会不会再关它 = 未验证（看下一轮实跑判词）。周期花费 RM4,446.64（11:00 SPEND CAP）。
  **12/05 11:20 monitor 按线关 (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · FS · ad 120250907878320521**（周四起 RM81.48 / 1，CPL 81.48 > 80，`cpl_over_threshold`，SG run 47472682055；activity log 11:20 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；SG 1203 还剩 V3 / V12 / H1（空 campaign 检查 dry-run 0 个 EMPTY）。ENGAGED SHOPPER 1012 › korea · ad 120251391222090329 开回后 monitor 两轮实跑都留：11:20 RM65.79 / 2（CPL 33）、11:40 RM80.22 / 2（CPL 40，`within_threshold`）。LUXURY MY 1012 › korea · ad 120251390712180329 11:40 RM188.09 / 3（CPL 63 > 60）= `cpl_high_but_cpa_ok`（monitor 记 60 天 1 单 CPA 496）。09:47–11:47 人为改动只有 owner 10:51–10:53 那批（已记）。在跑 44 支（MY 28 / SG 16），日预算 RM2,150（MY 1,350 / SG 800），周期 RM4,616 → 约 12/06 周日 05:30 碰 RM6,200（推算）。
  **12/05 12:20 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V6 · ad 120250930266810521**（周四起 RM80.35 / 1，CPL 80.35 > 80，`cpl_over_threshold`，60 天 0 单，SG run 47478105606；activity log 12:20 STOCKBLOOM-ADS 对得上；11:47 汇报已预告）= 规则正确，不得自动开回；SG 1204 还有 12 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。11:47–13:47 两账户无人为改动、0 被拒。13:52 报名表 vs Meta：MY (LIVE) 1203 › H1 · ad 120252220789140329 报名表今天 1（Threads）/ Meta 0，周四起 RM75 / 0（离 0 报名门槛 RM80 差 RM5，monitor 只看 Meta）；SG 1204 › FS · ad 120250930274710521 报名表今天 1（旧名 UTM）/ Meta 0，周四起 Meta RM70 / 1；早上的 MY 1204 V12、BROAD MY 30+ korea 已对上。在跑 43 支（MY 28 / SG 15），日预算 RM2,100（MY 1,350 / SG 750），周期 RM4,820 → 约 12/06 周日 05:36 碰 RM6,200（推算）。
  **12/05 14:00–15:20 monitor 关 MY 7 支（都 60 天 0 单，规则正确，不得自动开回；activity log STOCKBLOOM-ADS 对得上）**：(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · 14:00 V3 · ad 120252220800290329（RM80.28 / 1）· 14:20 V11 · ad 120252220801300329（RM82.51 / 1）· 14:40 V7 · ad 120252220788490329（RM81.33 / 1）、V12 · ad 120252220802570329（RM80.30 / 1）· 15:00 FS · ad 120252220790090329（RM81.25 / 1）、H1 · ad 120252220789140329（RM80.91 / 1；13:47 报名表 1 / Meta 0 那支，Meta 之后补上 1，按线关）——都是 `cpl_over_threshold`；15:20 STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 › Engaged Shopper | MY 28+ · Video：freestyle korea · ad 120251391222090329（周四起 RM120.97 / 2，CPL 60.48 > 60，`cpl_over_threshold`；owner 11:0x 选「只开 korea」那支）。**15:50 常设规则关空 campaign** STOCKBLOOM | ENGAGED SHOPPER | 1-1-5 | 1012 · campaign 120251391222070329（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED；owner 10:51 本人开的 campaign，里面唯一在跑的 korea 被 monitor 关后变空）。MY 1203 剩 V6 / V9 / V10。13:47–15:47 两账户无人为改动、0 被拒；SG 0 支关。15:5x 报名表 vs Meta：SG 1204 › FS · ad 120250930274710521 报名表今天 1 / Meta 0（周四起 Meta RM73 / 1）；MY 1204 › V6 · ad 120252236200070329 报名表今天 2（旧名 UTM）/ Meta 1（周四起 Meta RM69 / 1）。在跑 36 支（MY 21 / SG 15），日预算 → **RM1,700（MY 950 / SG 750）**，周期 RM4,981 → 约 12/06 周日 09:00 碰 RM6,200（推算）。
  **12/05 20:00 monitor 按 SG 0 报名门槛 RM80 关 [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V10 · ad 120250930279130521**（周四起 RM80.07 / 0，60 天 0 单，`zero_results_over_min_spend`，SG run 47517345626；activity log 20:00 STOCKBLOOM-ADS 对得上；17:47 / 19:47 汇报已预告）= 规则正确，不得自动开回；SG 1204 还有 11 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。15:47–21:47 两账户无人为改动、0 被拒；MY 0 支关。在跑 35 支（MY 21 / SG 14），日预算 → **RM1,650（MY 950 / SG 700）**，周期 RM5,283 → 约 12/06 周日 11:10 碰 RM6,200（推算）。
  **12/05 23:40 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V11 · ad 120250930282530521**（周四起 RM80.38 / 1，CPL 80.38 > 80，`cpl_over_threshold`，60 天 0 单，SG run 47537538994；activity log 23:40 STOCKBLOOM-ADS 对得上；21:47 汇报已预告）= 规则正确，不得自动开回；SG 1204 还有 10 支在跑（空 campaign 检查 dry-run 0 个 EMPTY）。21:47–23:47 两账户无人为改动、0 被拒；MY 0 支关。23:5x 报名表 vs Meta（今天）：SG 1204 › V5(II) · ad 120250931402840521 报名表 1 / Meta 0（周四起 Meta RM76 / 0，离 0 报名门槛 RM80 差 RM4）；SG 1204 › FS · ad 120250930274710521 报名表 1 / Meta 0（周四起 RM79 / 1）；MY 1204 › V10 · ad 120252236206540329 报名表 1 / Meta 0、V6 · ad 120252236200070329 报名表 2 / Meta 1。在跑 34 支（MY 21 / SG 13），日预算 → **RM1,600（MY 950 / SG 650）**，周期 RM5,374 → 约 12/06 周日 12:10 碰 RM6,200（推算）。
  **12/06 夜里 00:00–06:00 monitor 关 13 支（都 60 天 0 单，规则正确，不得自动开回；activity log STOCKBLOOM-ADS 对得上）**：SG [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · 00:00 V7 · ad 120250930269800521（RM80.11 / 1）· 00:20 V12 · ad 120250930283930521（RM80.30 / 0）· 01:00 V5(II) · ad 120250931402840521（RM80.02 / 0；23:47 报名表 1 / Meta 0 那支）、V5 老师 · ad 120250931406990521（RM80.06 / 1）、FS · ad 120250930274710521（RM87.89 / 1；报名表多 1 那支）、H1 · ad 120250930273030521（RM80.09 / 1）；MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · 01:00 V11 · ad 120252236208070329（RM80.04 / 1）、V6 · ad 120252236200070329（RM81.05 / 1；报名表 2 / Meta 1 那支）· 01:20 V12 · ad 120252236209370329（RM81.08 / 1）、FS · ad 120252236204450329（RM80.17 / 0）、V10 · ad 120252236206540329（RM82.48 / 1；报名表多 1 那支）· 03:00 V2(II) · ad 120252237488980329（RM80.02 / 1）· 06:00 V12 期货 · ad 120252237493520329（RM80.08 / 1）。0 报名的 = `zero_results_over_min_spend`，其余 `cpl_over_threshold`。空 campaign 检查 dry-run 0 个 EMPTY（SG 1204 剩 V9 / V3 / V2(II) / V12 期货，MY 1204 剩 V9 / V3 / H1 / V5 老师 / V5(II)）。23:47–07:47 两账户无人为改动、0 被拒；cron 00:40 那一轮没触发、01:00 起照常。07:5x 报名表 vs Meta（今天）全部对上。在跑 21 支（MY 14 / SG 7），日预算 → **RM950（MY 600 / SG 350）**，周期 RM5,866 → 约 12/06 周日 16:10 碰 RM6,200（推算）。
  **12/06 09:20 monitor 按线关 STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 › Broad | MY 28+ · Video：freestyle korea · ad 120251329250020329**（周四起 RM244.34 / 4，CPL 61.09 > 60，60 天 0 单，`cpl_over_threshold`，MY run 47592556168；activity log 09:20 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；BROAD MY 30+ 1008 还剩 盖电脑 / 年纪大（空 campaign 检查 dry-run 0 个 EMPTY）。09:00 那轮 MY monitor 遇 Meta 400「unexpected error」失败，09:20 起正常。07:47–09:47 两账户无人为改动、0 被拒；SG 0 支关。09:52 报名表 vs Meta（今天）全部对上（SG 1204 › V9 报名表 1 旧名 UTM / Meta 今天 0，周四起 Meta RM128 / 3）。Paid 表跟 12/05 一样：12/02 场经广告成交仍 1 笔（第 850 行），第 853–855 行空白行。在跑 20 支（MY 13 / SG 7），日预算 RM950（MY 600 / SG 350），周期 RM6,132 → 约 12/06 周日 11:33 碰 RM6,200（推算）。
  **12/06 11:00 周期花费碰 RM6,200 关停线（monitor SPEND CAP：RM6,211.78）→ monitor `CAP-PAUSE` 两个账户全部 6 个 ACTIVE campaign**（MY run 47601038214 / SG run 47601036345；activity log 11:00 STOCKBLOOM-ADS 6 条 Active→Inactive 对得上；11:48 `report_watch_hourly.py` 读回两账户在投放 0 支）：MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329、(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · 120252220777470329、STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · 120251390705930329、STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 · 120251329174460329；SG [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521、(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · 120250907821230521。ad / ad set 层没动。09:47–11:00 monitor 0 支 ad 关停。到周三 12/09 15:00 前有人开回会被下一轮再关；15:00 后 cap 不再动作，campaign 保持 PAUSED，下期由 owner 自己开。这期最终（周四 12/03 起，Meta，11:48）：MY RM3,577 / 70 报名 CPL 51、SG RM2,647 / 37 CPL 72，合计 RM6,224 / 107 = CPL 58。两小时汇报改回「有变化才发」（trig_01KLefTqUatTBvX1135EcxPX prompt 已改）；owner 开新一期后恢复完整汇报（要先给新上限数字）。
  **12/06 ~17:0x owner「投放回去」→ AskUserQuestion 上限选「取消上限到周三 15:00」（我推荐 RM9,000）= 定案**：**PR #106（1c4c7be）** 两个 config `spend_cap.cap_myr` 6250 → **0（关闭）**，start / end 留作记录；新测试 `test_live_configs_cap_is_off_for_the_rest_of_the_dec09_cycle` 读正式 config（12/06 17:30、12/07 12:00、12/09 14:59 都不读花费、不返回关停线），旧 config 失败、新 config 通过，全部 108 测试过；分支 monitor dry-run MY 47632101120 / SG 47632102949 无 SPEND CAP 行；合并后 main 实跑 09:20Z（1c4c7be）MY 判 13 支 / SG 判 7 支、关 0、无上限行。17:17 `execute_reopen_cap6_1206.py`（只开 campaign 层、ad / ad set 不动、守门 = 名字 / 账户 / STOCKBLOOM 或 (LIVE) 前缀 / 无禁跑被拒上膛 / 上限没在挡；dry-run → 执行）开回 11:00 被上限关的 6 个 campaign，✅ 20 支 ad 读回三层 ACTIVE、实际 ACTIVE：MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329（V5 老师 / V5(II) / V9 / V3 / H1）、(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · 120252220777470329（V10 / V9 / V6）、STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · 120251390705930329（盖电脑 / 年纪大 / korea）、STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 · 120251329174460329（年纪大 / 盖电脑）；SG [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521（V12 期货 / V2(II) / V3 / V9）、(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · 120250907821230521（V3 / V12 / H1）。日预算 **RM950（MY 600 / SG 350）**；周期花费 12/03 起 RM6,243，照这个预算到周三 15:00 约 RM9,000（推算，未验证）。**到 12/09 15:00 没有花费上限，只有 CPL / CPA 规则**；下一期开始前要 owner 给新上限数字（PR 改 spend_cap）。`report_watch_hourly.py` 上限关闭时 F 行改印「周期花费 RMx（12/03 起，无上限）· 到周三 15:00 约 RMy」。两小时汇报恢复完整版（trig_01KLefTqUatTBvX1135EcxPX 已改）。
  **12/06 21:00 monitor 按线关 STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 › Broad | MY 28+ · Video：盖电脑，喂！ · ad 120251329245770329**（周四起 RM60.02 / 1，CPL 60.02 > 60，60 天 0 单，`cpl_over_threshold`，MY run 47652431684；activity log 21:00 STOCKBLOOM-ADS 对得上；19:47 汇报已预告）= 规则正确，不得自动开回；BROAD MY 30+ 1008 还剩 年纪大 · ad 120251329247760329（空 campaign 检查 dry-run 0 个 EMPTY）。19:47–21:47 两账户无人为改动、0 被拒，SG 0 支关、无上限关停。19:47 预告的 SG 1204 › V3 · ad 120250930280700521 Meta 已补到周四起 3 报名（RM141，CPL 47）。在跑 19 支（MY 12 / SG 7），日预算 RM950 不变（CBO），周期 RM6,481（无上限）。
  **12/07 07:17 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V2(II) · ad 120250931405380521**（周四起 RM160.77 / 2，CPL 80.39 > 80，`cpl_over_threshold`，60 天 0 单，SG run 47715304845〔GitHub schedule 备份那轮〕；activity log 07:17 STOCKBLOOM-ADS 对得上；12/06 23:47 汇报已预告「再花 RM16 没新报名就过线」）= 规则正确，不得自动开回；SG 1204 还剩 V12 期货 / V9 / V3（空 campaign 检查 dry-run 0 个 EMPTY）。23:47–07:47 两账户无人为改动、0 被拒，MY 0 支关。07:48 `report_watch_hourly.py`：MY BROAD MY 30+ | 1-1-5 | 1008 › Broad | MY 28+ · 年纪大 · ad 120251329247760329 周四起 RM61 / 0 → 下一轮会按 0 报名门槛关（monitor 判词，未实跑）；关后 BROAD MY 30+ 1008 campaign 会变空。在跑 18 支（MY 12 / SG 6），日预算 → **RM900（MY 600 / SG 300）**，周期 RM6,940（无上限）→ 到周三 15:00 约 RM9,009（推算）。
  **12/07 08:01 monitor 关 MY 2 支（都 60 天 0 单，规则正确，不得自动开回）**：STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V5 老师 · ad 120252237491990329（周四起 RM160.29 / 2，CPL 80.14 > 80，`cpl_over_threshold`；07:47 汇报已预告）、STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 › Broad | MY 28+ · 年纪大 · ad 120251329247760329（RM62.25 / 0，`zero_results_over_min_spend`；07:47 已预告）——MY run 47719557095。**08:2x 常设规则关空 campaign** STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008 · campaign 120251329174460329（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。在跑 16 支（MY 10 / SG 6），日预算 → **RM750（MY 450 / SG 300）**，周期 RM6,992（无上限）→ 到周三 15:00 约 RM8,700（推算）。
  **12/07 08:3x owner「ok good, 如果要加广告 / 调整，你告诉我」= 常设规则（取代「不主动提预算 / 加减建议，除非 owner 问」）**：每次汇报 / 盘中看到值得加广告、加减预算或其它调整的，就主动提——一次一题 AskUserQuestion、附我的推荐和当次数据（周四起窗口、campaign › ad set · ad ID、效果写「推算，未验证」）；**owner 说了才执行**（dry-run → 执行 → 读回），死忌 2 照旧。单日数字仍不配关停邀约；版位仍只由 owner 在 Ads Manager 改。两小时汇报排程 trig_01KLefTqUatTBvX1135EcxPX 已同步。
  **12/07 08:4x owner AskUserQuestion「3 支 + SG H1 一起加」= 定案**（我推荐只加 MY 3 支；理由 = 周一到周三报名出席较高〔11/11 场 30% vs 周四–日 4%〕；4 支周四起 CPL 最低、12/05 / 12/06 都花满 RM50〔每天 RM58–72，META 读回〕）：ad set 日预算 **RM50 → RM60（+20%）**（`execute_raise_4adsets_1207.py`，守门 = 名字 / ad set + campaign ACTIVE / 现预算刚好 RM50 / ad set 里只有那一支 ad 在跑；dry-run → 执行，✅ 4 个回读 RM60、ad set 与 ad 都 ACTIVE/ACTIVE）：MY (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V9 · adset 120252220791070329 · ad 120252220794210329（周四起 RM211 / 8，CPL 26）、› V10 · adset 120252220796780329 · ad 120252220799650329（RM207 / 8，CPL 26）；STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · H1 · adset 120252236201800329 · ad 120252236202740329（RM152 / 6，CPL 25）；SG (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · H1 · adset 120250907874940521 · ad 120250907876290521（RM238 / 7，CPL 34）。monitor 照 NEW VIDEO RM80 判。日预算 → **RM790（MY 480 / SG 310）**，到周三 15:00 约 RM8,790（推算，未验证）。
  **12/07 09:20 monitor 按线关 STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V5(II) · ad 120252237486190329**（周四起 RM161.32 / 2，CPL 80.66 > 80，`cpl_over_threshold`，60 天 0 单，MY run 47728369378；activity log 09:20 STOCKBLOOM-ADS 对得上；08:22 已预告「再花约 RM5 没新报名就过线」）= 规则正确，不得自动开回；MY 1204 还剩 V9 / H1 / V3（空 campaign 检查 dry-run 0 个 EMPTY）。08:22–09:45 两账户无人为改动（activity log 只有我 08:23 关空 campaign、08:30–08:31 加 4 个预算、monitor 09:20）、0 被拒。在跑 15 支（MY 9 / SG 6），日预算 → **RM740（MY 430 / SG 310）**，周期 RM7,120 → 到周三 15:00 约 RM8,762（推算）。
  **12/07 09:4x owner「还有什么要我决定的吗」→ AskUserQuestion「两个都加（推荐）」= 定案**（周四起到 09:45，report_watch_hourly；META 读回 12/06 两个都花满预算）：STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V9 · adset 120252236204740329 · ad 120252236205060329（RM177 / 6，CPL 29；12/06 RM72.11）**RM50 → RM60**；STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · campaign 120251390705930329（CBO；korea / 盖电脑 / 年纪大 RM443 / 13，CPL 34；12/05 RM98.91、12/06 RM102.97）**RM100 → RM120**（`execute_raise_v9lux_1207.py`，守门 = 名字 / ACTIVE / 现预算刚好旧数 / ad set 只有那一支在跑 / 底下没有禁跑·🚫·被拒 ad 开着；dry-run → 执行，✅ 回读 adset RM60 ACTIVE/ACTIVE、campaign RM120；activity log 09:50 STOCKBLOOM-ADS 两笔预算、LUXURY campaign 09:50 Pending Process → 09:51 Active；META 读回 3 支 + V9 都 ACTIVE/ACTIVE）。SG 1204 三支（CPL 42–49）没加。日预算 → **RM770（MY 460 / SG 310）**，到周三 15:00 约 RM8,830（推算，未验证）。
  **12/07 11:5x owner「新加坡的我觉得有点高了，cpl 73，是不是要建新受众，for 我这批新广告？」→ AskUserQuestion「这期不建，下期测 LAL（推荐）」= 定案**（Meta 周四起到 11:48：SG 整体 RM3,058 / 42 = CPL 73；在跑 6 支 RM1,339 / 30 = CPL 45；已关的 RM1,719 / 12 ≈ CPL 143。`report_audiences_1119.py` 11:53，10/29 起、报名表真报名去机器人、成交 = 买家买前最后一次广告报名的受众〔比 owner 11/25 规则宽〕：SG Broad RM8,719 / 87 / 真 CPL 100 / 3 单 · Purchase LAL RM1,907 / 18 / 106 / 1 单 · Travel RM1,527 / 13 / 117 / 1 单 · Luxury 441 / 8 / 55 / 0 · BO / News / Beer 合计 RM643 / 8 / 0 · Investment / Golf / Day Trading 合计 RM1,432 / 5 / 0）。这期 SG 照跑（Broad，交给 monitor RM80），不建新受众。**待办：周二 12/08 09:47 汇报里提具体建法给 owner 批**——新建 [SG] STOCKBLOOM | NEW VIDEO · Purchase LAL | … （直播周期命名）、Purchase LAL 5% | SG 28+（来源同 CBO · LAL INVEST LUX 1120 的 LAL 组）× 这批新视频里周四起最好的 4–5 支（届时按数据选，现候选 H1 / V12 / V12 期货 / V3 / V9）、各 RM50 ABO、报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION；owner 批了才建，**周三前建好、campaign PAUSED**，周四 12/10 起由 owner 看过再开。
  **12/07 12:0x owner「MY 的呢」→ 我推荐「这期不建，下期测 Broad」→ owner 选「現在開建 Broad 1-1-4 & 1-1-5 ABO 測試」+ 随后「我想給新廣告，建 CBO」（以最后一句为准 = CBO）→ AskUserQuestion 分组「按成绩分（推荐）」= 定案**（依据：`report_audiences_1119.py` 11:53 MY 10/29 起 Broad RM8,801 / 170 真报名 / 5 单 / 2.9% vs News RM5,004 / 63 / 1 单 / 1.6%；新视频两地合计周四起 CPL〔META ad 层，12/03 起，含已关位置〕V9 35 · H1 40 · V10 47 · V12 期货 51 · V3 53 · V6 61 · V12 64 · V5 老师 81 · V2(II) 82；V5(II) / V11 / FS / V7 111–163 不放）。建好（`execute_build_nv_broad_cbo_1207.py`，dry-run → 执行）：① STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · campaign **120252286111170329** · CBO RM100 · 回读 PAUSED › Broad | MY 28+ · adset 120252286111640329 · V9 ad 120252286113280329 · H1 ad 120252286114950329 · V10 ad 120252286116480329 · V12 期货 ad 120252286118950329；② STOCKBLOOM | NEW VIDEO · Broad | 1-1-5 | 1207 · campaign **120252286122600329** · CBO RM100 · 回读 PAUSED › Broad | MY 28+ · adset 120252286123840329 · V3 ad 120252286126150329 · V6 ad 120252286127810329 · V12 ad 120252286128760329 · V5 老师 ad 120252286129890329 · V2(II) ad 120252286131290329。受众：geo / locales 来自 BROAD MY 1017 › Broad | MY 28+（MY、locales 20/21/22），Advantage+ 开、建议 28–65；报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION（回读 ✅）；优化 / 归因照 MY 1204 V9 ad set；9 支 ad 复用 MY 1204 原 creative（同视频 / 文案 / 标题 / 链接 https://soochenginvesting.com/ / url_tags），追踪像素 2602956993413536；ad set + ad ACTIVE（送审中），campaign PAUSED = 0 花费。版位没写 = 自动（含 AN / IG Explore）→ owner 在 Ads Manager 去掉再自己开。monitor：名字含 NEW VIDEO → RM80（新测试 `test_live_my5_broad_cbo_1207_new_video_campaigns_use_rm80`，111 测试过）。两个都开 = MY 每天多 RM200。⚠️ V2(II) 有 300 美金道具钞票（被拒风险最高）；若被拒立刻报告、建议 DELETE、不申诉。
  **12/07 13:31–13:32 owner 本人（Power Editor）开 MY 两个 1207 = 有效**：13:31 两组 Broad | MY 28+（adset 120252286111640329 / 120252286123840329）拿掉 Audience Network + IG Explore（留 Explore home；9 支换新 creative 重新处理），13:32 开 STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · campaign 120252286111170329、… | 1-1-5 | 1207 · campaign 120252286122600329。META 读回：两组 facebook + instagram + whatsapp + threads、IG 只留 explore_home、无 AN；9 支 ad ACTIVE（13:5x 仍 RM0）。MY 日预算 → RM660（合计约 RM970）。
  **12/07 13:xx owner「是不是要建新受众，for 我这批新广告，我 sg 也要」→ 我提 Purchase LAL → owner「不要 LAL 還有什麼受眾，哪些受眾過往 新加坡成交最多？」→ AskUserQuestion「Travel | SG 28+（推荐）」+「两个都建（同 MY）」= 定案**（取代 11:5x「这期不建，下期测 LAL」）。依据：`report_sg_paid_adsets_1030.py`（run 47761261502，Paid 表电话 65 开头 138 笔，按 Paid 行 UTM ad set，空白再找报名表第一笔；不印个资）新加坡学生成交 Broad 22（AdSet Broad SG 25+ 15 + Broad SG 25+ 7）· Travel 19 · Golf Pickleball 15 · Running 13 · Purchase LAL 11 · Investment 9 · Luxury 4 · 无 UTM 19——多数 7–8 月、10/28 以前 UTM = 买家第一次来源；Running 13 笔里 10 笔来自禁跑「你敢吗」、Golf 8 笔来自禁跑「trading 早就不是这样了」、Travel 10 笔来自禁跑「office 突访」「做么你不用看盘」。`report_audiences_1119.py` 11:53（10/29 起、真报名、买前最后一次广告报名）：SG Travel RM1,527 / 13 / 1 单（CPA 1,527 = SG 最低）· Broad 8,719 / 87 / 3 · LAL 1,907 / 18 / 1 · 兴趣受众 0 单。⚠️ 11/10 那批 NEW VIDEO V1–V5 在 SG Travel CPL 268、11/12 owner 全关；这批视频不同，效果未验证。分组按 SG 自己的周四起 CPL（META ad 层 12/03→12/07，1203 + 1204 合并）：H1 43 · V12 期货 45 · V3 49 · V12 59 | V9 73 · V2(II) 82 · V5 老师 82 · V6 83 · FS 86。
  建好（`execute_build_nv_travel_cbo_sg_1207.py`，dry-run run 47761705886 → 执行 run 47761780170）：① [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 · campaign **120250976087440521** · CBO RM100 · 回读 PAUSED › Travel | SG 28+ · adset 120250976088760521 · H1 ad 120250976090270521 · V12 期货 ad 120250976091710521 · V3 ad 120250976095530521 · V12 ad 120250976096580521；② [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 · campaign **120250976097790521** · CBO RM100 · 回读 PAUSED › Travel | SG 28+ · adset 120250976098170521 · V9 ad 120250976100380521 · V2(II) ad 120250976100870521 · V5 老师 ad 120250976101970521 · V6 ad 120250976103090521 · FS ad 120250976104460521。受众照 owner 的 (Webinarkit) [SG] STOCKBLOOM | TRAVEL SG | 1-1-2 | 1030 › Travel | SG 28+（adset 120250144814840521）：SG、locales 20/21/22、17 个旅游兴趣 + 2 个常旅客行为、排除「15days complete registration」，硬锁 28–65、Advantage+ 关、无 age_range（回读 ✅）；报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION（模板原本的 webinarkit pixel_rule 没沿用；回读 ✅）；优化 / 归因照 SG 1204 V6 ad set；9 支 ad 复用 SG 1204 原 creative（同视频 / 文案 / 标题 / 链接 https://soochenginvesting.com/ / url_tags），追踪像素 2602956993413536；ad set + ad ACTIVE（送审中），campaign PAUSED = 0 花费。版位没写 → META 读回自动版位，**含 Audience Network + IG Explore** → owner 在 Ads Manager 去掉再自己开。monitor：SG 一般线本来就 RM80，名字含 NEW VIDEO 也是 RM80（新测试 `test_live_sg_travel_cbo_1207_new_video_campaigns_use_rm80`，112 测试过）；新位置无成交保护。两个都开 = SG 每天多 RM200（SG RM510，合计约 RM1,170）。⚠️ V2(II) 有 300 美金道具钞票（被拒风险最高）；若被拒立刻报告、建议 DELETE、不申诉。
  **12/07 14:22 owner 本人（Power Editor）SG Travel 1207 两组 Travel | SG 28+（adset 120250976088760521 / 120250976098170521）拿掉 Audience Network + IG Explore = 有效**（META 读回：facebook + instagram + whatsapp + threads、IG 只留 explore_home、无 AN；9 支 ad 换新 creative、IN_PROCESS）。owner 说「我开了」，14:2x 第一次读回两个 campaign 仍 PAUSED → 请他确认「发布」；**owner「开好了」→ 14:23 owner 本人开 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 · campaign 120250976087440521 + … | 1-1-5 | 1207 · campaign 120250976097790521 = 有效**（读回两个 ACTIVE / ACTIVE、CBO 各 RM100；9 支 ad ACTIVE / PENDING_REVIEW 重新送审中、RM0）。SG 日预算 → RM510，合计 RM1,170（MY 660 / SG 510）。
  **12/08 07:00 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · Video：1 分钟说服你（V9）· ad 120250976100380521**（上线以来 RM82.55 / 1，CPL 82.55 > 80，`cpl_over_threshold`，60 天 0 单，SG run 47939993526；activity log 07:00–07:01 STOCKBLOOM-ADS 对得上；报名表 12/08 有 1 笔 FB Reels = 那 1 个报名）= 规则正确，不得自动开回；Travel 1-1-5 还有 V2(II) / V5 老师 / V6 / FS 在跑（空 campaign 检查 dry-run 0 个 EMPTY）。23:47→07:47 两账户无人为改动、0 被拒；03:20 那轮 monitor GitHub 没启动（MY startup_failure、SG 一直 queued），03:40 起照常。在跑 32 支（MY 18 / SG 14），日预算 RM1,170 不变（CBO）。
  **12/08 09:5x owner AskUserQuestion「两组 V9 都加到 RM72（推荐）」= 定案**（07:47 第一次问时 worker 重启、题目没送达，09:47 晨报再问）：MY (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V9 · adset 120252220791070329 · ad 120252220794210329（周四起 RM284 / 11，CPL 26；12/07 全天 RM67.41 / 3）、STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V9 · adset 120252236204740329 · ad 120252236205060329（RM253 / 11，CPL 23；12/07 RM80.32 / 5）ad set 日预算 **RM60 → RM72（+20%）**（`execute_raise_v9x2_1208.py`，守门同 12/07；dry-run → 执行，✅ 两个回读 RM72、ad set 与 ad 都 ACTIVE/ACTIVE）。META 趋势工具：两组 CPR 比前一段时间上升（已告知 owner）。不加：1203 V10（12/07 CPL 34）、1204 H1（12/07 CPL 60）。09:47 晨报：Paid 跟 12/07 一样（12/02 场经广告成交 1 笔 = 第 850 行；853–855 空白行）；07:47→09:47 monitor 0 关、两账户无人为改动、0 被拒。日预算 → **RM1,194（MY 684 / SG 510）**，周期 RM8,311 → 到周三 15:00 约 RM9,760（推算，未验证）。
  **12/08 20:1x owner「继续盯紧，monitor盯紧一点」**（20:05 今天 MY RM533 / 9 · CPL 59、SG RM378 / 6 · CPL 63；周四起 MY 52 / SG 75）：重新开启并改写 trig_01Qe7BnvZVHtCZcCdaLnbRAB = **MY + SG 偶数整点 :47（00:47–22:47 MYT）检查、有变化才发**（monitor 关停 / 跑失败、新的接近门槛、被拒、人为改动、报名表有但 Meta 0 且离门槛 ~RM15 内）；加上奇数整点两小时完整汇报（trig_01KLefTqUatTBvX1135EcxPX）= 白天每小时、夜里每两小时看一次。monitor 的关停规则没改（MY 60 / SG 80 / NEW VIDEO 80）——要收紧要 owner 给数字、先 dry-run。12/09 直播日 owner 手动关完后，偶数整点检查保持安静，除非又有东西开始花钱。
  **12/08 21:20 monitor 按 SG 0 报名门槛 RM80 关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 › Travel | SG 28+ · Video：交易 Prop Firm 其实很容易（H1）· ad 120250976090270521**（上线以来 RM80.48 / 0，60 天 0 单，`zero_results_over_min_spend`，SG run 48069044706；activity log 21:20–21:21 STOCKBLOOM-ADS 对得上；13:47 起每次汇报都预告）= 规则正确，不得自动开回；Travel 1-1-4 还有 V12 期货 / V3 / V12 在跑（12/09 00:4x 空 campaign 检查 dry-run 0 个 EMPTY）。19:47 → 12/09 00:41 两账户无其它人为改动、0 被拒；20:47 / 21:47 / 22:47 / 23:47 四次排程因 worker 重启没发出，00:4x 一起补报。12/08 全天（Meta）MY RM673 / 14 报名 CPL 48、SG RM486 / 11 CPL 44。在跑 31 支（MY 18 / SG 13），日预算 RM1,194 不变（CBO），周期 RM9,069（无上限）。
  **12/09 08:40 monitor 按线关 STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V3 · ad 120252236207380329**（周四起 RM240.60 / 3，CPL 80.20 > 80，`cpl_over_threshold`，60 天 0 单，MY run 48198088972；activity log 08:40–08:41 STOCKBLOOM-ADS 对得上；07:47 / 08:28 已预告）= 规则正确，不得自动开回；MY 1204 还剩 V9 / H1（空 campaign 检查 dry-run 0 个 EMPTY）。08:2x owner「有什么要关的吗」→ 我答「没有要关的，照跑到 15:00」（周四起全部在线内；这支交给 monitor）。12/08 21:20 → 12/09 08:47 两账户无人为改动、0 被拒。在跑 30 支（MY 17 / SG 13），日预算 → RM1,144（MY 634 / SG 510）。
  **12/09 ~13:0x owner「今天 3pm 关 / 10000 就关」= 定案**（12:58 周四起 MY RM5,554 / 116 · CPL 48、SG RM4,133 / 60 · CPL 69，合计 RM9,687 / 176 = CPL 55）：`execute_close_all_1209.py`（两个账户所有 status=ACTIVE 的 campaign 在 campaign 层 PAUSED；ad set / ad 不动；守门 = 12/09 15:00 后或周期花费 12/03 起 ≥ RM10,000 才写、只限 12/09 当天；读回每个 campaign + 两账户在投放 ad）。14:00 dry-run：9 个 campaign（MY 1207 1-1-5 · 120252286122600329、1207 1-1-4 · 120252286111170329、1204 News · 120252236198990329、(LIVE) 1203 News · 120252220777470329、LUXURY MY 1012 · 120251390705930329；SG Travel 1207 1-1-5 · 120250976097790521、Travel 1207 1-1-4 · 120250976087440521、1204 Broad · 120250930263150521、(LIVE) 1203 Broad · 120250907821230521）、30 支在投放、周期 RM9,741（花费线照现在约 RM48/小时，15:00 前到不了 RM10,000，推算）。**15:00 send_later trig_01URV7wBf2DuuxQwF6caRDja 执行 confirm=true**；13:47 / 14:47 检查若周期花费已 ≥ RM10,000 就提早跑同一支脚本。关后 = owner 定案，下期由 owner 自己开。
  **12/09 15:01 已关（send_later trig_01URV7wBf2DuuxQwF6caRDja，`execute_close_all_1209.py` confirm=true，条件 = 已过 15:00；周期花费 RM9,789 未到 RM10,000）**：两账户 9 个 campaign 在 campaign 层 PAUSED，✅ 9 个回读 PAUSED / 实际 PAUSED、两账户在投放 ad = 0（activity log 15:01 STOCKBLOOM-ADS ×9 Active→Inactive 对得上）；ad set / ad 没动。这期最终（周四 12/03 00:00 → 12/09 15:01，Meta，report_watch_hourly）：MY RM5,616 / 121 报名 CPL 46、SG RM4,173 / 61 CPL 68，合计 RM9,789 / 182 = CPL 54。= owner 定案，下期由 owner 自己开。两小时汇报 / 偶数整点检查改「有变化才发」（有东西变 ACTIVE / 花钱才报）。直播后一题一题问：下期上限（spend_cap PR）、「用我的方法」禁不禁、新报名表 Source 标签。
  **12/09 15:4x owner「现在暂停汇报」**：两小时汇报 trig_01KLefTqUatTBvX1135EcxPX、偶数整点检查 trig_01Qe7BnvZVHtCZcCdaLnbRAB 都停用（enabled=false，未删）；09:52 晨报 trig_01Fm8uXBedWod4DYsfNgRf9t 本来就停用。不再主动发排程汇报，等 owner 说恢复；owner 在对话里问照常回答。monitor（每 20 分钟）照跑，不受影响。
  **12/09 ~16:0x owner「00:00 开回去刚刚关的广告，然后才恢复汇报」= 定案**：`execute_reopen_1210.py`（只开 campaign 层 15:01 关的 9 个、ad set / ad 不动；守门 = 12/10 00:00 前不写 / STOCKBLOOM 或 (LIVE) 前缀 / 无禁跑被拒上膛；读回每支 ad 实际投放）。16:10 dry-run：9 个 campaign、30 支会投放（MY 17 / SG 13），日预算 RM1,144（MY 634 / SG 510）。**12/10 00:00 send_later trig_01Nosgmfnvn9mTFn6QdsB2vW 执行 confirm=true**，开成功后才 enabled=true 两个汇报排程（trig_01KLefTqUatTBvX1135EcxPX / trig_01Qe7BnvZVHtCZcCdaLnbRAB），prompt 改成 12/10 → 12/16 15:00 新一期。下期上限没设（cap_myr 0 = 只有 CPL / CPA 规则），spend_cap.start 仍是 12/03 → report_watch_hourly「周期花费」起点要等 owner 给上限 / 窗口改了才对。
  **12/09 16:1x owner 下期上限 AskUserQuestion 选「不设上限」（我推荐 RM10,000）= 定案**：12/10 → 12/16 15:00 只有 CPL / CPA 规则（cap_myr 保持 0，config 不改、不开 PR）。`report_watch_hourly.py` 加 `NO_CAP_CYCLES`：上限关闭时周期窗口改用 12/10 00:00 → 12/16 15:00（「周期花费 / 周四起」从 12/10 算，不再读 config 的 12/03 起）。以后不主动提加上限，除非 owner 问。
  **12/09 16:2x owner「不要」→ 确认 =「用我的方法」不放禁跑名单 = 定案**：照旧可以跑，不加 🚫、不进 banned_creatives（11/29 SG 3 支被拒已 DELETE；本人例外，同 11/05 C）。以后不再问这题。若再有副本被拒：立刻报告、建议 DELETE、不申诉。00:00 开回 + 恢复汇报照原定（trig_01Nosgmfnvn9mTFn6QdsB2vW）。
  **12/10 00:00 已开回（send_later trig_01Nosgmfnvn9mTFn6QdsB2vW，`execute_reopen_1210.py` confirm=true）**：只开 campaign 层 12/09 15:01 关的 9 个，ad set / ad 没动；✅ 30 支 ad 读回三层 ACTIVE、实际 ACTIVE（MY 17 / SG 13；activity log 12/10 00:01 STOCKBLOOM-ADS ×9 Inactive→Active 对得上）：MY STOCKBLOOM | NEW VIDEO · Broad | 1-1-5 | 1207 · 120252286122600329、… | 1-1-4 | 1207 · 120252286111170329、STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · 120252236198990329、(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 · 120252220777470329、STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · 120251390705930329；SG [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 · 120250976097790521、… | 1-1-4 | 1207 · 120250976087440521、[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 · 120250930263150521、(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 · 120250907821230521。日预算 **RM1,144（MY 634 / SG 510）**；新一期 12/10 00:00 → 12/16（周三）15:00 老师直播，**无花费上限**（只有 CPL / CPA 规则）。汇报已恢复：两小时完整汇报 trig_01KLefTqUatTBvX1135EcxPX（奇数整点 :47）+ 偶数整点有变化才报 trig_01Qe7BnvZVHtCZcCdaLnbRAB，prompt 已改成新一期。
  **12/10 07:47 汇报**：00:00 → 07:47 monitor 两边每 20 分钟一轮、全部 success、0 支关；两账户 activity log 00:02 后 0 条改动、0 被拒。新一期 Register Source 标签 = `STOCKBLOOM webinar_dec16`（`report_register_sources_1126.py` 12/10 读到 3 笔）→ `report_utm_cycle.py` 改 SRC "dec16" / START (2026,12,10)；`report_dec9_regs_1203.py` 按「今天」取，不用改。报名表 vs Meta（今天）：SG [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · 考的是纪律 · ad 120250976104460521 报名表 1 / Meta 0（RM16，门槛 80，离得远）；MY 2 / 2 对上。周期 12/10 起 RM332（MY 192 / 2 报名、SG 139 / 0）。⚠️ 两小时汇报排程 cron 是 07:47–23:47，半夜 01:47 / 03:47 / 05:47 本来就不发（12/10 02:47 我误报「01:47 没送到」，04:47 已更正）。
  **12/10 09:47 晨报 Paid（`report_buyer_regs_1128.py`，不印个资）= 12/09 场**：第 854 行（12/09 stripe）这位买家唯一一次报名 = 12/05 webinar_dec9 · UTM「(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V10」（Facebook_Mobile_Reels）= 经广告成交 → MY STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V10（建置记录 ad 120252236206540329；12/06 01:20 monitor 按线关，RM82.48 / 1）；第 855 行（12/09 stripe）= 旧名单（最后一次报名 09/22 webinar_sep23，没有 dec9 报名）→ 不算本场广告；第 856 行（12/09 银行转账）= dec9 报名经 WhatsApp（wamsg）→ 不算广告；第 857–866 行无电邮电话 = 空白行。12/09 场经广告成交暂时 1 笔。07:47 → 09:47 monitor 0 支关、两账户 0 条人为改动、0 被拒。报名表 vs Meta（今天）：MY 4 / Meta 2——LUXURY MY 1012 › korea · ad 120251390712180329 报名表 2 / Meta 1（RM59，线 60；monitor 00:40 记 60 天 1 单 CPA 903）、1207 1-1-5 › 怕的其实是「不懂」 · ad 120252286126150329 报名表 1 / Meta 0（RM57，门槛 80）。周期 12/10 起 RM601（MY 325 / 2、SG 277 / 3）。
  **12/10 11:40 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 › Travel | SG 28+ · Video：为什么我做期货 · ad 120250976091710521**（12/10 起 RM80.73 / 1，CPL 80.73 > 80，`cpl_over_threshold`，60 天 0 单，SG run 48466126597；activity log 11:40–11:41 STOCKBLOOM-ADS 对得上；10:47 盯盘已预告）= 规则正确，不得自动开回；Travel 1-1-4 还有 V12 / V3 在跑（11:5x 空 campaign 检查 dry-run 0 个 EMPTY）。09:47 → 11:47 两账户无人为改动、0 被拒。周期 12/10 起 RM744（MY 409 / 9 报名 CPL 45、SG 332 / 5 CPL 66）。在跑 29 支（MY 17 / SG 12），日预算 RM1,144 不变（CBO）。
  **12/10 13:0x owner「有什么要我决定的吗」**：答「现在不用决定加预算 / 关广告」（这期 12/10 00:00 起只跑 13 小时，MY RM459 / 10 · CPL 46、SG RM371 / 5 · CPL 74，29 支都没到判定门槛），**周五 12/11 09:47 晨报有两天数据再提加不加**。12/23 录播的报名转化（旧 Webinarkit 自订转化 vs 像素完成报名）AskUserQuestion → owner「到时候再说」= 12/16 直播后再问，现在不准备。
  **12/10 13:2x owner「可以看看有成交的成绩，看要不要加钱」→ AskUserQuestion「先不加，周五再看（推荐）」= 定案**（monitor 05:20Z 实跑：在跑 29 支里只有 LUXURY MY 1012 › Luxury | MY 28+ · freestyle korea · ad 120251390712180329 有 60 天成交〔1 单，59 天前，CPA 923〕；12/09 场唯一经广告成交 = V10「怕的不是交易，是不懂」在 1204 News · ad 120252236206540329〔12/06 已被 monitor 关〕）。META：(LIVE) 1203 News › V10 · ad 120252220799650329 12/03–12/09 RM359 / 12（CPL 30）、12/10 RM44 / 0，趋势工具 CPR +131%；LUXURY korea 12/03–12/09 RM544 / 13（CPL 42）、12/10 RM72 / 2（CPL 36）。**周五 12/11 09:47 晨报再看**：LUXURY korea 12/10 起 CPL 仍 ≤40 → 提 STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · campaign 120251390705930329 CBO RM120 → RM144（+20%），owner 说了才执行。
  **12/10 13:40 monitor 按线关 STOCKBLOOM | NEW VIDEO · Broad | 1-1-5 | 1207 › Broad | MY 28+ · Video：怕的其实是「不懂」 · ad 120252286126150329**（12/10 起 RM80.41 / 1，CPL 80.41 > 80，`cpl_over_threshold`，60 天 0 单，MY run 48481304275；activity log 13:40 STOCKBLOOM-ADS 对得上；11:47 汇报已预告）= 规则正确，不得自动开回；1207 1-1-5 还有 V6 / V12 / V2(II) / V5 老师 在跑（13:5x 空 campaign 检查 dry-run 0 个 EMPTY）。⚠️ 报名表今天这支 2 笔（FB 动态 / IG 动态）vs Meta 1——monitor 只看 Meta；就算开回，Meta 不补到 2 下一轮也会照线再关（按代码推论，未验证）。11:47 → 13:47 两账户无人为改动、0 被拒。在跑 28 支（MY 16 / SG 12），日预算 RM1,144 不变（CBO），周期 12/10 起 RM872。
  **12/10 15:5x owner AskUserQuestion「开回这一支（推荐）」= 本人点名开回**：13:40 monitor 关的 STOCKBLOOM | NEW VIDEO · Broad | 1-1-5 | 1207 › Broad | MY 28+ · Video：怕的其实是「不懂」 · ad 120252286126150329，Meta 15:49 补算到 12/10 RM81.81 / 2（CPL 41，报名表也 2）。dry-run（META 读回：ad PAUSED、campaign 120252286122600329 / ad set 120252286123840329 ACTIVE、0 草稿、不在禁跑名单）→ META MCP 开 ad 层 → ✅ 读回 status ACTIVE / effective_status IN_PROCESS（刚开回在处理，下一次汇报确认回 ACTIVE、开始花钱）。按现在的数 monitor 应判留（推算，未验证——看下一轮实跑判词）。15:47 汇报：13:47 → 15:47 monitor 0 支关、两账户无人为改动、0 被拒；MY 12/10 起 RM531 / 16（CPL 33）、SG RM418 / 8（CPL 52）。在跑 29 支（MY 17 / SG 12），日预算 RM1,144 不变（CBO），周期 RM950。
  **12/10 21:01 monitor 按线关 STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · V9 · Video：1 分钟说服你 · ad 120252236205060329**（12/10 起 RM80.32 / 1，CPL 80.32 > 80，`cpl_over_threshold`，60 天 0 单，MY run 48551558691；activity log 21:01 STOCKBLOOM-ADS 对得上；19:47 / 20:47 已预告；报名表也 1 笔〔旧名 UTM〕）= 规则正确，不得自动开回；MY 1204 还剩 H1 · ad 120252236202740329（RM65 / 0，离 0 报名门槛 RM80 差 RM15；空 campaign 检查 dry-run 0 个 EMPTY）。19:47 → 21:47 两账户无人为改动、0 被拒，SG 0 支关。在跑 28 支（MY 16 / SG 12），日预算 → **RM1,072（MY 562 / SG 510）**，周期 12/10 起 RM1,230 → 到周三 15:00 约 RM7,358（推算）。
  **12/11 06:00 monitor 按 0 报名门槛 RM80 关 STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 › News | MY 28+ · H1 · Video：交易 Prop Firm 其实很容易 · ad 120252236202740329**（12/10 起 RM80.06 / 0，60 天 0 单，`zero_results_over_min_spend`，MY run 48657662491；activity log 06:00–06:01 STOCKBLOOM-ADS 对得上；12/10 20:47 起每次都预告）= 规则正确，不得自动开回。**06:5x 常设规则关空 campaign** STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 · campaign 120252236198990329（ABO，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。12/10 23:47 → 12/11 06:47 两账户无人为改动、0 被拒，SG 0 支关。在跑 27 支（MY 15 / SG 12），日预算 → **RM1,012（MY 502 / SG 510）**。
  **12/11 09:00–09:40 monitor 按线关 SG 2 支（都 60 天 0 单，`cpl_over_threshold`，规则正确，不得自动开回；activity log 09:01 / 09:40 STOCKBLOOM-ADS 对得上）**：[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V12 期货 · ad 120250931409460521（12/10 起 RM80.12 / 1，SG run 48686518642）、› Broad | SG 28+ · V3 · ad 120250930280700521（RM80.02 / 1，SG run 48692031217）。空 campaign 检查 dry-run 0 个 EMPTY（SG 1204 还剩 V9）。在跑 25 支（MY 15 / SG 10），日预算 → **RM912（MY 502 / SG 410）**，周期 12/10 起 RM1,771 → 到周三 15:00 约 RM6,528（推算）。
  **12/11 09:47 晨报 Paid（`report_buyer_regs_1128.py`，不印个资）**：第 857 行（12/10 stripe，Paid 行没有 UTM）这位买家唯一一次报名 = 12/05 webinar_dec9 · [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V2(II)（Facebook_Mobile_Feed）= 12/09 场第 2 笔经广告成交 → SG 1204 › V2(II) · ad 120250931405380521（12/07 07:17 monitor 按线关）。12/09 场经广告成交 → 2 笔（MY 1204 V10、SG 1204 V2(II)，两支都已被 monitor 关）；第 855 行旧名单、第 856 行 WhatsApp、第 858–866 行空白行。LUXURY MY 1012 › korea · ad 120251390712180329 12/10 起 RM125 / 2（CPL 63 > 40）→ 周五加预算的条件不成立，不提；monitor 判 `cpl_high_but_cpa_ok`（60 天 1 单，第 60 天）。
  **12/11 09:5x owner AskUserQuestion「现在加到 RM60（推荐）」= 定案**：[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 › Broad | SG 28+ · V9 · adset 120250930275300521 · ad 120250930276700521（12/10 起 RM77 / 5，CPL 15，每天花满 RM50）ad set 日预算 **RM50 → RM60（+20%）**（`execute_raise_sgv9_1211.py`，守门 = 名字 / ad set + campaign ACTIVE / 现预算刚好 RM50 / ad set 只有这支 ad 在跑；dry-run → 执行 run 48693621375，✅ 回读 RM60、ad set 与 ad 都 ACTIVE/ACTIVE）。monitor 照 NEW VIDEO RM80 判。日预算 → **RM922（MY 502 / SG 420）**。
  **12/11 10:20 monitor 按线关 (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V6 · Video：如果你收入不错 · ad 120252220786780329**（12/10 起 RM81.18 / 1，CPL 81.18 > 80，`cpl_over_threshold`，60 天 0 单，MY run 48697317532；activity log 10:20–10:21 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；MY 1203 还剩 V9 / V10（空 campaign 检查 dry-run 0 个 EMPTY）。09:47 → 10:47 两账户无人为改动（SG 只有我 09:52 加 V9 预算）、0 被拒，SG 0 支关。在跑 24 支（MY 14 / SG 10），日预算 → **RM872（MY 452 / SG 420）**，周期 12/10 起 RM1,857。
  **12/11 11:5x owner AskUserQuestion「加到 RM72（推荐）」= 定案**：(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V10 · adset 120252220796780329 · ad 120252220799650329（12/10 起 RM100 / 4，CPL 25，每天花满；12/09 场经广告成交 = 同一支 V10 视频在 1204）ad set 日预算 **RM60 → RM72（+20%）**（`execute_raise_myv10_1211.py`，dry-run run 48710187801 → 执行 run 48710264256，✅ 回读 RM72、ad set 与 ad 都 ACTIVE/ACTIVE）。monitor 照 NEW VIDEO RM80 判。09:47 → 11:47 monitor 0 支关、两账户 activity log 0 条改动、0 被拒。日预算 → **RM884（MY 464 / SG 420）**，周期 12/10 起 RM1,907。
  **12/11 13:5x owner AskUserQuestion「加到 RM72（推荐）」= 定案**：(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · H1 · adset 120250907874940521 · ad 120250907876290521（12/10 起 RM105 / 4，CPL 26，每天花满 RM60）ad set 日预算 **RM60 → RM72（+20%）**（`execute_raise_sgh1_1211.py`，dry-run run 48723609850 → 执行 run 48723702150，✅ 回读 RM72、ad set 与 ad 都 ACTIVE/ACTIVE）。monitor 照 NEW VIDEO RM80 判。11:47 → 13:47 monitor 0 支关、两账户 activity log 只有我 12:02 加 MY V10、0 被拒。日预算 → **RM896（MY 464 / SG 432）**，周期 12/10 起 RM1,979。
  **12/11 15:20 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · Video：考的是纪律 · ad 120250976104460521**（12/10 起 RM80.07 / 1，CPL 80.07 > 80，`cpl_over_threshold`，60 天 0 单，SG run 48735490042；activity log 15:20 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回；Travel 1-1-5 还有 V5 老师 / V6 / V2(II) 在跑（15:4x 空 campaign 检查 dry-run 0 个 EMPTY）。13:47 → 15:47 两账户无其它人为改动、0 被拒，MY 0 支关。在跑 23 支（MY 14 / SG 9），日预算 RM896 不变（CBO），周期 12/10 起 RM2,039。
  **12/11 19:5x owner AskUserQuestion「加到 RM120（推荐）」= 定案**：STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · campaign 120252286111170329（CBO；12/10 起约 RM208 / 9 报名，CPL 约 23；为什么我做期货 · ad 120252286118950329 RM112 / 6，CPL 19）CBO **RM100 → RM120（+20%）**（`execute_raise_nv114_1211.py`，dry-run run 48776761606 → 执行 run 48776879900，✅ 回读 RM120、campaign ACTIVE；4 支 ad 改预算后 IN_PROCESS，下一次汇报确认回 ACTIVE）。monitor 照 NEW VIDEO RM80 判。17:47 → 19:47 monitor 0 支关、两账户 activity log 0 条改动、0 被拒。日预算 → **RM916（MY 484 / SG 432）**，周期 12/10 起 RM2,171。
  **12/11 20:20–20:40 monitor 关 SG 2 支（都 60 天 0 单，规则正确，不得自动开回；activity log 20:20 / 20:40 STOCKBLOOM-ADS 对得上；19:47 汇报已预告）**：(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203 › Broad | SG 28+ · 20:20 V3 · Video：怕的其实是「不懂」 · ad 120250907883520521（12/10 起 RM80.51 / 1，CPL 80.51 > 80，`cpl_over_threshold`，SG run 48781404733）· 20:40 V12 · Video：星期二下午两点 · ad 120250907887020521（RM81.14 / 0，`zero_results_over_min_spend`，SG run 48784540342）。空 campaign 检查 dry-run 0 个 EMPTY（SG 1203 只剩 H1 · ad 120250907876290521）。19:47 → 20:47 两账户无人为改动（MY 只有我 19:51 加 1207 1-1-4 CBO，campaign 19:51 回到 Active）、0 被拒。在跑 21 支（MY 14 / SG 7），日预算 → **RM816（MY 484 / SG 332）**，周期 12/10 起 RM2,217 → 到周三 15:00 约 RM6,097（推算）。
  **12/12 08:20 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · Video：交易老师都不敢讲的事实 · ad 120250976101970521**（12/10 起 RM81.42 / 1，CPL 81.42 > 80，`cpl_over_threshold`，60 天 0 单，SG run 48904986982；activity log 08:20–08:21 STOCKBLOOM-ADS 对得上；07:47 汇报列 RM76 / 1）= 规则正确，不得自动开回；Travel 1-1-5 还有 V6 / V2(II) 在跑（08:5x 空 campaign 检查 dry-run 0 个 EMPTY）。07:47 → 08:47 两账户无人为改动、0 被拒，MY 0 支关。在跑 20 支（MY 14 / SG 6），日预算 RM816 不变（CBO），周期 12/10 起 RM2,683。
  **12/12 11:4x owner「还有什么广告可以建？」→ AskUserQuestion「现在建现在开」= 定案**（我推荐「建，周一 00:00 开」；`report_audiences_1119.py` 12/12 11:40，10/29 起真报名去机器人：MY Business Owner RM3,638 / 56 / 2 单 / CPA 1,819 / 3.6% = MY 每单成本最低，12/05 起没在跑；MY Broad CPA 1,966 · Luxury 2,499 · News 6,415；SG 除 owner 12/07 不要的 LAL 外没有更好的受众 → SG 不建）。建好（`execute_build_nv_bo_cbo_1212.py`，dry-run → 执行）：STOCKBLOOM | NEW VIDEO · Business Owner | 1-1-4 | 1212 · campaign **120252378174180329** · CBO RM100 · 回读 PAUSED › Business Owner | MY 28+ · adset 120252378175740329（兴趣 18 个 + geo / locales 复制自 BUSINESS OWNER 1017 › 120251454700740329，硬锁 28–65，Advantage+ 关；报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION，回读 ✅）· 为什么我做期货 ad 120252378178630329 · 怕的其实是「不懂」 ad 120252378180070329 · 怕的不是交易，是不懂 ad 120252378182320329 · 1 分钟说服你 ad 120252378186450329（复用 MY 1204 原 creative，链接 https://soochenginvesting.com/，追踪像素 2602956993413536；ad ACTIVE / IN_PROCESS 送审中）。版位没写 = 自动（含 AN / IG Explore）→ owner 在 Ads Manager 拿掉后再开 campaign。monitor：名字含 NEW VIDEO → RM80（按 config 名字子串，未实跑）；新位置无成交保护。开了 = MY 每天多 RM100。
  **12/12 12:xx owner「SG 也有什么可以建」→ AskUserQuestion「两个都建」= 定案（Broad CBO 我推荐；Purchase LAL = owner 12/07「不要 LAL」的本人改口）**（`report_audiences_1119.py` 12/12 11:40：SG Purchase LAL RM1,907 / 18 真报名 / 1 单 / CPA 1,907 / 5.6%；SG Broad RM10,090 / 99 / 4 单 / CPA 2,523 / 4.0%）。建好（`execute_build_nv_sg_broad_lal_1212.py`，dry-run → 执行），campaign 都回读 PAUSED、CBO 各 RM100，4 支 ad 复用 SG 1204 原 creative（链接 https://soochenginvesting.com/，追踪像素 2602956993413536，ACTIVE / IN_PROCESS 送审中），报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION（回读 ✅）：① [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 · campaign **120251063995290521** › Broad | SG 28+ · adset 120251063995600521（Advantage+ 开、建议 28–65）· 1 分钟说服你 ad 120251063996360521 · 怕的其实是「不懂」 ad 120251063996530521 · 交易 Prop Firm 其实很容易 ad 120251063996720521 · 星期二下午两点 ad 120251063997030521；② [SG] STOCKBLOOM | NEW VIDEO · Purchase LAL | 1-1-4 | 1212 · campaign **120251063997520521** › Purchase LAL 5% | SG 28+ · adset 120251063997770521（自订受众 PURCHASE 5% LAL SG〔seed: Paid Student List〕，复制自出过单的 1017 LAL 组 120249918199040521；硬锁 28–65、Advantage+ 关）· 1 分钟说服你 ad 120251063998480521 · 怕的其实是「不懂」 ad 120251063999070521 · 交易 Prop Firm 其实很容易 ad 120251063999320521 · 星期二下午两点 ad 120251063999570521。版位没写 = 自动（含 AN / IG Explore）→ owner 在 Ads Manager 拿掉再开。⚠️ Broad 1212 与在跑的 SG Broad 1204 V9 / 1203 H1 同受众（可能互抢，推测）。monitor：SG 线 80 / NEW VIDEO 80（未实跑）。两个都开 = SG 每天多 RM200。
  **12/12 12:17–12:24 owner 本人（Power Editor）开了三个 1212 = 有效**（WK「AN 我拿掉了，帮我开 3 个新的」；我读回时三个已经 ACTIVE，我没有再开）：12:17 MY Business Owner | MY 28+ · adset 120252378175740329 拿掉 Audience Network + IG Explore（留 Explore home），同时开 STOCKBLOOM | NEW VIDEO · Business Owner | 1-1-4 | 1212 · campaign 120252378174180329；12:24 SG Broad | SG 28+ · adset 120251063995600521、Purchase LAL 5% | SG 28+ · adset 120251063997770521 版位改动、8 支换 creative 重新送审，[SG] … Broad | 1-1-4 | 1212 · campaign 120251063995290521、… Purchase LAL | 1-1-4 | 1212 · campaign 120251063997520521 读回 ACTIVE。META 读回三组 publisher_platforms = facebook + instagram + whatsapp + threads、IG 只留 explore_home、**无 AN** ✅；0 草稿。SG 8 支 PENDING_REVIEW、0 错误。
  ⚠️ **MY Business Owner 1212 有 3 支卡住**：12:18 Meta 把 4 支 ad 改成「Update Required」（with_issue_code 3858385）——错误原文「Please authenticate your account: We think someone may have tried to access your account without permission… you won't be able to create or modify ads until you authenticate your account in Ads Manager」= **Meta 要 WK 在 Ads Manager 做账户验证**。WK 12:18 重新发布的 为什么我做期货 · ad 120252378178630329 12:20 过审 ACTIVE；怕的其实是「不懂」 · ad 120252378180070329、怕的不是交易，是不懂 · ad 120252378182320329、1 分钟说服你 · ad 120252378186450329 仍 WITH_ISSUES、不投放。要 WK 验证账户后在 Ads Manager 重新发布这 3 支（我不能代做；API 改动在验证前也会被拒）。
  **12:30 WK 验证账户后在 Power Editor 重新发布 3 支 = 有效**（activity log：Update Required → Pending Process ×3）。读回：3 支 ad 层 ACTIVE、IN_PROCESS（处理 / 送审中），为什么我做期货 ACTIVE；campaign 0 错误。下一次汇报确认 3 支转 ACTIVE、开始花钱、无被拒。
  日预算 **RM1,116（MY 584 / SG 532）**（CBO 合计）。
  **12/12 13:5x owner AskUserQuestion「周一 00:05 加（推荐）」= 定案**：STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · campaign 120251390705930329（CBO；12/10 起到 13:47 约 RM357 / 12，CPL 约 30：盖电脑 · ad 120251390711070329 RM160 / 7 · CPL 23、freestyle korea · ad 120251390712180329 RM191 / 5 · CPL 38、年纪大 RM6 / 0；korea 那 1 单快满 60 天、会掉出成交保护）**周一 12/14 00:05 CBO RM120 → RM144（+20%），条件 = 周六+周日（12/12–12/13）campaign CPL ≤30 且 ≥1 报名**、campaign ACTIVE、预算仍 RM120、底下无禁跑 / 被拒 ad 开着（`execute_raise_lux_1214.py`；13:50 dry-run 通过：现在周六 RM77 / 0，未到周一 → 不加；send_later trig_01Apy7U2D5rXRwc5VsmYKWqv 12/14 00:05 confirm=true）。不稳就不加。
  **12/12 19:40 monitor 按 SG 0 报名门槛 RM80 关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · Video：如果你收入不错 · ad 120250976103090521**（12/10 起 RM80.94 / 0，60 天 0 单，`zero_results_over_min_spend`，SG run 48969851899；activity log 19:40–19:41 STOCKBLOOM-ADS 对得上；10:47 起每次都预告）= 规则正确，不得自动开回；Travel 1-1-5 还剩 V2(II) · ad 120250976100870521（19:4x 空 campaign 检查 dry-run 0 个 EMPTY）。17:47 → 19:47 两账户无人为改动、0 被拒，MY 0 支关。在跑 31 支（MY 18 / SG 13），日预算 RM1,116 不变（CBO），周期 12/10 起 RM3,183。
  **12/13 02:20 monitor 按线关 [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 › Travel | SG 28+ · Video：60 秒，你试过吗 · ad 120250976100870521**（12/10 起 RM81.28 / 1，CPL 81.28 > 80，`cpl_over_threshold`，60 天 0 单，SG run 49009288659；activity log 02:20–02:21 STOCKBLOOM-ADS 对得上）= 规则正确，不得自动开回。**02:5x 常设规则关空 campaign** [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207 · campaign 120250976097790521（CBO RM100，dry-run EMPTY → 执行，✅ 回读 PAUSED/PAUSED）。00:47 → 02:47 两账户无其它人为改动、0 被拒，MY 0 支关。在跑 30 支（MY 18 / SG 12），日预算 → **RM1,016（MY 584 / SG 432）**，周期 12/10 起 RM3,459 → 到周三 15:00 约 RM7,019（推算）。
  **12/13 11:5x owner AskUserQuestion「周一 00:05 有条件加（推荐）」= 定案**：[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 · campaign 120251063995290521（CBO；12/12 开到 12/13 11:48 约 RM140 / 6，CPL 约 23：1 分钟说服你 · ad 120251063996360521 RM92 / 5 · CPL 18、怕的其实是「不懂」 · ad 120251063996530521 RM32 / 1）**周一 12/14 00:08 CBO RM100 → RM120（+20%），条件 = 周六+周日（12/12–12/13）campaign CPL ≤30 且 ≥1 报名**、campaign ACTIVE、预算仍 RM100、底下无禁跑 / 被拒 ad 开着（`execute_raise_sgbroad_1214.py`；12:13 dry-run 通过：周六+周日 RM144.71 / 6 · CPL 24.1，未到周一 → 不加；send_later trig_01KH3WqpJWAbgXsd6qiTi6wD 12/14 00:08，排在 00:05 LUXURY 那支之后）。不稳就不加。11:47 汇报：MY monitor 11:00 那轮 Meta 400「unexpected error」失败，11:20 起正常；0 支关、两账户无人为改动、0 被拒。
  **12/13 13:20 monitor 按 0 报名门槛 RM80 关 STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 › Broad | MY 28+ · Video：交易 Prop Firm 其实很容易 · ad 120252286114950329**（12/10 起 RM80.12 / 0，60 天 0 单，`zero_results_over_min_spend`，MY run 49071107289；activity log 13:20 STOCKBLOOM-ADS 对得上；12/12 22:52 起每次都预告）= 规则正确，不得自动开回；1207 1-1-4 还有 为什么我做期货 / 怕的不是交易 / 1 分钟说服你 在跑（13:5x 空 campaign 检查 dry-run 0 个 EMPTY）。12:5x owner 问「CPL 如何、哪些危险」→ 答：只有这一支会关、其余都在线内，不建议提早手动关；要更严的线请 owner 给数字、先 dry-run。11:47 → 13:47 两账户无其它人为改动、0 被拒，SG 0 支关。在跑 29 支（MY 17 / SG 12），日预算 RM1,016 不变（CBO），周期 12/10 起 RM4,183。
  **12/14 00:05 已加（send_later trig_01Apy7U2D5rXRwc5VsmYKWqv，`execute_raise_lux_1214.py` confirm=true）**：STOCKBLOOM | LUXURY MY | 1-1-4 | 1012 · campaign 120251390705930329 周六+周日（12/12–12/13）RM278.01 / 10 报名 · CPL 27.8 ≤ 30 → CBO **RM120 → RM144（+20%）**，✅ 回读 ACTIVE / RM144；3 支 ad（盖电脑 · ad 120251390711070329、年纪大 · ad 120251390713510329、freestyle korea · ad 120251390712180329）改预算后 IN_PROCESS，下一次汇报确认回 ACTIVE。日预算 → **RM1,040（MY 608 / SG 432）**。
  **12/14 00:09 已加（send_later trig_01KH3WqpJWAbgXsd6qiTi6wD，`execute_raise_sgbroad_1214.py` confirm=true）**：[SG] STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1212 · campaign 120251063995290521 周六+周日（12/12–12/13）RM200.54 / 7 报名 · CPL 28.6 ≤ 30 → CBO **RM100 → RM120（+20%）**，✅ 回读 ACTIVE / RM120；4 支 ad（星期二下午两点 · ad 120251063997030521、1 分钟说服你 · ad 120251063996360521、怕的其实是「不懂」 · ad 120251063996530521、交易 Prop Firm 其实很容易 · ad 120251063996720521）改预算后 IN_PROCESS，下一次汇报确认回 ACTIVE。日预算 → **RM1,060（MY 608 / SG 452）**。
  **12/14 09:5x owner AskUserQuestion「加到 RM144（推荐）」= 定案**：STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 · campaign 120252286111170329（CBO；12/10 起在跑 3 支 RM449 / 17 报名，CPL 约 26：为什么我做期货 · ad 120252286118950329 RM231 / 8 · CPL 29、怕的不是交易，是不懂 · ad 120252286116480329 RM115 / 4 · CPL 29、1 分钟说服你 · ad 120252286113280329 RM103 / 5 · CPL 21；report_watch_hourly 09:48）CBO **RM120 → RM144（+20%）**（`execute_raise_nv114b_1214.py`，dry-run → 执行，✅ 回读 ACTIVE / RM144；3 支 ad 改预算后 IN_PROCESS，下一次汇报确认回 ACTIVE）。monitor 照 NEW VIDEO RM80 判。09:47 晨报：Paid 12/09 场经广告成交仍 2 笔（MY 1204 V10、SG 1204 V2(II)）；第 858 行（12/12 stripe）= 旧名单（只有 08/24 SG 旧广告报名，没有 dec16 报名）不算；第 859–866 行空白行。07:47 → 09:47 monitor 0 支关、两账户 0 条人为改动、0 被拒。日预算 → **RM1,084（MY 632 / SG 452）**。
  **12/14 11:5x owner AskUserQuestion「加到 RM86（推荐）」= 定案**：(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 › News | MY 28+ · V10 · adset 120252220796780329 · ad 120252220799650329（12/10 起 RM331 / 13 报名，CPL 25，MY 报名最多；report_watch_hourly 11:48）ad set 日预算 **RM72 → RM86（+20%）**（`execute_raise_myv10b_1214.py`，dry-run → 执行，✅ 回读 RM86、ad set 与 ad 都 ACTIVE/ACTIVE）。monitor 照 NEW VIDEO RM80 判。09:47 → 11:47 monitor 0 支关、两账户 0 条人为改动、0 被拒。日预算 → **RM1,098（MY 646 / SG 452）**。
  **12/14 15:xx owner「1-1-5 财富 keywords no advantage+ stockbloom 30-60 (MY)」+「你 pick 变现最好的 5 个广告内容」+ 截图受众 → AskUserQuestion「RM100，照方案建（推荐）」= 定案**（`report_top_creatives_1214.py` 15:12，10/29 起、报名表真报名去机器人、成交 = 买家买前最后一次带 UTM 报名：用我的方法 4 单 / CPA 1,600 · 年纪大 4 / 1,674 · korea 2 / 3,626 · 怕的不是交易，是不懂 1（12/09 场 Paid 第 854 行，报表因旧名 UTM 没认到，手动对上）· 60 秒，你试过吗 1 / 365；候补 炒了五年 / 盖电脑 / 决定变少 各 1 单）。⚠️ 这支报表一次拉 MY 10/29 起 ad 层数据被 Meta 400 拒，改成 7 天分段、每页 100 才跑通（同时段 MY monitor 也一直 400）。
  建好（`execute_build_wealth_my_1214.py`，dry-run → 执行）：STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214 · campaign **120252403138370329** · CBO RM100 · 回读 PAUSED › Wealth | MY 30-60 · adset 120252403138800329（geo / locales 20/21/22 来自 BUSINESS OWNER 1017 › 120251454700740329；**30–60 硬锁**〔owner 本人指定，取代 28+〕、Advantage+ 关；兴趣一组 OR：First class travel 6003076027139 · Wealth management 6003484864669 · Investor 6003587074473 · Portfolio (finance) 6003686523238 · High-net-worth individual 6007695620311 + 行为 Engaged shoppers 6071631541183；报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION，回读 ✅）· 用我的方法 ad 120252403139390329（新 creative 1168250075589708）· 年纪大 ad 120252403140300329（新 1836450277571939）· freestyle korea ad 120252403140700329（新 1918233409545236）——这 3 支用原视频 / 文案 / 标题 / url_tags 新建，链接由 /webinarkit-register-wed 改成 https://soochenginvesting.com/（实测只有根链接的表单 = CompleteRegistration → /thank-you；webinarkit 页提交后去 webinarkit-thankyou-327933）；怕的不是交易，是不懂 ad 120252403141580329（沿用 1203 V10 creative 4201969283429453）· 60 秒，你试过吗 ad 120252403142070329（沿用 1207 creative 1369495945166974）。5 支链接回读 = https://soochenginvesting.com/、追踪像素 2602956993413536，ad ACTIVE / 送审中。版位没写 = 自动（含 AN / IG Explore）→ owner 在 Ads Manager 拿掉再自己开。monitor：名字没有 NEW VIDEO → MY 一般线 RM60 / 60（按 config，未实跑）；新位置无成交保护。⚠️ korea 文案有「零本钱」「利润归你」、60 秒 画面有 300 美金道具钞票——若被拒立刻报告、建议 DELETE、不申诉。开了 = MY 每天多 RM100。
  **12/14 15:xx owner「1-1-5 财富 keywords no advantage+ stockbloom 30-60 (SG)」+「你 pick 变现最好的 5 个广告内容」+ 同一张截图 → 照 MY 同一套建（同 5 支、同兴趣 / 行为、30–60 硬锁、Advantage+ 关、CBO RM100，跟 MY 一样；SG 单看 用我的方法 / 年纪大 各 2 单、60 秒 1 单）**。建好（`execute_build_wealth_sg_1214.py`，dry-run → 执行）：[SG] STOCKBLOOM | 财富 · Wealth | 1-1-5 | 1214 · campaign **120251085604640521** · CBO RM100 · 回读 PAUSED › Wealth | SG 30-60 · adset 120251085605190521（geo SG / locales 20/21/22 来自 [SG] BUSINESS OWNER SG 1023 › 120250027167510521；兴趣 / 行为同 MY 1214；报名转化 = 像素 2602956993413536 + COMPLETE_REGISTRATION，回读 ✅）· 用我的方法 ad 120251085606250521（新 creative 3802014076617301）· 年纪大 ad 120251085606770521（新 1553360656604325）· freestyle korea ad 120251085607930521（新 4837245913226929）——这 3 支用 [SG] BROAD SG 1030 原 SG creative 的视频 / 文案 / url_tags 新建，链接改 https://soochenginvesting.com/（SG 年纪大 / korea 原本就没有标题，照原样不加）；怕的不是交易，是不懂 ad 120251085608910521（沿用 (LIVE) [SG] 1203 V10 creative 1021226097699110）· 60 秒，你试过吗 ad 120251085609900521（沿用 [SG] 1204 V2(II) creative 1161450379971809，12/09 场成交那支）。5 支链接回读 = https://soochenginvesting.com/、追踪像素 2602956993413536，ad ACTIVE / 送审中。版位没写 = 自动（含 AN / IG Explore）→ owner 在 Ads Manager 拿掉再自己开。monitor：SG 线 RM80 / 80（按 config，未实跑）；新位置无成交保护。⚠️ korea / 用我的方法 11/05 在 SG 有旧副本被拒（例外 C）、korea 文案「零本钱」、60 秒 画面美金钞票——若被拒立刻报告、建议 DELETE、不申诉。开了 = SG 每天多 RM100。
  ⚠️ **12/14 12:20 起 monitor 连续失败（Meta 400「intermittent / unexpected error」，12:20 那轮是 403 限流）**：MY 12:20 → 15:40 每轮失败；SG 15:00 那轮成功（12 支全留、0 关），15:20 / 15:40 又失败。15:48 `report_watch_hourly.py` 的 traceback 指出卡在 `monitor_cpl.py` 303 行——老将用的「10/16 起每支 ad 花费 + 报名」大查询（account_insights level=ad）；同一时间 `report_top_creatives_1214.py` 的 10/29 起 ad 层大查询也被拒，改成 7 天分段 + 每页 100 才跑通。另：MY「最近 3 个整点小时 RM0 / 0 报名」、今天花费 14:4x RM263 → 15:48 RM262、两账户 activity log 14:50 后 0 条（连我 15:2x / 15:4x 建的两个 1214 都没出现）= Meta 报表 / 记录这段时间没更新（推测 Meta 那边延迟，未验证）。我手动 dry-run 一次（14:44）也失败；没有改 monitor。
  **11/26 16:xx owner「SG 为什么这么贵？」→「那 SG 要怎么降低 CPL？」→ 时段测试选「C 先不动」= 定案**（`report_sg_why_1126.py` / `report_sg_levers_1126.py` / `report_sg_hours_1126.py`，Meta insights，不含 11/13）：
  SG 贵 = CPM 约 MY 2 倍（这一期 275 vs 144；历来 201–320），CTR / 点击→LPV 与 MY 相同。**最大差别是钟点**：SG 00:00–12:00 CPL 101（10/29–11/12）/ 122（11/14–11/25），12:00–24:00 CPL 36 / 38；18–21 时 CPL 18、00–03 时 192；SG 64% 的钱花在 00–12 时（11/26 到 16:00 = 81%）。MY 同样规律（00–12 CPL 52–57 vs 12–24 26–31）。
  ⚠️ 更正：四个星期 SG（不含 AN）落地页→报名 21.8% ≥ MY 17.1%——11/26 当天 6.4% 是上午时段造成的，不是 SG 落地页本来就差。次要杠杆（小）：IG 动态 + FB 限时动态 11% 花费 CPL 163；65+ CPL 128；SG 兴趣受众偏贵（Investment 206 · Day Trading 156 · Golf 136），Broad 53。
  owner 选 C：不做时段排程、不新建 lifetime 排期 campaign，照跑交给 monitor RM80。以后不再主动提时段测试，除非 owner 再问。
  **11/25 23:4x owner「先跑了我们观察 再调整预算，因为距离下一个直播还有 6 天」**：00:00 照原定开 8 个、预算不动；每小时汇报最后一行加「照现在速度到 12/02 15:00 约 RMx（推算）vs 目标 RM6,250」，调预算等 owner 开口。
  **11/25 23:xx owner「paid student list 里面没有 day trading 进来的成交的广告啊？」= 对**（`report_buyer_regs_1125.py`）：第 843 行那位买家的报名记录 = 04/22 webinar_apr22（旧账户 MTC Omakase/wagyu）→ 11/16 webinar_nov18（DAY TRADING 1017 › Day Trading | MY 28+，上一场）→ **11/25 webinar_nov25 当天报名、不带 UTM**；Paid 行自己也没有 UTM。这一场的报名不是经 Day Trading 广告来的 → 跟 11/19「旧名单用不带 UTM 的链接重新报名」同一类，**不算 Day Trading 成交**（monitor 的「买前最后一次带 UTM 报名」规则仍会把它记到 DT 年纪大，该位已关）。11/25 场真正经广告报名而成交 = 2 笔：MY BROAD MY › 用我的方法 · ad 120251456458520329、SG BROAD SG › 我跟你讲 · ad 120250144814180521（已删）。以后报每场成交：先看买家**这一场**的报名有没有带 UTM，没带的列为「旧名单无 UTM 重报」。
  **11/25 22:3x 直播成交（`report_next_cycle_my_1124.py` / `report_live_sales_1125.py`，Paid 表截至 22:31）**：11/25 日期 10 行（各 RM2,399）；有电邮电话的 2 行都认到 MY 广告——BROAD MY | 1-1-5 | 1017 › Broad | MY 28+ · 用我的方法 · ad 120251456458520329（新名单，11/22 首报名；10/29 起 RM917 / 22 真报名 / CPA 917，本期真 CPL 35）、DAY TRADING | 1-1-5 | 1017 › Day Trading | MY 28+ · 年纪大 · ad 120251454717600329（旧名单 04/22 首报名、11/16 最后一次带 UTM 报名；该位 owner 11/21 关 = 定案）；8 行还没电邮电话（认不到，含不知道是不是 SG）。11/23、11/24 各 1 笔银行转账 = 10/29 起无带 UTM 报名（旧名单），不算这期广告。MY 10/29 起 7 单 / CPA 2,245（11/24 是 5 单 / 3,107）。BEST CPA 在 Broad 弱：年纪大 RM522 / 11 真报名 / 0 单、Broad × 盖电脑 RM259 / 0 真报名。→ 下期建议改一处：Broad 从 BEST CPA 1-1-3 改成 BROAD MY 1017（用我的方法 + korea），其余不变，约 RM450/天；问 owner 中。⚠️ `report_live_sales_1125.py` 第一次跑（adbot-ops run 45635130661）把 Paid 表「名字 / Remark」栏印进 Actions log——过滤已修（2c2361f）；我删 log 被权限拒绝，留给 owner 决定。
  **11/23 17:40 monitor 按 CPA 硬线关 BUSINESS OWNER | 1-1-5 | 1017 › Business Owner | MY 28+ · 盖电脑 · ad 120251454701640329**（周四起 RM611.35 / 10，CPL 61；60 天 CPA 1,204 / 1 单 > 1,200，`cpa_hard_stop`）= 规则正确（11/19 已预告「60 天再花约 RM440 仍 1 单就会被关」），不得自动开回。**17:50 常设规则关空 campaign** (Webinarkit) STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1017 · campaign 120251454700150329（CBO RM100，dry-run → 执行，回读 PAUSED）。日预算 → RM730（MY 450 / SG 280），推算约周二 11/24 17:20 碰 RM5,950。
  ⚠️ **11/23 16:00–17:00 News V5 · ad 120251840063080329 Meta 记 3 个报名，但那一小时只有 1 次点击 / 1 LPV**（ad 每小时数据）；报名表 MY 广告今天 8 vs Meta 13 → 疑似同一人重复报名或像素重复计（推测，未验证）。monitor 用 Meta 数，这 3 个会让 V5 看起来比实际好。
  **11/24 09:40 monitor 按线关 [SG] BROAD POOL | 1-1-4 | 1123 › Broad | SG 28+ · 用我的方法 · ad 120250754566010521**（周四起 RM84.29 / 1，CPL 84.29 > 80，`cpl_over_threshold`，60 天 0 单）= 规则正确，不得自动开回；BROAD POOL 还有 决定变少 / 盖电脑 / 年纪大 在跑（空 campaign 检查 0 个）。
  **11/24 11:01 monitor 按线关 CBO · LUX BEER OMAKASE | 1-3-3 | 1120 › Luxury Goods | MY 28+ · 决定变少 · ad 120251995655320329**（周四起 RM80.40 / 1，CPL 80.40 > 80，`cpl_over_threshold`，60 天 0 单）= 规则正确，不得自动开回；MY CBO 还有 7 支在跑（空 campaign 检查 0 个）。
  **11/24 14:20 周期花费碰 RM5,950 关停线（monitor SPEND CAP：RM5,950.73）→ monitor 在 campaign 层 `CAP-PAUSE` 两个账户全部 9 个 ACTIVE campaign**（activity log 14:20 STOCKBLOOM-ADS 9 条 Active→Inactive 对得上；14:50 读回两账户 0 个 ACTIVE campaign、0 支在投放）：MY BROAD MY | 1-1-5 | 1017 · 120251454704570329、NEW VIDEO · News | 1-5-1 | 1110 · 120251840045110329、BEST CPA · Broad | 1-1-3 | 1120 · 120251993979260329、LOW CPL · Broad | 1-1-3 | 1120 · 120251993985380329、CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · 120251995650640329；SG BROAD POOL | 1-1-4 | 1123 · 120250754563820521、LOW CPL · Broad | 1-1-3 | 1120 · 120250706566080521、CBO · LAL INVEST LUX | 1-3-3 | 1120 · 120250705919180521、BROAD SG | 1-1-5 | 1030 · 120250144810670521。ad / ad set 层没动。到周三 15:00 前有人开回会被下一轮再关；15:00 后 cap 不再动作，campaign 保持 PAUSED，下期由 owner 自己开（周四开回 = owner 手动）。这期最终：周四起 MY RM3,719 / 76 报名 CPL 49、SG RM2,235 / 23 CPL 97，合计 RM5,954 / 99 = CPL 60（Meta 数）。
  **11/24 14:5x owner「有变化才发」（AskUserQuestion）**：碰线后到 owner 周四开新一期之前，每小时排程（trig_01KLefTqUatTBvX1135EcxPX，prompt 已改）照查（有没有 campaign 变 ACTIVE / 花钱、CAP-PAUSE、周期花费比 RM5,954 多 RM10 以上、两支申诉的复审结果、新被拒、人为改动），**有变化才发汇报，没变化不发**；owner 开新一期后恢复完整每小时汇报（开之前要 owner 给新上限数字）。
  **11/24 15:2x owner「只开 MY，上限 RM6250」（AskUserQuestion：「为了更多报名，开吗？」，我推荐只开 MY / RM6,500）**：PR #100（97f0305）两个 config `spend_cap.cap_myr` 6000 → **6250**（buffer 50 → 关停线 **RM6,200**，start / end 不变）；合并前分支 monitor dry-run（MY 45348756849 / SG 45348760223）= `RM5954.01 of RM6250 (stops at RM6200)`、没触发上限。15:34 `execute_reopen_my_1124.py`（dry-run → 执行）只在 campaign 层开回 MY 那 5 个被上限关的 campaign，15 支 ad 读回全部 ACTIVE（BROAD MY 2 · News V5 1 · BEST CPA 2 · LOW CPL 2 · CBO LUX BEER OMAKASE 8）；ad / ad set 层没动（🚫 赚美金 ad 层仍 PAUSED）；SG 4 个仍关着。开回时周期花费 RM5,954.09、离 RM6,200 剩 RM246。每小时汇报恢复完整版。
  **11/24 15:4x owner「不改，照现在跑」**（我推荐 MY 预算减半让 RM246 撑到周三 15:00）：MY 预算不动（RM450/天），花到 RM6,200 由 monitor CAP-PAUSE，推算今晚到明早（未验证）。这期不再提预算。
  **11/25 07:00 周期花费碰 RM6,200 关停线（monitor SPEND CAP：RM6,210.53）→ monitor `CAP-PAUSE` MY 5 个 campaign**（activity log 07:00 STOCKBLOOM-ADS ×5 Active→Inactive 对得上；07:48 读回两账户 0 个 ACTIVE campaign）：BROAD MY | 1-1-5 | 1017 · 120251454704570329、NEW VIDEO · News | 1-5-1 | 1110 · 120251840045110329、BEST CPA · Broad | 1-1-3 | 1120 · 120251993979260329、LOW CPL · Broad | 1-1-3 | 1120 · 120251993985380329、CBO · LUX BEER OMAKASE | 1-3-3 | 1120 · 120251995650640329。11/24 15:34 开回到碰线 monitor 0 支 ad 关停。这期最终（周四起，Meta）：MY RM3,976 / 84 报名 CPL 47、SG RM2,237 / 26 CPL 86，周期花费 RM6,212。每小时排程改回「有变化才发」（trig_01KLefTqUatTBvX1135EcxPX）；owner 开新一期后恢复完整汇报（要先给新上限数字）。
  **11/25 13:xx owner 自己的花费表 SG 少 RM470.41 → 对上了（owner「数字对上了」）**：他漏算 4 个当期关掉的 SG campaign——11/20 WINNERS 1020 RM172.53 · PURCHASE LAL 5% 1017 RM102.13 · TRAVEL SG 1030 RM87.46 · NEW VIDEO · Broad 1110 RM24.74；11/21 PURCHASE LAL RM73.56 · NEW VIDEO · Broad RM9.99。这期实际：MY RM3,980 · SG RM2,236 · 合计约 RM6,218。以后 owner 数字对不上，先按 campaign × 天拆，找当期已关的 campaign。
  **11/25 15:5x owner「下期上限 RM6250」→ PR #101（2b40aea）**：两个 config `spend_cap` start **2026-11-26**（00:00 MYT）· end **2026-12-02 15:00** · cap 6250 / buffer 50 = 关停线 **RM6,200**（MY 5.0 + SG 合计）。新测试 `test_live_configs_cap_window_is_the_dec02_cycle` 读正式 config 证明窗口（11/25 23:59 不生效、11/26 00:00 起两账户相加、12/02 15:00 停）；旧 config 跑同测试失败、新 config 通过；分支 monitor dry-run 两边 success（窗口未开，无 SPEND CAP 行）。
  日预算 → RM1,160（MY 700 / SG 460），约周二 11/24 02:00 碰 RM5,950。
  **11/16 23:01 monitor 关 SG BROAD SG 用我的方法 · ad 120250144813920521**（CPL 98.55）——那次 Meta 400 读不到 60 天花费，CPA 保护失效（60 天 CPA 约 1,191 本应受保护）；
  离 RM1,200 硬线只差约 RM9，建议不开回。owner「修」→ **PR #92**：读不到 CPA 数据的那一次不做任何 CPL / 0 报名关停（reason `cpa_unavailable_hold`），禁跑照关，下一次再判。
- **11/12 晚 monitor 两项改动（PR #90，owner「改吧」+「SG 的关停线从 95 降到 80」）**：
  ① 成交比对忽略 campaign 名中间的「| 1-1-4 |」结构段（BUSINESS OWNER / BROAD MY 由 1-1-4 改名 1-1-5，ad 的 UTM 仍是旧名），
  其余照旧（同 campaign · 同 ad set · 同 ad）；上线前查过 MY 15 / SG 60 个 campaign 0 撞名，受影响只有 BUSINESS OWNER 年纪大、盖电脑 各认回 1 单。
  ⚠️ **教训（11/12 21:40）**：认回成交不等于「受保护」——monitor 的 CPA 用 **60 天花费 ÷ 成交**。BUSINESS OWNER 年纪大 · ad 120251454702680329
  认回 1 单后 CPA = 60 天 RM1,640 / 1 → 超 RM1,200 硬线，被 monitor `cpa_hard_stop` 关掉（改之前看作 0 成交，不触发硬线）。
  我事前用 10/29 起花费说它会受保护 = 算错窗口。owner「照关」。以后判断「会不会被保护 / 被 CPA 硬线关」一律用 monitor 的 60 天口径。
  ② **SG 关停线 95 → 80**（`config.sg.yaml` kpi.cpl_threshold_myr）。老将 RM150 宽限照旧（owner 未批取消）。owner 方针：「把 CPL 降下来…贵、浪费钱的广告就关掉」。
- **11/12 21:30 owner 本人在 Ads Manager 手动调整（activity log 取证）**：
  - MY **DAY TRADING | 1-1-5 | 1017 开回**（campaign 120251454713670329，CBO RM165）+ 两支 ad 开回：
    Day Trading | MY 28+ · 年纪大 · ad 120251454717600329、korea · ad 120251455974450329（owner 11/9 手动关的，这次他本人开回 = 有效）。
  - SG：关掉 NEW VIDEO · Broad › V2 · ad 120250544539830521、Golf Pickleball › V1 · ad 120250544690430521；
    NEW VIDEO · Travel / Golf Pickleball 两个 campaign 层关掉。SG 新视频只剩 Broad › V4 · ad 120250544546540521。
  - MY 新视频他点了几下开关，最终状态不变（7 支照跑）。日预算 → 约 RM965（MY 785 / SG 180）。
- **11/12 22:xx owner 定案**：「关」→ BROAD MY 两支关掉（korea · ad 120251456191090329：10/29 起 CPA RM1,662；盖电脑 · ad 120251454707880329：
  10/16 起 RM106 / 0 报名；`execute_broadmy_close_1112.py`），BROAD MY campaign 已无在跑 ad；BUSINESS OWNER 年纪大「照关」；
  **老将 RM150 宽限保持**；**MY 0 报名门槛 RM80 → RM60**（PR #91，新视频仍 RM80）。日预算 → 约 RM815（MY 635 / SG 180）。
- **11/12 22:09 新视频「留子弹」（owner「做」：「先暂时关掉没有出成绩的广告…等 2 天后…才开…平摊广告留子弹给 2 天后」）**：
  当天 0–1 报名的 4 支先停（Luxury V1 · ad 120251840350550329、V2 · ad 120251840352430329、V4 · ad 120251840364150329、
  News V5 · ad 120251840063080329；`execute_nv_hold4_pause_1112.py`），**周六 11/14 00:00 自动开回**（`execute_nv_hold4_reopen_1114.py`，
  排程 trig_015BgBKsgnmWwNtWPG3zJmZx）。这 4 支是「暂停待开」，不是 owner 定案关。继续跑：MY Broad V2、News V2、News V4、SG Broad V4。
  日预算 → 约 RM615（周六开回后回到约 RM815）。注意：开回后它们本周已花 RM64–69，monitor 很快在 RM80 判。
- **出席数据（11/11 场，报名表 × Webinarkit 出席名单）**：广告带来的 101 个报名只来 18 人（18%）；周四–周日报名 2/48（4%）、
  周一–周三 16/53（30%）；65 人在 Webinarkit 完全没有记录（从没点进场链接）→ 怀疑报名后的提醒 / Zoom link 流程有漏，已请 owner 查。
- 2026-11-10 建了 MY（News / Luxury Goods / Broad）+ SG（Broad / Travel / Golf Pickleball）各 3 个 `NEW VIDEO … | 1-5-1 | 1110`，
  Video 57–61（`scripts/specs_newvideo_1110.json`、`execute_build_newvideo_1110.py`）。News 的原始来源（旧账户 MTC - News）已无读取权限，
  兴趣改用 MY 3.0「AdSet (News MY 25+)」。

## Monitor 触发（2026-11-03 起）

GitHub 自带的 `schedule` 实测只有 3–10 小时跑一次（cron 写 20 分钟，被 GitHub 节流），所以 owner 11/3 选方案 A：
**cron-job.org 每 20 分钟各 POST 一次 `workflow_dispatch`**（「adbot monitor MY」→ `adbot-monitor-my5.yml`、
「adbot monitor SG」→ `adbot-monitor-sg.yml`，body `{"ref":"main"}`，dry_run 默认 false = 正式执行），GitHub schedule 留作备份。
用 owner 的 fine-grained token（只开 soocheng-ads · Actions read/write）—— **2026-12-03 到期，到期前要换**（11/30 已排提醒）。
验证：两条 workflow 的 run list 里应每 20 分钟出现一次 `workflow_dispatch`。
**12/03 实测：最后一次 cron 触发 = 11:40 MYT（03:40Z），12:00 / 12:20 / 12:40 都没有 → token 很可能当天到期（推测，cron-job.org 那边看不到）。owner「教我怎么换 token」→ 已给步骤（GitHub 重新产生 fine-grained token：只开 soocheng-ads · Actions 读写 → cron-job.org 两个任务的 Authorization 换新值 → Test run）。换好后确认 run list 恢复每 20 分钟。** **13:1x owner「换好了」→ 13:19 两条 Test run（MY 47041756578 / SG 47041732262）+ 13:20 两条（MY 47041886415 / SG 47041884369）都是正式执行、success、0 支关；周期花费 RM266.63。13:40（05:40:18Z）两条 cron 触发如期出现 = 已恢复每 20 分钟。**

## 账户现况（2026-10-08）

- **MY 3.0 `act_759339046918885` 已封（2026-09-23）**——只读取证用，不投。
- **MY 5.0 `act_2285351942292267`「[MY] MTC X SB 5.0」**（config `config/config.my5.yaml`，pixel 2602956993413536）：
  2026-10-08 建了 3 条 1-1-5（DAY TRADING / BUSINESS OWNER 兴趣硬锁 30+、BROAD 30+），每条 CBO RM100，
  同样 5 支干净 post 复用 ad。**与两个被封账户、SG 同一个 BM（Soo Cheng X MTC 2 / 769016565904540）**——
  这里任何一支被拒都是整个 BM 家族的 strike：只上从没被拒过的素材、小预算、被拒立刻 DELETE 不申诉。
- **SG `act_893025326577600`**（`config/config.sg.yaml`）：唯一有投放历史的活账户，14/10 直播的流量来源。
  **SG 目标线（owner 2026-11-02「照这个计划走」）**：SG 贵在 CPM（10/29–11/2 RM240 vs MY 122），CTR / 报名页转化与 MY 相同；
  但 SG 报名转成交 6.0% vs MY 3.7%（9/1 起，按电话国码）→ **SG CPL ≤80 ≈ MY CPL 48 的每学员成本**，所以 SG 判「好」用 ≤80，
  monitor 关停线仍是 95。直播后按每学员成本判（≤RM1,500 加码 / >RM2,000 砍）；SG 不再试「不锁语言 ALL LANG」（10/26 测试 0 报名）。
- **2026-10-08 15:13 SGT，MY 5.0 DAY TRADING 的 `Video：不选 forex 不选黄金` 被拒**（团队成员在 Ads Manager
  把它改成 WhatsApp 目的地 → 新 creative → 重审 → Not approved；通知里露出的文案「涨跌都能赚，而且不用自己的本钱」
  是收益承诺 + 零本钱，同一段文案挂在 SG 4 个在跑位上）。**owner 决定自行申诉（规则第三条的例外，他本人拍板）**；
  申诉当天再被拒，owner 把 MY 5.0 的 3 支副本删掉。**owner 2026-10-08 裁定「MY 是 MY，不用碰到 SG」**：
  这次被拒**不外溢到 SG**——SG 的 不选 forex 位照跑，`不选 forex` **不进** banned_creatives、不加 🚫；
  报告 / monitor 不得再把 SG 的 不选 forex 列为「需要关」。（这是 owner 对 9/23 全家族规则的本人例外，仅此一支。）
  教训：**新账户的 ad 不要在 Ads Manager 里改 creative / 加 WhatsApp**——改一次 = 新 creative 重审一次。

## UTM 追踪（2026-10-29 诊断 + 修好）

10/21、10/28 两场的 Register 表 UTM **不是本次报名的来源**，而是客户系统里该联系人的「第一次来源」
（webinar_oct28：回头客 57/68 带旧 campaign UTM、其中 50 个与其首次报名完全相同；新客 93/100 空白；
(Webinarkit) campaign UTM = 0）——所以「成交对不回 Webinarkit 广告」是追踪假象，不是广告没带单。
**修法（10/29 上线并验证）**：GHL 报名页 tracking code 把网址 utm_campaign / utm_source / utm_content /
utm_medium 写进 Webinarkit 隐藏栏位 Custom Field 2 / 3 / 4 / 5；写 Register 表的自动化改读这 4 个栏位。
⚠️ 以后**每换一个报名页都要贴同一段 tracking code**（`webinarkit-register-wed` 现跳转 `1-page-187152-527570-516624`）。
10/28 及以前的 Register UTM 不可用于成交归因。

## Key locations

- **Approved copy bank** (the 8 ads): Notion page **"SOOCHENG-Andromeda"**
  (`38a82b424496810f8df7c2debb7c410f`).
- **Content Pipeline DB:** Notion "Stock Bloom Content Pipeline Template".
- **Copy-gen prompt:** `prompts/caption_system.md` · **Audience truth:** `config/audience.md`.
- **Ops commands** (build / monitor / weekly): `skills/meta-ops/SKILL.md`.
