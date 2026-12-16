import math

import datetime as dt

from adbot import cpa
from adbot.monitor_cpl import (_mkey, BANNED_CREATIVE, CPA_MANUAL_HOLD, CPA_UNAVAILABLE, CPA_UNAVAILABLE_HOLD, INSUFFICIENT_SPEND, MANUAL_HOLD, NAME_RESCUED,
                               NO_RESULTS_YET, OVER_THRESHOLD, SOFT_REDUCE_PREFIX,
                               WITHIN_THRESHOLD, ZERO_RESULTS,
                               _label_dates, cpl_window, decide, evaluate_account, extract_results,
                               parse_metrics, result_action_type, run, soft_reduce_action,
                               _week_start_thursday)
from adbot.settings import ComplianceCfg, CpaCfg, KpiCfg, MetaCfg, Settings

KPI = KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80, pause_zero_lead_after_spend=True)


def test_insufficient_spend_is_skipped():
    should, reason, cpl = decide(50, 0, KPI)
    assert not should and reason == INSUFFICIENT_SPEND and cpl is None


def test_zero_results_after_min_spend_pauses():
    should, reason, cpl = decide(100, 0, KPI)
    assert should and reason == ZERO_RESULTS and cpl == math.inf


def test_zero_results_kept_when_disabled():
    kpi = KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80, pause_zero_lead_after_spend=False)
    should, reason, _ = decide(100, 0, kpi)
    assert not should and reason == NO_RESULTS_YET


def test_cpl_over_threshold_pauses():
    should, reason, cpl = decide(100, 1, KPI)
    assert should and reason == OVER_THRESHOLD and round(cpl) == 100


def test_cpl_within_threshold_keeps():
    should, reason, cpl = decide(100, 4, KPI)
    assert not should and reason == WITHIN_THRESHOLD and cpl == 25


def test_result_action_type_is_exact_offsite_pixel_event():
    assert result_action_type("COMPLETE_REGISTRATION") == "offsite_conversion.fb_pixel_complete_registration"
    assert result_action_type("LEAD") == "offsite_conversion.fb_pixel_lead"


def test_extract_results_counts_only_the_exact_bucket():
    # Meta reports the SAME conversion under several overlapping buckets; only the exact
    # offsite-pixel one is Ads Manager "Results". Summing the rest 5x-overcounts (the bug).
    rat = result_action_type("COMPLETE_REGISTRATION")
    actions = [
        {"action_type": "offsite_conversion.fb_pixel_complete_registration", "value": "2"},
        {"action_type": "complete_registration", "value": "2"},
        {"action_type": "omni_complete_registration", "value": "2"},
        {"action_type": "offsite_complete_registration_add_meta_leads", "value": "2"},
        {"action_type": "offsite_complete_registration_add_20_s_calls", "value": "2"},
        {"action_type": "onsite_conversion.post_net_like", "value": "4"},
    ]
    assert extract_results(actions, rat) == 2


def test_parse_metrics_reads_spend_and_results():
    rat = result_action_type("COMPLETE_REGISTRATION")
    insight = {"spend": "120.50", "actions": [{"action_type": rat, "value": "2"},
                                              {"action_type": "complete_registration", "value": "2"}]}
    spend, results = parse_metrics(insight, rat)
    assert spend == 120.5 and results == 2


def test_parse_metrics_handles_empty():
    assert parse_metrics(None, "offsite_conversion.fb_pixel_complete_registration") == (0.0, 0.0)


# ── evaluate_account: whole-account scope, ad-level decisions, registration-only guard ──
class _FakeGraph:
    def __init__(self, campaigns, ads_by_campaign, insights):
        self._campaigns, self._ads, self._insights = campaigns, ads_by_campaign, insights

    def list_campaigns(self, account_path):
        return self._campaigns

    def list_ads_under_campaign(self, campaign_id):
        return self._ads.get(campaign_id, [])

    def account_insights(self, account_path, *, level, fields, date_preset=None, time_range=None):
        # evaluate_account now pulls every ad's CPL in ONE account-level call (was a
        # get_ad_insight per ad — that tripped Meta's rate limit). Mirror that batched shape.
        return [{"ad_id": aid, **row} for aid, row in self._insights.items()]


def _ad(ad_id, status="ACTIVE", event="COMPLETE_REGISTRATION", created_time="2026-01-01"):
    return {"id": ad_id, "name": ad_id, "effective_status": status, "created_time": created_time,
            "adset": {"promoted_object": {"custom_event_type": event} if event else {}}}


def _reg_insight(spend, results):
    rat = result_action_type("COMPLETE_REGISTRATION")
    return {"spend": str(spend), "actions": [{"action_type": rat, "value": str(results)}]}


def test_evaluate_account_is_whole_account_ad_level_and_registration_only():
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True))
    campaigns = [
        {"id": "A", "name": "MTC - Watches", "effective_status": "ACTIVE"},
        {"id": "B", "name": "STOCKBLOOM | Y", "effective_status": "PAUSED"},  # whole campaign off
    ]
    ads = {
        "A": [
            _ad("over"),                          # spend 100 / 1 reg -> CPL 100 -> PAUSE
            _ad("within"),                        # spend 100 / 4 reg -> CPL 25 -> keep
            _ad("paused_ad", status="PAUSED"),    # not ACTIVE -> skipped
            _ad("purchase", event="PURCHASE"),    # wrong optimized event -> guard skips
            _ad("zero"),                          # spend 100 / 0 reg -> PAUSE (zero results)
        ],
        "B": [_ad("under_paused_campaign")],      # active ad but campaign paused -> skipped
    }
    insights = {"over": _reg_insight(100, 1), "within": _reg_insight(100, 4),
                "purchase": _reg_insight(100, 1), "zero": _reg_insight(100, 0),
                "under_paused_campaign": _reg_insight(100, 1)}

    decisions = evaluate_account(_FakeGraph(campaigns, ads, insights), settings)

    assert {d.name for d in decisions} == {"over", "within", "zero"}
    assert {d.name for d in decisions if d.should_pause} == {"over", "zero"}


def test_evaluate_account_hold_list_exempts_over_ceiling_ad():
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   cpl_hold=["街头突击"]))
    campaigns = [{"id": "A", "name": "MTC", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("Video 6：街头突击采访"), _ad("plain_over")]}
    insights = {"Video 6：街头突击采访": _reg_insight(300, 5),  # CPL 60 > 40, but held
                "plain_over": _reg_insight(100, 1)}            # CPL 100 -> still paused
    by_name = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}

    assert by_name["Video 6：街头突击采访"].should_pause is False
    assert by_name["Video 6：街头突击采访"].reason == MANUAL_HOLD
    assert by_name["plain_over"].should_pause is True


def test_week_to_date_cpl_window_from_thursday():
    # Jun 18 2026 is a Thursday; Jun 22 is the following Monday.
    assert _week_start_thursday(dt.date(2026, 6, 22)) == dt.date(2026, 6, 18)  # Mon -> prior Thu
    assert _week_start_thursday(dt.date(2026, 6, 18)) == dt.date(2026, 6, 18)  # Thu -> itself
    assert _week_start_thursday(dt.date(2026, 6, 24)) == dt.date(2026, 6, 18)  # Wed -> prior Thu
    s = Settings(kpi=KpiCfg(cpl_lookback="week_thu"))
    assert cpl_window(s, dt.date(2026, 6, 22)) == (None, {"since": "2026-06-18", "until": "2026-06-22"})
    assert cpl_window(Settings(kpi=KpiCfg(cpl_lookback="last_3d")), dt.date(2026, 6, 22)) == ("last_3d", None)


def test_evaluate_account_cpa_rescues_and_hard_stops():
    # CPA folded into the CPL decision (60-day window), via an injected context.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14,
                                   min_spend_myr=1000))
    campaigns = [{"id": "A", "name": "MTC - News", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("rescue_me"), _ad("kill_me")]}
    insights = {"rescue_me": _reg_insight(300, 3),   # CPL 100 > 40 -> CPL would pause
                "kill_me": _reg_insight(100, 4)}      # CPL 25 -> CPL keeps
    ck = cpa.norm("mtc - news")
    sold = {(ck, "", cpa.norm("rescue_me")): 10, (ck, "", cpa.norm("kill_me")): 2}
    spend60 = {"rescue_me": 7000.0, "kill_me": 4000.0}  # CPA 700 (rescue) / 2000 (hard stop)

    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    assert by_name["rescue_me"].should_pause is False
    assert by_name["rescue_me"].reason == cpa.CPL_RESCUED          # over-CPL but profitable
    assert by_name["kill_me"].should_pause is True
    assert by_name["kill_me"].reason == cpa.HARD_STOP              # CPA>1200, matured -> pause


def test_evaluate_account_name_fallback_rescues_renamed_campaign():
    # The 你敢吗 case (2026-08): the campaign was RENAMED in Ads Manager after sales were
    # recorded, so the strict (campaign, ad) join finds nothing. The ad-name-only fallback
    # must rescue the converting ad — and must never create a pause on its own.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14,
                                   min_spend_myr=1000))
    campaigns = [{"id": "A", "name": "RENAMED | NEW NAME", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("rescue_me"), _ad("still_over"), _ad("expensive_creative")]}
    insights = {"rescue_me": _reg_insight(300, 3),          # CPL 100 -> CPL would pause
                "still_over": _reg_insight(300, 3),         # CPL 100, no sales anywhere -> pause
                "expensive_creative": _reg_insight(300, 3)}  # name-match CPA over hard stop
    old_ck = cpa.norm("old campaign name")                  # sales carry the pre-rename UTM
    sold = {(old_ck, cpa.norm("rescue_me")): 3, (old_ck, cpa.norm("expensive_creative")): 1}
    sold_by_ad = {cpa.norm("rescue_me"): 3, cpa.norm("expensive_creative"): 1}
    spend60 = {"rescue_me": 900.0,             # 900/3 = CPA 300 <= 1200 -> name rescue
               "still_over": 500.0,
               "expensive_creative": 2000.0}   # 2000/1 = CPA 2000 > 1200 -> no rescue

    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings,
        cpa_ctx=(sold, sold_by_ad, spend60))}

    # owner 2026-10-25: name-only rescue retired — sales on another campaign's copy protect nothing
    assert by_name["rescue_me"].should_pause is True
    assert by_name["rescue_me"].reason == OVER_THRESHOLD
    assert by_name["still_over"].should_pause is True
    assert by_name["expensive_creative"].should_pause is True  # too-expensive name match: no rescue
    assert by_name["expensive_creative"].reason == OVER_THRESHOLD  # CPL verdict stands, no CPA pause


def test_creative_key_strips_edition_prefixes():
    # HOOK：/重拍： re-cuts must inherit the original creative's sales in the rescue index
    assert cpa.creative_key("HOOK：Video 12：炒过那么多") == cpa.norm("Video 12：炒过那么多")
    assert cpa.creative_key("重拍：Video 5：盖电脑，喂！") == cpa.norm("Video 5：盖电脑，喂！")
    assert cpa.creative_key("🌟 HOOK：重拍：x") == cpa.norm("x")   # stacked prefixes + star
    assert cpa.creative_key("拼接：Video 1：用我的方法") == cpa.norm("Video 1：用我的方法")
    assert cpa.creative_key("video 8：做么你") == cpa.norm("video 8：做么你")  # no-op otherwise


def test_name_fallback_rescues_prefixed_recut(monkeypatch):
    # Live ad «HOOK：rescue_me» in a new campaign; sheet sales sit under «rescue_me»
    # with an old campaign UTM. The prefix-proof rescue must still block the pause.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14,
                                   min_spend_myr=1000))
    campaigns = [{"id": "A", "name": "NEW HOOK CAMP", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("HOOK：rescue_me")]}
    insights = {"HOOK：rescue_me": _reg_insight(300, 3)}     # CPL 100 -> would pause
    sold_by_ad = {cpa.creative_key("rescue_me"): 2}
    spend60 = {"HOOK：rescue_me": 800.0}                     # 800/2 = CPA 400 <= 1200

    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=({}, sold_by_ad, spend60))}

    assert by_name["HOOK：rescue_me"].should_pause is True     # no cross-copy rescue (owner 10/25)


# ── TEMPORARY soft-reduce (owner 2026-09-10「先降 30%，再犯才关」) ──────────────────────────
# 2026-09-10 is a Thursday (the week start); 9/11 Fri, 9/12 Sat, 9/9 the Wednesday before.

def test_soft_reduce_first_breach_cuts_30pct():
    assert soft_reduce_action([], dt.date(2026, 9, 11), 200.0, 0.30, 30.0) == ("reduce", 140.0)


def test_soft_reduce_same_day_grace_then_later_day_pause():
    thu = dt.date(2026, 9, 10)
    assert soft_reduce_action([thu], thu, 140.0, 0.30, 30.0) == ("skip", None)
    assert soft_reduce_action([thu], dt.date(2026, 9, 12), 140.0, 0.30, 30.0) == ("pause", None)


def test_soft_reduce_last_weeks_cut_does_not_count_as_a_strike():
    # cut last Wednesday; the new Thu-week starts fresh -> reduce again, not pause
    assert soft_reduce_action([dt.date(2026, 9, 9)], dt.date(2026, 9, 11),
                              100.0, 0.30, 30.0) == ("reduce", 70.0)


def test_soft_reduce_at_floor_or_invisible_budget_escalates_to_pause():
    assert soft_reduce_action([], dt.date(2026, 9, 11), 30.0, 0.30, 30.0) == ("pause", None)
    assert soft_reduce_action([], dt.date(2026, 9, 11), 0.0, 0.30, 30.0) == ("pause", None)


def test_label_dates_parses_only_our_prefix():
    labels = [{"name": f"{SOFT_REDUCE_PREFIX}2026-09-10"}, {"name": "ADBOT_WEEKLY_OFF"},
              {"name": f"{SOFT_REDUCE_PREFIX}garbage"}, {"id": "no-name"}]
    assert _label_dates(labels, SOFT_REDUCE_PREFIX) == [dt.date(2026, 9, 10)]


class _FakeGraphSoft(_FakeGraph):
    """_FakeGraph plus the write/label surface run() touches in soft-reduce mode."""

    def __init__(self, campaigns, ads_by_campaign, insights, entity_labels=None, bare_list=False):
        super().__init__(campaigns, ads_by_campaign, insights)
        self.entity_labels = entity_labels or {}
        self.bare_list = bare_list
        self.budget_posts, self.paused, self.labels_set = [], [], []
        self.created_label = None

    def get_object(self, object_id, fields):
        assert fields == "adlabels"
        labels = self.entity_labels.get(object_id, [])
        return {"adlabels": labels if self.bare_list else {"data": labels}}

    def get_or_create_label(self, account_path, name):
        self.created_label = name
        return "LBL_NEW"

    def set_ad_labels(self, entity_id, label_ids):
        self.labels_set.append((entity_id, tuple(label_ids)))

    def update_daily_budget(self, entity_id, budget_cents):
        self.budget_posts.append((entity_id, budget_cents))

    def update_status(self, entity_id, status):
        assert status == "PAUSED"
        self.paused.append(entity_id)


def _soft_ad(ad_id, adset_id, adset_budget_myr):
    return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE",
            "created_time": "2026-01-01", "adset_id": adset_id,
            "adset": {"promoted_object": {"custom_event_type": "COMPLETE_REGISTRATION"},
                      "daily_budget": str(int(adset_budget_myr * 100))}}


def test_run_soft_reduce_cuts_carrier_once_spares_ads_keeps_zero_pause_hard(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    today = (dt.datetime.utcnow() + dt.timedelta(hours=8)).date()  # matches run()'s MYT clock
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   cpl_soft_reduce=True))
    campaigns = [{"id": "C", "name": "STOCKBLOOM | X", "effective_status": "ACTIVE"}]
    ads = {"C": [_soft_ad("over_a", "AS1", 200), _soft_ad("over_b", "AS1", 200),  # shared carrier
                 _soft_ad("zero", "AS2", 100),
                 _soft_ad("graced", "AS3", 140)]}
    insights = {"over_a": _reg_insight(100, 1), "over_b": _reg_insight(90, 1),
                "zero": _reg_insight(100, 0), "graced": _reg_insight(200, 2)}
    labels = {"AS3": [{"id": "L3", "name": f"{SOFT_REDUCE_PREFIX}{today}"}]}  # cut earlier today
    graph = _FakeGraphSoft(campaigns, ads, insights, labels)

    out = run(graph, settings)

    assert graph.budget_posts == [("AS1", 14000)]        # ONE −30% cut for the shared carrier
    assert graph.created_label == f"{SOFT_REDUCE_PREFIX}{today}"
    assert ("AS1", ("LBL_NEW",)) in graph.labels_set     # the date label is the cross-run state
    assert graph.paused == ["zero"]                      # zero-results still pauses immediately
    assert out["reduced"] == 1 and out["paused"] == 1    # graced ad: no cut, no pause


def test_run_soft_reduce_reads_bare_list_adlabels(monkeypatch):
    # Live Graph returns campaign.adlabels as a bare list — must still reduce, not fall back to pause.
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   cpl_soft_reduce=True))
    campaigns = [{"id": "C", "name": "STOCKBLOOM | X", "effective_status": "ACTIVE"}]
    ads = {"C": [_soft_ad("over", "AS1", 200)]}
    graph = _FakeGraphSoft(campaigns, ads, {"over": _reg_insight(100, 1)},
                           {"AS1": [{"id": "L0", "name": "ADBOT_WEEKLY_OFF"}]}, bare_list=True)

    out = run(graph, settings)

    assert graph.budget_posts == [("AS1", 14000)] and graph.paused == []
    assert ("AS1", ("L0", "LBL_NEW")) in graph.labels_set
    assert out["reduced"] == 1 and out["paused"] == 0


def test_run_soft_reduce_spares_carrier_whose_total_cpl_is_under_line(monkeypatch):
    # One over-line ad inside a carrier that is under the line overall: pause that ad, keep the budget.
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   cpl_soft_reduce=True))
    campaigns = [{"id": "C", "name": "STOCKBLOOM | X", "effective_status": "ACTIVE"}]
    ads = {"C": [_soft_ad("bad", "AS1", 200), _soft_ad("good", "AS1", 200)]}
    insights = {"bad": _reg_insight(100, 1), "good": _reg_insight(100, 9)}     # carrier CPL 20
    graph = _FakeGraphSoft(campaigns, ads, insights)

    out = run(graph, settings)

    assert graph.budget_posts == [] and graph.paused == ["bad"]
    assert out["reduced"] == 0 and out["paused"] == 1


def test_hold_ad_until_exempts_that_ad_through_the_date(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    today = (dt.datetime.utcnow() + dt.timedelta(hours=8)).date()
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   hold_ad_until={"held": today.isoformat(),
                                                  "expired": (today - dt.timedelta(days=1)).isoformat()}))
    campaigns = [{"id": "C", "name": "STOCKBLOOM | X", "effective_status": "ACTIVE"}]
    ads = {"C": [_soft_ad("held", "AS1", 200), _soft_ad("expired", "AS2", 200)]}
    graph = _FakeGraphSoft(campaigns, ads, {"held": _reg_insight(100, 0), "expired": _reg_insight(100, 0)})

    run(graph, settings)

    assert graph.paused == ["expired"]


def test_strict_rescue_needs_same_campaign_adset_and_ad():
    # owner 2026-10-25: only the exact (campaign, ad set, ad) that sold is protected.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000))
    campaigns = [{"id": "A", "name": "CAMP", "effective_status": "ACTIVE"}]
    sold_ad = _ad("winner"); sold_ad["adset"]["name"] = "Set A"
    copy_ad = _ad("winner_copy"); copy_ad["name"] = "winner"; copy_ad["adset"]["name"] = "Set B"
    ads = {"A": [sold_ad, copy_ad]}
    insights = {"winner": _reg_insight(300, 3), "winner_copy": _reg_insight(300, 3)}   # both CPL 100 > 40
    ck = cpa.norm("camp")
    sold = {(ck, cpa.norm("set a"), cpa.norm("winner")): 2}
    spend60 = {"winner": 800.0, "winner_copy": 800.0}

    ds = evaluate_account(_FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, {}, spend60))
    by_id = {d.ad_id: d for d in ds}

    assert by_id["winner"].should_pause is False and by_id["winner"].reason == cpa.CPL_RESCUED
    assert by_id["winner_copy"].should_pause is True          # same creative, other ad set: not protected


def test_rolling_7d_window_has_no_thursday_reset():
    s = Settings(kpi=KpiCfg(cpl_lookback="rolling_7d"))
    assert cpl_window(s, dt.date(2026, 10, 25)) == (None, {"since": "2026-10-19", "until": "2026-10-25"})


def test_run_soft_reduce_disabled_keeps_classic_pause(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True))
    campaigns = [{"id": "C", "name": "STOCKBLOOM | X", "effective_status": "ACTIVE"}]
    ads = {"C": [_soft_ad("over", "AS1", 200)]}
    graph = _FakeGraphSoft(campaigns, ads, {"over": _reg_insight(100, 1)})

    out = run(graph, settings)

    assert graph.paused == ["over"] and graph.budget_posts == []
    assert out["paused"] == 1 and out["reduced"] == 0


def test_cpa_hold_exempts_named_ad_from_hard_stop_only():
    # owner 2026-09-21「开回 V8」: a cpa.hold substring keeps a reopened ad alive even though
    # its 60d CPA sits over the hard stop; an un-held sibling still hard-stops, and the hold
    # does NOT bypass CPL rules (that stays cpl_hold's job).
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14,
                                   min_spend_myr=1000, hold=["做么你 trading 不用看盘"]))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | DAY TRADING | 0905",
                  "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("video 8：做么你 trading 不用看盘的？"), _ad("kill_me")]}
    insights = {"video 8：做么你 trading 不用看盘的？": _reg_insight(100, 3),  # CPL 33 fine
                "kill_me": _reg_insight(100, 4)}                               # CPL 25 fine
    ck = cpa.norm("stockbloom | day trading | 0905")
    sold = {(ck, "", cpa.norm("video 8：做么你 trading 不用看盘的？")): 1,
            (ck, "", cpa.norm("kill_me")): 1}
    spend60 = {"video 8：做么你 trading 不用看盘的？": 1900.0,  # CPA 1900 > 1200, held
               "kill_me": 1900.0}                               # CPA 1900 > 1200, no hold
    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    held = by_name["video 8：做么你 trading 不用看盘的？"]
    assert held.should_pause is False and held.reason == CPA_MANUAL_HOLD
    assert by_name["kill_me"].should_pause is True
    assert by_name["kill_me"].reason == cpa.HARD_STOP


def test_cpa_hold_ad_until_exempts_only_that_ad_id_until_the_date():
    # owner 2026-11-20「保护这两支到周三」: an ID-based, dated CPA hard-stop exemption. A same-name copy
    # (different ad id) still hard-stops, and an expired date no longer protects.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000,
                                   hold_ad_until={"held": "2099-12-31", "expired": "2000-01-01"}))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | BROAD MY | 1017", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("held"), _ad("copy"), _ad("expired")]}
    insights = {n: _reg_insight(100, 4) for n in ("held", "copy", "expired")}   # CPL 25 fine
    ck = cpa.norm("stockbloom | broad my | 1017")
    sold = {(ck, "", cpa.norm(n)): 1 for n in ("held", "copy", "expired")}
    spend60 = {n: 2500.0 for n in ("held", "copy", "expired")}                 # CPA 2500 > 1200
    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    assert by_name["held"].should_pause is False and by_name["held"].reason == CPA_MANUAL_HOLD
    assert by_name["copy"].should_pause is True and by_name["copy"].reason == cpa.HARD_STOP
    assert by_name["expired"].should_pause is True and by_name["expired"].reason == cpa.HARD_STOP


def test_cpa_hold_still_lets_cpl_rules_close_the_ad():
    # owner 2026-11-20: protected ads are「CPL 规则照常判」. The CPA hold only lifts the hard stop —
    # a held ad over the CPL line, or at 0 registrations past the spend floor, is still paused.
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, zero_lead_spend_myr=60,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000,
                                   hold_ad_until={"fine": "2099-12-31", "over": "2099-12-31", "zero": "2099-12-31",
                                                  "young": "2099-12-31"},
                                   hold=["named over"]))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | BROAD MY | 1017", "effective_status": "ACTIVE"}]
    names = ("fine", "over", "zero", "young", "named over")
    ads = {"A": [_ad(n) for n in names]}
    insights = {"fine": _reg_insight(100, 4),        # CPL 25 → keep (held)
                "over": _reg_insight(200, 2),        # CPL 100 > 60 → CPL closes it
                "zero": _reg_insight(70, 0),         # 0 报名 past RM60 → CPL closes it
                "young": _reg_insight(30, 0),        # under the RM60 floor → keep
                "named over": _reg_insight(200, 2)}  # name-based cpa.hold, CPL 100 → CPL closes it
    ck = cpa.norm("stockbloom | broad my | 1017")
    sold = {(ck, "", cpa.norm(n)): 1 for n in names}
    spend60 = {n: 2500.0 for n in names}            # CPA 2500 > 1200 → hard stop without the hold
    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    assert by_name["fine"].should_pause is False and by_name["fine"].reason == CPA_MANUAL_HOLD
    assert by_name["young"].should_pause is False and by_name["young"].reason == CPA_MANUAL_HOLD
    assert by_name["over"].should_pause is True and by_name["over"].reason == _OVER
    assert by_name["zero"].should_pause is True and by_name["zero"].reason == _ZERO
    assert by_name["named over"].should_pause is True and by_name["named over"].reason == _OVER


def test_banned_creative_overrides_every_rescue_and_hold():
    # ⛔ owner 2026-09-23, after the 2nd account ban: a creative Meta has ever rejected
    # never runs again. The ban must beat the CPL hold, the CPA rescue AND cpa.hold —
    # it is evaluated last precisely so nothing can save it.
    settings = Settings(
        meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80, cpl_lookback="last_3d",
                   pause_zero_lead_after_spend=True, cpl_hold=["freestyle 1"]),
        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000,
                   hold=["freestyle 1"]),
        compliance=ComplianceCfg(banned_creatives=["freestyle 1", "trading 早就不是这样了"]))
    campaigns = [{"id": "A", "name": "[SG] STOCKBLOOM | BROAD", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("🌟 freestyle 1"),                              # banned, and cpl+cpa held
                 _ad("拼接：Video 5：Trading 早就不是这样了！"),        # banned, great CPL
                 _ad("HOOK：Video 12：不选 forex 不选黄金")]}          # clean winner -> untouched
    insights = {"🌟 freestyle 1": _reg_insight(100, 4),               # CPL 25 — would keep
                "拼接：Video 5：Trading 早就不是这样了！": _reg_insight(100, 5),  # CPL 20 — would keep
                "HOOK：Video 12：不选 forex 不选黄金": _reg_insight(100, 4)}
    ck = cpa.norm("[sg] stockbloom | broad")
    sold = {(ck, "", cpa.norm("🌟 freestyle 1")): 5}                      # real sales, CPA 200 — rescued normally
    spend60 = {"🌟 freestyle 1": 1000.0}

    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    assert by_name["🌟 freestyle 1"].should_pause is True
    assert by_name["🌟 freestyle 1"].reason == BANNED_CREATIVE
    assert by_name["拼接：Video 5：Trading 早就不是这样了！"].should_pause is True
    assert by_name["拼接：Video 5：Trading 早就不是这样了！"].reason == BANNED_CREATIVE
    assert by_name["HOOK：Video 12：不选 forex 不选黄金"].should_pause is False


def test_cpl_paused_until_suspends_cpl_but_not_ban_or_cpa_hard_stop():
    # owner 2026-10-08「停到周五」: SG restarted after 14 dark days with every carrier on RM50;
    # day-1 learning CPL must trigger neither the soft-reduce nor the 0-reg pause. The ban
    # list and the CPA hard-stop keep working through the window, and it self-expires.
    import datetime as _dt
    from adbot import cpa as _cpa
    from adbot.monitor_cpl import CPL_SUSPENDED as _SUSP, OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import ComplianceCfg as _Comp
    today = (_dt.datetime.utcnow() + _dt.timedelta(hours=8)).date()
    settings = Settings(
        meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
        kpi=KpiCfg(cpl_threshold_myr=95, cpl_min_spend_myr=142, cpl_lookback="last_3d",
                   pause_zero_lead_after_spend=True, cpl_paused_until=today.isoformat()),
        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000),
        compliance=_Comp(banned_creatives=["freestyle 1"]))
    campaigns = [{"id": "A", "name": "[SG] STOCKBLOOM | BROAD", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("over cpl"), _ad("zero reg"), _ad("🚫 freestyle 1"), _ad("cpa dead")]}
    insights = {"over cpl": _reg_insight(300, 1),        # CPL 300 — would soft-reduce / pause
                "zero reg": _reg_insight(200, 0),        # 0 reg past RM142 — would pause
                "🚫 freestyle 1": _reg_insight(100, 5),  # great CPL, banned
                "cpa dead": _reg_insight(100, 5)}        # great CPL, CPA 1500 with a real sale
    ck = _cpa.norm("[sg] stockbloom | broad")
    sold = {(ck, "", _cpa.norm("cpa dead")): 1}
    spend60 = {"cpa dead": 1500.0}

    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}
    assert by_name["over cpl"].should_pause is False and by_name["over cpl"].reason == _SUSP
    assert by_name["zero reg"].should_pause is False and by_name["zero reg"].reason == _SUSP
    assert by_name["🚫 freestyle 1"].should_pause is True
    assert by_name["🚫 freestyle 1"].reason == BANNED_CREATIVE
    assert by_name["cpa dead"].should_pause is True and by_name["cpa dead"].reason == _cpa.HARD_STOP

    # the window expired yesterday -> normal CPL judgment is back
    settings.kpi.cpl_paused_until = (today - _dt.timedelta(days=1)).isoformat()
    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}
    assert by_name["over cpl"].should_pause is True and by_name["over cpl"].reason == _OVER
    assert by_name["zero reg"].should_pause is True and by_name["zero reg"].reason == _ZERO


def test_custom_conversion_ads_are_judged_on_their_own_results():
    # owner 2026-10-16: Webinarkit ad sets optimize a custom conversion (custom_event_type OTHER).
    # Listed ids are judged on offsite_conversion.custom.<id>; unlisted custom conversions stay out.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION", custom_conversions=["111"]),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True))
    campaigns = [{"id": "A", "name": "(Webinarkit) STOCKBLOOM | X", "effective_status": "ACTIVE"}]

    def cc_ad(ad_id, cc):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-01-01",
                "adset": {"promoted_object": {"custom_event_type": "OTHER", "custom_conversion_id": cc}}}

    ads = {"A": [cc_ad("good", "111"), cc_ad("zero", "111"), cc_ad("other cc", "999")]}
    insights = {"good": {"spend": "100", "actions": [{"action_type": "offsite_conversion.custom.111", "value": "4"}]},
                "zero": {"spend": "100", "actions": [{"action_type": "offsite_conversion.fb_pixel_complete_registration", "value": "4"}]},
                "other cc": {"spend": "100", "actions": []}}
    by_name = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by_name) == {"good", "zero"}
    assert by_name["good"].should_pause is False          # CPL 25 on its custom conversion
    assert by_name["zero"].should_pause is True           # 0 custom-conversion results past RM60


def test_zero_reg_rm80_rule_runs_during_cpl_pause():
    # owner 2026-10-18「今天开始，花满 RM80 还 0 报名就关」 while the over-line rules wait for 10/21.
    import datetime as _dt
    from adbot.monitor_cpl import CPL_SUSPENDED as _SUSP, ZERO_RESULTS as _ZERO, INSUFFICIENT_SPEND as _INS
    today = (_dt.datetime.utcnow() + _dt.timedelta(hours=8)).date()
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=95, cpl_min_spend_myr=142, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, cpl_paused_until=today.isoformat(),
                                   zero_lead_spend_myr=80, zero_lead_during_pause=True))
    campaigns = [{"id": "A", "name": "X", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("zero 84"), _ad("zero 70"), _ad("over line")]}
    insights = {"zero 84": _reg_insight(84, 0), "zero 70": _reg_insight(70, 0), "over line": _reg_insight(300, 1)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert by["zero 84"].should_pause is True and by["zero 84"].reason == _ZERO
    assert by["zero 70"].should_pause is False and by["zero 70"].reason == _INS
    assert by["over line"].should_pause is False and by["over line"].reason == _SUSP


class _FakeGraphLife(_FakeGraph):
    """Week-window insights vs since-launch insights (a time_range starting at veteran_since)."""

    def __init__(self, campaigns, ads_by_campaign, week, life):
        super().__init__(campaigns, ads_by_campaign, week)
        self._life = life

    def account_insights(self, account_path, *, level, fields, date_preset=None, time_range=None):
        if time_range and time_range.get("since") == "2026-10-16":
            return [{"ad_id": aid, **row} for aid, row in self._life.items()]
        return super().account_insights(account_path, level=level, fields=fields,
                                        date_preset=date_preset, time_range=time_range)


def test_veteran_gets_higher_spend_floor_others_unchanged():
    # owner 2026-11-06「1」: since-launch ≥10 regs at CPL ≤40 → judged only after RM150 this week.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, zero_lead_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   veteran_min_regs=10, veteran_max_cpl_myr=40,
                                   veteran_min_spend_myr=150, veteran_since="2026-10-16"))
    campaigns = [{"id": "A", "name": "CAMP", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("vet_zero"), _ad("vet_cpl"), _ad("vet_over_floor"), _ad("rookie_zero"), _ad("weak_history")]}
    week = {"vet_zero": _reg_insight(81, 0), "vet_cpl": _reg_insight(120, 1), "vet_over_floor": _reg_insight(160, 0),
            "rookie_zero": _reg_insight(81, 0), "weak_history": _reg_insight(81, 0)}
    life = {"vet_zero": _reg_insight(786, 28), "vet_cpl": _reg_insight(354, 17), "vet_over_floor": _reg_insight(786, 28),
            "rookie_zero": _reg_insight(156, 7), "weak_history": _reg_insight(585, 12)}   # 7 regs / CPL 49: not veterans

    by = {d.ad_id: d for d in evaluate_account(_FakeGraphLife(campaigns, ads, week, life), settings)}

    assert not by["vet_zero"].should_pause and by["vet_zero"].reason == "veteran_wait"
    assert not by["vet_cpl"].should_pause and by["vet_cpl"].reason == "veteran_wait"
    assert by["vet_over_floor"].should_pause                       # past RM150 with 0 regs: judged as usual
    assert by["rookie_zero"].should_pause and by["weak_history"].should_pause


def test_campaign_override_new_video_rm50_rules():
    # owner 2026-11-10 approve: NEW VIDEO campaigns — 0 reg at RM50 → pause; CPL > RM50 after RM50 → pause.
    from adbot.settings import CampaignKpiOverride
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=95, cpl_min_spend_myr=80, zero_lead_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   campaign_overrides=[CampaignKpiOverride(match="NEW VIDEO", cpl_threshold_myr=50,
                                                                           cpl_min_spend_myr=50, zero_lead_spend_myr=50)]))
    campaigns = [{"id": "N", "name": "(Webinarkit) STOCKBLOOM | NEW VIDEO · News | 1-5-1 | 1110", "effective_status": "ACTIVE"},
                 {"id": "O", "name": "(Webinarkit) [SG] STOCKBLOOM | BROAD SG | 1-1-5 | 1030", "effective_status": "ACTIVE"}]
    ads = {"N": [_ad("nv_zero"), _ad("nv_cpl"), _ad("nv_ok"), _ad("nv_young")], "O": [_ad("old_zero"), _ad("old_cpl")]}
    ins = {"nv_zero": _reg_insight(51, 0), "nv_cpl": _reg_insight(102, 2), "nv_ok": _reg_insight(100, 2),
           "nv_young": _reg_insight(49, 0), "old_zero": _reg_insight(51, 0), "old_cpl": _reg_insight(102, 2)}

    by = {d.ad_id: d for d in evaluate_account(_FakeGraph(campaigns, ads, ins), settings)}

    assert by["nv_zero"].should_pause                       # RM51 / 0 in a NEW VIDEO campaign
    assert by["nv_cpl"].should_pause                        # CPL 51 > 50
    assert not by["nv_ok"].should_pause                     # CPL 50 = line
    assert not by["nv_young"].should_pause                  # RM49 / 0: below the RM50 floor
    assert not by["old_zero"].should_pause and not by["old_cpl"].should_pause   # other campaigns: account rules


def test_cpa_join_ignores_campaign_structure_segment():
    # owner 2026-11-12「改吧」: BUSINESS OWNER was renamed «| 1-1-4 |» → «| 1-1-5 |»; its sale is stamped with the old
    # UTM. The same position (campaign · ad set · ad) must still be rescued; another campaign must not be.
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, zero_lead_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000))
    ad = lambda aid, name, aset: {"id": aid, "name": name, "effective_status": "ACTIVE", "created_time": "2026-10-17",
                                  "adset": {"name": aset, "promoted_object": {"custom_event_type": "COMPLETE_REGISTRATION"}}}
    campaigns = [{"id": "BO", "name": "(Webinarkit) STOCKBLOOM | BUSINESS OWNER | 1-1-5 | 1017", "effective_status": "ACTIVE"},
                 {"id": "BR", "name": "(Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017", "effective_status": "ACTIVE"}]
    ads = {"BO": [ad("bo_old", "Video：年纪大的人做不了交易？", "Business Owner | MY 28+")],
           "BR": [ad("br_old", "Video：年纪大的人做不了交易？", "Broad | MY 28+")]}
    insights = {"bo_old": _reg_insight(150, 2), "br_old": _reg_insight(150, 2)}      # CPL 75 > 60 → CPL says pause
    sale_key = (_mkey("(Webinarkit) STOCKBLOOM | BUSINESS OWNER | 1-1-4 | 1017"), _mkey("Business Owner | MY 28+"),
                cpa.norm("Video：年纪大的人做不了交易？"))
    sold = {sale_key: 1}
    spend60 = {"bo_old": 1135.0, "br_old": 1135.0}

    by = {d.ad_id: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, {}, spend60))}

    assert not by["bo_old"].should_pause and by["bo_old"].cpa_sales == 1          # 1-1-4 sale protects the 1-1-5 position
    assert by["br_old"].should_pause and by["br_old"].cpa_sales == 0               # other campaign: no protection
    assert _mkey("(Webinarkit) [SG] STOCKBLOOM | BROAD SG | 1-1-5 | 1030") != _mkey("(Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017")


def test_cpa_unavailable_holds_cpl_pauses_but_not_bans():
    # owner 2026-11-17「修」: when the sales sheet / 60-day spend can't be read (a Meta 400 on
    # 11/16 paused an ad that had a sale), the run makes no CPL / 0-reg pauses; bans still apply.
    settings = Settings(
        meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
        kpi=KpiCfg(cpl_threshold_myr=80, cpl_min_spend_myr=80, cpl_lookback="last_3d",
                   pause_zero_lead_after_spend=True),
        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000),
        compliance=ComplianceCfg(banned_creatives=["trading 早就不是这样了"]))
    campaigns = [{"id": "A", "name": "[SG] STOCKBLOOM | BROAD SG", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("Video：用我的方法"),                      # CPL 98 — over the line
                 _ad("Video：零报名"),                         # RM100 / 0 — zero-reg floor
                 _ad("拼接：Video 5：Trading 早就不是这样了！"),  # banned
                 _ad("Video：我跟你讲！")]}                     # within the line
    insights = {"Video：用我的方法": _reg_insight(591, 6),
                "Video：零报名": _reg_insight(100, 0),
                "拼接：Video 5：Trading 早就不是这样了！": _reg_insight(100, 5),
                "Video：我跟你讲！": _reg_insight(120, 3)}

    by = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=CPA_UNAVAILABLE)}

    assert by["Video：用我的方法"].should_pause is False
    assert by["Video：用我的方法"].reason == CPA_UNAVAILABLE_HOLD
    assert by["Video：零报名"].should_pause is False
    assert by["Video：零报名"].reason == CPA_UNAVAILABLE_HOLD
    assert by["拼接：Video 5：Trading 早就不是这样了！"].should_pause is True
    assert by["拼接：Video 5：Trading 早就不是这样了！"].reason == BANNED_CREATIVE
    assert by["Video：我跟你讲！"].should_pause is False

    # A genuine "no sales" context (empty dicts) still pauses on CPL as before.
    by2 = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=({}, {}, {}))}
    assert by2["Video：用我的方法"].should_pause is True
    assert by2["Video：用我的方法"].reason == OVER_THRESHOLD


def test_register_utm_sale_rescues_the_position_it_was_registered_from():
    # owner 2026-11-19「开回 + 修 monitor」: SG BROAD SG 年纪大 was paused on CPL 80.21 although its buyer had
    # registered through it — the Paid row's own UTM pointed elsewhere. The Register-UTM join credits that
    # position; the same creative in another ad set stays unprotected; one sale is never counted twice.
    from adbot.monitor_cpl import position_sales
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000))
    campaigns = [{"id": "A", "name": "(Webinarkit) [SG] STOCKBLOOM | BROAD SG | 1-1-5 | 1030", "effective_status": "ACTIVE"}]
    sold_ad = _ad("laonian"); sold_ad["name"] = "Video：年纪大的人做不了交易？"; sold_ad["adset"]["name"] = "Broad | SG 28+"
    copy_ad = _ad("laonian_copy"); copy_ad["name"] = "Video：年纪大的人做不了交易？"; copy_ad["adset"]["name"] = "Golf | SG 28+"
    ads = {"A": [sold_ad, copy_ad]}
    insights = {"laonian": _reg_insight(300, 3), "laonian_copy": _reg_insight(300, 3)}   # both CPL 100 > 40
    ck = _mkey(campaigns[0]["name"])
    buyers = {"exact": {(ck, _mkey("Broad | SG 28+"), cpa.norm("Video：年纪大的人做不了交易？")): {7}},
              "robust": {(ck, _mkey("Broad | SG 28+"), cpa.norm("Video：年纪大的人做不了交易？")): {7}}}  # same Paid row
    spend60 = {"laonian": 685.0, "laonian_copy": 685.0}

    assert position_sales(buyers, {}, ck, "Broad | SG 28+", sold_ad["name"]) == 1          # union, not 2
    ds = evaluate_account(_FakeGraph(campaigns, ads, insights), settings, cpa_ctx=({}, {}, spend60, buyers))
    by_id = {d.ad_id: d for d in ds}
    assert by_id["laonian"].should_pause is False and by_id["laonian"].reason == cpa.CPL_RESCUED
    assert by_id["laonian_copy"].should_pause is True


def test_register_utm_only_sale_counts_strictly_and_legacy_context_unchanged():
    # owner 2026-11-19「一定要看完 campaign、ad set、ad」: all three must match; a merely similar ad name does not count.
    from adbot.monitor_cpl import position_sales
    ck = _mkey("CAMP | 1-1-5 | 1017")
    buyers = {"exact": {}, "robust": {(ck, _mkey("Set A"), cpa.norm("freestyle: korea")): {1, 2}}}
    assert position_sales(buyers, {}, ck, "Set A", "🚫 Freestyle:  korea") == 2          # only marks / case / spacing
    assert position_sales(buyers, {}, ck, "Set A", "Video：freestyle korea") == 0       # different ad name
    assert position_sales(buyers, {}, ck, "Set B", "freestyle: korea") == 0             # different ad set
    assert position_sales(buyers, {}, _mkey("OTHER | 1-1-5 | 1017"), "Set A", "freestyle: korea") == 0   # other campaign
    assert position_sales(None, {(ck, _mkey("Set A"), cpa.norm("x")): 3}, ck, "Set A", "x") == 3


# ── owner 2026-11-19: RM6,000 cycle spend cap + bot registrations removed ──
class _FakeGraphCap(_FakeGraphSoft):
    def __init__(self, campaigns, ads_by_campaign, insights, acct_spend):
        super().__init__(campaigns, ads_by_campaign, insights)
        self.acct_spend = acct_spend

    def account_insights(self, account_path, *, level, fields, date_preset=None, time_range=None):
        if level == "account":
            return [{"spend": str(self.acct_spend[account_path])}]
        return super().account_insights(account_path, level=level, fields=fields,
                                        date_preset=date_preset, time_range=time_range)


def _cap_settings(cap=6000.0, start=None, end=None):
    from adbot.settings import SpendCapCfg
    now = dt.datetime.utcnow() + dt.timedelta(hours=8)
    return Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION", ad_account_id="act_1"),
                    kpi=KpiCfg(cpl_threshold_myr=40, cpl_min_spend_myr=80, cpl_lookback="last_3d",
                               pause_zero_lead_after_spend=True),
                    spend_cap=SpendCapCfg(cap_myr=cap, buffer_myr=50,
                                          start=start or (now.date() - dt.timedelta(days=1)).isoformat(),
                                          end=end or (now + dt.timedelta(days=2)).strftime("%Y-%m-%d %H:%M"),
                                          accounts=["act_1", "act_2"]))


def test_spend_cap_pauses_every_active_campaign_once_both_accounts_reach_the_line(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    campaigns = [{"id": "C1", "name": "(Webinarkit) A", "effective_status": "ACTIVE"},
                 {"id": "C2", "name": "(Webinarkit) B", "effective_status": "PAUSED"},
                 {"id": "C3", "name": "(Webinarkit) C", "effective_status": "ACTIVE"}]
    graph = _FakeGraphCap(campaigns, {"C1": [_soft_ad("ok", "AS1", 50)]}, {"ok": _reg_insight(10, 1)},
                          {"act_1": 4000.0, "act_2": 1960.0})                  # 5,960 ≥ 6,000 − 50
    out = run(graph, _cap_settings())
    assert out["spend_cap"] and graph.paused == ["C1", "C3"]                  # campaign layer, active ones only


def test_spend_cap_below_line_judges_normally_and_dry_run_writes_nothing(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    campaigns = [{"id": "C1", "name": "(Webinarkit) A", "effective_status": "ACTIVE"}]
    ads = {"C1": [_soft_ad("ok", "AS1", 50)]}
    graph = _FakeGraphCap(campaigns, ads, {"ok": _reg_insight(10, 1)}, {"act_1": 4000.0, "act_2": 1900.0})  # 5,900
    out = run(graph, _cap_settings())
    assert "spend_cap" not in out and graph.paused == []
    graph = _FakeGraphCap(campaigns, ads, {"ok": _reg_insight(10, 1)}, {"act_1": 6000.0, "act_2": 0.0})
    out = run(graph, _cap_settings(), dry_run=True)
    assert out["spend_cap"] and graph.paused == []


def test_spend_cap_does_nothing_after_the_window_ends(monkeypatch):
    monkeypatch.setattr("adbot.monitor_cpl.state.append_pause_log", lambda *a, **k: None)
    now = dt.datetime.utcnow() + dt.timedelta(hours=8)
    campaigns = [{"id": "C1", "name": "(Webinarkit) A", "effective_status": "ACTIVE"}]
    graph = _FakeGraphCap(campaigns, {"C1": [_soft_ad("ok", "AS1", 50)]}, {"ok": _reg_insight(10, 1)},
                          {"act_1": 9000.0, "act_2": 0.0})
    out = run(graph, _cap_settings(end=(now - dt.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")))
    assert "spend_cap" not in out and graph.paused == []


def test_bot_registrations_come_off_the_ad_count_and_the_veteran_test():
    today = (dt.datetime.utcnow() + dt.timedelta(hours=8)).date()
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, cpl_lookback="week_thu",
                                   pause_zero_lead_after_spend=True, exclude_bots=True,
                                   veteran_min_regs=10, veteran_max_cpl_myr=40, veteran_min_spend_myr=150,
                                   veteran_since=(today - dt.timedelta(days=30)).isoformat()))
    campaigns = [{"id": "A", "name": "CAMP", "effective_status": "ACTIVE"}]
    ad = _ad("gai"); ad["adset"]["name"] = "Set A"
    insights = {"gai": _reg_insight(120, 3)}          # window: 3 Meta regs, CPL 40 — inside the line
    ck = _mkey("CAMP")
    bots = {(ck, _mkey("Set A"), cpa.norm("gai")): [today, today]}   # 2 of the 3 are bots
    ds = evaluate_account(_FakeGraph(campaigns, {"A": [ad]}, insights), settings,
                          cpa_ctx=({}, {}, {"gai": 120.0}, {"exact": {}, "robust": {}, "bots": bots}))
    d = ds[0]
    assert d.results == 1 and d.bots == 2 and d.should_pause and d.reason == OVER_THRESHOLD   # CPL 120 > 60


def test_bot_rule_and_register_scan():
    reg = [["Created date", "Name", "Experience", "Email", "Phone Number", "UTM Campaign", "UTM Ads Set", "UTM Ads Name"],
           ["2026-11-13", "Ahmad Bin X", "AhmadAhmad", "q@x.com", "", "(Webinarkit) CAMP | 1-1-4 | 1", "Set A", "Video：盖电脑，喂！"],
           ["2026-11-13", "Real Person", "3 years", "r@x.com", "", "(Webinarkit) CAMP | 1-1-4 | 1", "Set A", "Video：盖电脑，喂！"],
           ["2026-10-01", "Old Bot", "OldOld", "o@x.com", "", "(Webinarkit) CAMP | 1-1-4 | 1", "Set A", "Video：盖电脑，喂！"]]
    key = lambda s: cpa.norm(s).replace("| 1-1-4 |", "|")
    out = cpa.bot_registrations(reg, since=dt.date(2026, 10, 16), camp_key=key, adset_key=cpa.norm)
    assert out == {(key("(Webinarkit) CAMP | 1-1-4 | 1"), "set a", cpa.norm("Video：盖电脑，喂！")): [dt.date(2026, 11, 13)]}
    assert cpa.is_bot_registration("Ahmad", "AhmadAhmad") and not cpa.is_bot_registration("Ahmad", "Ahmad")


def test_cpa_rescue_has_a_ceiling_at_rescue_max_x():
    # owner 2026-11-20「照建议」: an ad with real sales at CPA ≤ the hard stop is kept past the CPL line — but only up to
    # 1.5× its own line (CPL) and 1.5× its own 0-报名 floor. A NEW VIDEO ad uses its RM80 override, so its ceiling is RM120.
    from adbot.monitor_cpl import RESCUE_CAPPED as _CAP
    from adbot.settings import CampaignKpiOverride
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, zero_lead_spend_myr=60,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True,
                                   campaign_overrides=[CampaignKpiOverride(match="NEW VIDEO", cpl_threshold_myr=80,
                                                                           cpl_min_spend_myr=80, zero_lead_spend_myr=80)]),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=1200, conversion_days=14, min_spend_myr=1000, rescue_max_x=1.5))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | BROAD MY | 1017", "effective_status": "ACTIVE"},
                 {"id": "B", "name": "STOCKBLOOM | NEW VIDEO · News | 1-5-1 | 1110", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad("cpl85"), _ad("cpl100"), _ad("zero80"), _ad("zero95")], "B": [_ad("nv110"), _ad("nv130"), _ad("nvzero100")]}
    insights = {"cpl85": _reg_insight(170, 2),     # CPL 85 > 60 but ≤ 90 → still rescued
                "cpl100": _reg_insight(200, 2),    # CPL 100 > 90 → closed
                "zero80": _reg_insight(80, 0),     # 0 报名 at RM80 < 90 → still rescued
                "zero95": _reg_insight(95, 0),     # 0 报名 at RM95 ≥ 90 → closed
                "nv110": _reg_insight(220, 2),     # NEW VIDEO CPL 110 > 80 but ≤ 120 → still rescued
                "nv130": _reg_insight(260, 2),     # NEW VIDEO CPL 130 > 120 → closed
                "nvzero100": _reg_insight(100, 0)}  # NEW VIDEO 0 报名 at RM100 < 120 → still rescued
    sold = {}
    for cname, names in (("stockbloom | broad my | 1017", ("cpl85", "cpl100", "zero80", "zero95")),
                         ("stockbloom | new video · news | 1-5-1 | 1110", ("nv110", "nv130", "nvzero100"))):
        for n in names:
            sold[(_mkey(cname), "", cpa.norm(n))] = 1
    spend60 = {n: 600.0 for n in insights}        # CPA 600 ≤ 1,200 → rescue applies
    by_name = {d.name: d for d in evaluate_account(
        _FakeGraph(campaigns, ads, insights), settings, cpa_ctx=(sold, spend60))}

    for n in ("cpl85", "zero80", "nv110", "nvzero100"):
        assert by_name[n].should_pause is False and by_name[n].reason == cpa.CPL_RESCUED, n
    for n in ("cpl100", "zero95", "nv130"):
        assert by_name[n].should_pause is True and by_name[n].reason == _CAP, n

    # rescue_max_x = 0 → no ceiling (the old behaviour): CPL 100 stays rescued
    settings0 = settings.model_copy(update={"cpa": settings.cpa.model_copy(update={"rescue_max_x": 0.0})})
    by0 = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings0, cpa_ctx=(sold, spend60))}
    assert by0["cpl100"].should_pause is False and by0["cpl100"].reason == cpa.CPL_RESCUED


def test_live_configs_cap_window_is_the_dec23_cycle():
    """owner 2026-12-16「预算 max RM6,250」: both live configs cap MY 5.0 + SG at RM6,250 (stop RM6,200)
    from Thu 12/17 00:00 MYT to the Wed 12/23 15:00 Webinarkit replay — closed before and after, summed over
    both accounts. Spend before 12/17 (the 12/10–12/16 live cycle) must not count: the window starts 12/17."""
    from adbot.monitor_cpl import spend_cap_status
    from adbot.settings import REPO_ROOT, load_settings

    class _G:
        def __init__(self):
            self.calls = []

        def account_insights(self, acct, *, level, fields, time_range=None, date_preset=None):
            self.calls.append((acct, time_range))
            return [{"spend": {"act_2285351942292267": "4000", "act_893025326577600": "2210"}[acct]}]

    for cfg in ("config.my5.yaml", "config.sg.yaml"):
        s = load_settings(REPO_ROOT / "config" / cfg)
        assert s.spend_cap.cap_myr == 6250 and s.spend_cap.buffer_myr == 50
        g = _G()
        assert spend_cap_status(g, s, dt.datetime(2026, 12, 16, 22, 0)) is None and g.calls == []     # tonight: no cap yet
        assert spend_cap_status(g, s, dt.datetime(2026, 12, 16, 23, 59)) is None and g.calls == []    # before Thu 00:00
        assert spend_cap_status(g, s, dt.datetime(2026, 12, 17, 0, 0)) == (6210.0, 6200.0)          # open: both accounts summed
        assert {a for a, _ in g.calls} == {"act_2285351942292267", "act_893025326577600"}
        assert all(tr["since"] == "2026-12-17" for _, tr in g.calls)                               # old cycle's spend not counted
        assert spend_cap_status(_G(), s, dt.datetime(2026, 12, 23, 14, 59)) is not None              # still open Wed morning
        assert spend_cap_status(_G(), s, dt.datetime(2026, 12, 23, 15, 0)) is None                    # replay day 15:00: off


def test_live_my5_cpa_hold_broad_my_yongwode_through_dec02(monkeypatch):
    """owner 2026-11-27「保护到周三」: the live MY 5.0 config lifts the CPA hard stop for BROAD MY › Broad | MY 28+ ·
    用我的方法 (ad 120251456458520329) through Wed 12/02 MYT only — a copy with another ad id still hard-stops,
    and from 12/03 00:00 MYT the held ad hard-stops again. CPL rules still apply (see test_cpa_hold_still_lets_cpl_rules_close_the_ad)."""
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
    aid = "120251456458520329"
    assert live.cpa.hold_ad_until[aid] == "2026-12-02"
    settings = Settings(meta=MetaCfg(conversion_event="COMPLETE_REGISTRATION"),
                        kpi=KpiCfg(cpl_threshold_myr=60, cpl_min_spend_myr=60, zero_lead_spend_myr=60,
                                   cpl_lookback="last_3d", pause_zero_lead_after_spend=True),
                        cpa=CpaCfg(enabled=True, hard_stop_myr=live.cpa.hard_stop_myr, conversion_days=14,
                                   min_spend_myr=1000, hold_ad_until=live.cpa.hold_ad_until))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | BROAD MY | 1017", "effective_status": "ACTIVE"}]
    ads = {"A": [_ad(aid), _ad("other")]}
    insights = {n: _reg_insight(182, 5) for n in (aid, "other")}                  # CPL 36 — inside the RM60 line
    ck = cpa.norm("stockbloom | broad my | 1017")
    sold = {(ck, "", cpa.norm(n)): 1 for n in (aid, "other")}
    spend60 = {n: 1210.0 for n in (aid, "other")}                                 # 60d CPA 1,210 > 1,200

    def at(utc):
        class _DT(dt.datetime):
            @classmethod
            def utcnow(cls):
                return utc
        monkeypatch.setattr(dt, "datetime", _DT)
        try:
            return {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings,
                                                        cpa_ctx=(sold, spend60))}
        finally:
            monkeypatch.undo()

    on_wed = at(dt.datetime(2026, 12, 2, 6, 59))                                  # Wed 12/02 14:59 MYT
    assert on_wed[aid].should_pause is False and on_wed[aid].reason == CPA_MANUAL_HOLD
    assert on_wed["other"].should_pause is True and on_wed["other"].reason == cpa.HARD_STOP
    after = at(dt.datetime(2026, 12, 2, 16, 0))                                   # Thu 12/03 00:00 MYT
    assert after[aid].should_pause is True and after[aid].reason == cpa.HARD_STOP


def test_live_sg_config_judges_the_live_register_conversion():
    """owner 2026-12-02 22:4x「全部换去 http://soochenginvesting.com/ 下一场换老师直播」→「只有 9 支新视频」→「照 dry-run 建」:
    the 9 SG new videos optimize the NEW custom conversion «LIVE REGISTER (SG) · thank-you» (1030018549410749). The live SG config must
    list it, or the monitor skips those ads (monitor_cpl.py: unlisted custom conversions are not ours to judge). With it listed,
    the NEW VIDEO override (RM80) applies on offsite_conversion.custom.1030018549410749; the Webinarkit conversion is still judged."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
    new, old = "1030018549410749", "1614065190214320"
    assert {new, old} <= {str(c) for c in live.meta.custom_conversions}
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "L", "name": "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1203", "effective_status": "ACTIVE"},
                 {"id": "W", "name": "(Webinarkit) [SG] STOCKBLOOM | BROAD SG | 1-1-5 | 1030", "effective_status": "ACTIVE"}]

    def cc_ad(ad_id, cc):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-12-02",
                "adset": {"promoted_object": {"pixel_id": "1338380974889410", "custom_event_type": "OTHER", "custom_conversion_id": cc}}}

    def ins(spend, regs, cc):
        return {"spend": str(spend), "actions": [{"action_type": f"offsite_conversion.custom.{cc}", "value": str(regs)}] if regs else []}

    ads = {"L": [cc_ad("zero 81", new), cc_ad("zero 79", new), cc_ad("cpl 40", new), cc_ad("cpl 81", new)],
           "W": [cc_ad("wk zero 81", old)]}
    insights = {"zero 81": ins(81, 0, new), "zero 79": ins(79, 0, new), "cpl 40": ins(80, 2, new), "cpl 81": ins(162, 2, new),
                "wk zero 81": ins(81, 0, old)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == {"zero 81", "zero 79", "cpl 40", "cpl 81", "wk zero 81"}       # none skipped
    assert by["zero 81"].should_pause is True and by["zero 81"].reason == _ZERO       # 0 reg past RM80
    assert by["zero 79"].should_pause is False                                        # under RM80: not judged yet
    assert by["cpl 40"].should_pause is False                                         # 2 regs on the new conversion
    assert by["cpl 81"].should_pause is True and by["cpl 81"].reason == _OVER         # CPL 81 > RM80
    assert by["wk zero 81"].should_pause is True and by["wk zero 81"].reason == _ZERO # Webinarkit still judged


def test_live_my5_config_judges_the_live_register_conversion():
    """owner 2026-12-03「建新广告在 MY」→「News | MY 28+」→「SG 那 9 支新视频」→「9 组各 RM50」: the MY build
    (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203 optimizes the NEW MY custom conversion «LIVE REGISTER (MY) · thank-you»
    (1743307477365180). The live MY 5.0 config must list it, or the monitor skips those ads. With it listed, the NEW VIDEO override
    (RM80) applies on offsite_conversion.custom.1743307477365180; the Webinarkit conversion and the standard CompleteRegistration
    event (the old 1008 / 1012 campaigns WK reopened 12/03) are still judged at the MY general line."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
    new, old = "1743307477365180", "1048291251556714"
    assert {new, old} <= {str(c) for c in live.meta.custom_conversions}
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "L", "name": "(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1203", "effective_status": "ACTIVE"},
                 {"id": "W", "name": "(Webinarkit) STOCKBLOOM | BROAD MY | 1-1-5 | 1017", "effective_status": "ACTIVE"},
                 {"id": "O", "name": "STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008", "effective_status": "ACTIVE"}]

    def cc_ad(ad_id, cc):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-12-03",
                "adset": {"promoted_object": {"pixel_id": "1338380974889410", "custom_event_type": "OTHER", "custom_conversion_id": cc}}}

    def std_ad(ad_id):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-10-08",
                "adset": {"promoted_object": {"pixel_id": "2602956993413536", "custom_event_type": "COMPLETE_REGISTRATION"}}}

    def ins(spend, regs, token):
        return {"spend": str(spend), "actions": [{"action_type": token, "value": str(regs)}] if regs else []}

    ads = {"L": [cc_ad("zero 81", new), cc_ad("zero 79", new), cc_ad("cpl 40", new), cc_ad("cpl 81", new)],
           "W": [cc_ad("wk zero 81", old)], "O": [std_ad("std zero 81")]}
    t_new, t_old = f"offsite_conversion.custom.{new}", f"offsite_conversion.custom.{old}"
    insights = {"zero 81": ins(81, 0, t_new), "zero 79": ins(79, 0, t_new), "cpl 40": ins(80, 2, t_new), "cpl 81": ins(162, 2, t_new),
                "wk zero 81": ins(81, 0, t_old), "std zero 81": ins(81, 0, "offsite_conversion.fb_pixel_complete_registration")}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == {"zero 81", "zero 79", "cpl 40", "cpl 81", "wk zero 81", "std zero 81"}   # none skipped
    assert by["zero 81"].should_pause is True and by["zero 81"].reason == _ZERO       # 0 reg past RM80
    assert by["zero 79"].should_pause is False                                        # under RM80: not judged yet
    assert by["cpl 40"].should_pause is False                                         # 2 regs on the new conversion
    assert by["cpl 81"].should_pause is True and by["cpl 81"].reason == _OVER         # CPL 81 > RM80
    assert by["wk zero 81"].should_pause is True and by["wk zero 81"].reason == _ZERO # Webinarkit still judged
    assert by["std zero 81"].should_pause is True and by["std zero 81"].reason == _ZERO   # standard CompleteRegistration still judged


def test_live_my5_new_video_on_standard_complete_registration_uses_rm80():
    """owner 2026-12-04「live 那个建错 pixel… 你看我原本的」「我要 Website completed registration」: the MY rebuild
    (LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204 optimizes pixel 2602956993413536 COMPLETE_REGISTRATION (standard event),
    the same as the owner's original 1008 / 1012 campaigns. With the live MY 5.0 config the monitor judges those ads on
    offsite_conversion.fb_pixel_complete_registration with the NEW VIDEO override (RM80), while an old 1008 ad on the same
    event stays on the MY general line (RM60)."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
    assert live.meta.conversion_event.upper() == "COMPLETE_REGISTRATION"
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "N", "name": "(LIVE) STOCKBLOOM | NEW VIDEO · News | 1-9-1 | 1204", "effective_status": "ACTIVE"},
                 {"id": "O", "name": "STOCKBLOOM | BROAD MY 30+ | 1-1-5 | 1008", "effective_status": "ACTIVE"}]

    def std_ad(ad_id, created):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": created,
                "adset": {"promoted_object": {"pixel_id": "2602956993413536", "custom_event_type": "COMPLETE_REGISTRATION"}}}

    tok = "offsite_conversion.fb_pixel_complete_registration"

    def ins(spend, regs):
        return {"spend": str(spend), "actions": [{"action_type": tok, "value": str(regs)}] if regs else []}

    ads = {"N": [std_ad(x, "2026-12-04") for x in ("nv zero 79", "nv zero 81", "nv cpl 40", "nv cpl 81")],
           "O": [std_ad("old zero 61", "2026-10-08")]}
    insights = {"nv zero 79": ins(79, 0), "nv zero 81": ins(81, 0), "nv cpl 40": ins(80, 2), "nv cpl 81": ins(162, 2),
                "old zero 61": ins(61, 0)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == set(insights)                                                       # none skipped
    assert by["nv zero 79"].should_pause is False                                          # under RM80: not judged yet
    assert by["nv zero 81"].should_pause is True and by["nv zero 81"].reason == _ZERO     # 0 reg past RM80
    assert by["nv cpl 40"].should_pause is False                                           # CPL 40 ≤ 80
    assert by["nv cpl 81"].should_pause is True and by["nv cpl 81"].reason == _OVER       # CPL 81 > 80
    assert by["old zero 61"].should_pause is True and by["old zero 61"].reason == _ZERO   # old 1008 ad: MY line RM60


def test_live_my5_broad_cbo_1207_new_video_campaigns_use_rm80():
    """owner 2026-12-07「現在開建 Broad 1-1-4 & 1-1-5」+「我想給新廣告，建 CBO」+「按成绩分」: the two MY CBO tests
    STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207 and … | 1-1-5 | 1207 (pixel 2602956993413536 COMPLETE_REGISTRATION) are judged
    with the NEW VIDEO override (RM80) under the live MY 5.0 config, not the MY general line (RM60)."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "A", "name": "STOCKBLOOM | NEW VIDEO · Broad | 1-1-4 | 1207", "effective_status": "ACTIVE"},
                 {"id": "B", "name": "STOCKBLOOM | NEW VIDEO · Broad | 1-1-5 | 1207", "effective_status": "ACTIVE"}]

    def std_ad(ad_id):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-12-07",
                "adset": {"promoted_object": {"pixel_id": "2602956993413536", "custom_event_type": "COMPLETE_REGISTRATION"}}}

    tok = "offsite_conversion.fb_pixel_complete_registration"

    def ins(spend, regs):
        return {"spend": str(spend), "actions": [{"action_type": tok, "value": str(regs)}] if regs else []}

    ads = {"A": [std_ad("a zero 70"), std_ad("a cpl 79")], "B": [std_ad("b zero 81"), std_ad("b cpl 81")]}
    insights = {"a zero 70": ins(70, 0), "a cpl 79": ins(158, 2), "b zero 81": ins(81, 0), "b cpl 81": ins(162, 2)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == set(insights)
    assert by["a zero 70"].should_pause is False                                     # RM70 / 0: under RM80 (MY line would be RM60)
    assert by["a cpl 79"].should_pause is False                                      # CPL 79 ≤ 80 (MY line 60 would pause)
    assert by["b zero 81"].should_pause is True and by["b zero 81"].reason == _ZERO
    assert by["b cpl 81"].should_pause is True and by["b cpl 81"].reason == _OVER


def test_live_sg_travel_cbo_1207_new_video_campaigns_use_rm80():
    """owner 2026-12-07「我 sg 也要」→「Travel | SG 28+」+「两个都建」: the two SG CBO tests
    [SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207 and … | 1-1-5 | 1207 (pixel 2602956993413536 COMPLETE_REGISTRATION)
    are judged at RM80 (min spend / zero-reg spend / CPL line) under the live SG config."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "A", "name": "[SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-4 | 1207", "effective_status": "ACTIVE"},
                 {"id": "B", "name": "[SG] STOCKBLOOM | NEW VIDEO · Travel | 1-1-5 | 1207", "effective_status": "ACTIVE"}]

    def std_ad(ad_id):
        return {"id": ad_id, "name": ad_id, "effective_status": "ACTIVE", "created_time": "2026-12-07",
                "adset": {"promoted_object": {"pixel_id": "2602956993413536", "custom_event_type": "COMPLETE_REGISTRATION"}}}

    tok = "offsite_conversion.fb_pixel_complete_registration"

    def ins(spend, regs):
        return {"spend": str(spend), "actions": [{"action_type": tok, "value": str(regs)}] if regs else []}

    ads = {"A": [std_ad("a zero 79"), std_ad("a cpl 79")], "B": [std_ad("b zero 81"), std_ad("b cpl 81")]}
    insights = {"a zero 79": ins(79, 0), "a cpl 79": ins(158, 2), "b zero 81": ins(81, 0), "b cpl 81": ins(162, 2)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == set(insights)
    assert by["a zero 79"].should_pause is False                                     # RM79 / 0: under RM80
    assert by["a cpl 79"].should_pause is False                                      # CPL 79 ≤ 80
    assert by["b zero 81"].should_pause is True and by["b zero 81"].reason == _ZERO
    assert by["b cpl 81"].should_pause is True and by["b cpl 81"].reason == _OVER


def test_live_sg_new_video_on_standard_complete_registration_uses_rm80():
    """owner 2026-12-04「MY SG 的全部都要重新建」: the SG rebuild (LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204 optimizes
    pixel 2602956993413536 COMPLETE_REGISTRATION like the owner's original ANDRO POOL 30+ 0922. With the live SG config the monitor
    judges those ads on offsite_conversion.fb_pixel_complete_registration at RM80 (NEW VIDEO override)."""
    from adbot.monitor_cpl import OVER_THRESHOLD as _OVER, ZERO_RESULTS as _ZERO
    from adbot.settings import REPO_ROOT, load_settings
    live = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
    assert live.meta.conversion_event.upper() == "COMPLETE_REGISTRATION"
    settings = Settings(meta=MetaCfg(conversion_event=live.meta.conversion_event, custom_conversions=live.meta.custom_conversions),
                        kpi=KpiCfg(cpl_threshold_myr=live.kpi.cpl_threshold_myr, cpl_min_spend_myr=live.kpi.cpl_min_spend_myr,
                                   zero_lead_spend_myr=live.kpi.zero_lead_spend_myr, cpl_lookback="last_3d",
                                   pause_zero_lead_after_spend=True, campaign_overrides=live.kpi.campaign_overrides))
    campaigns = [{"id": "N", "name": "(LIVE) [SG] STOCKBLOOM | NEW VIDEO · Broad | 1-9-1 | 1204", "effective_status": "ACTIVE"}]
    po = {"pixel_id": "2602956993413536", "custom_event_type": "COMPLETE_REGISTRATION"}
    ads = {"N": [{"id": x, "name": x, "effective_status": "ACTIVE", "created_time": "2026-12-04", "adset": {"promoted_object": po}}
                 for x in ("zero 79", "zero 81", "cpl 40", "cpl 81")]}
    tok = "offsite_conversion.fb_pixel_complete_registration"

    def ins(spend, regs):
        return {"spend": str(spend), "actions": [{"action_type": tok, "value": str(regs)}] if regs else []}

    insights = {"zero 79": ins(79, 0), "zero 81": ins(81, 0), "cpl 40": ins(80, 2), "cpl 81": ins(162, 2)}
    by = {d.name: d for d in evaluate_account(_FakeGraph(campaigns, ads, insights), settings)}
    assert set(by) == set(insights)
    assert by["zero 79"].should_pause is False
    assert by["zero 81"].should_pause is True and by["zero 81"].reason == _ZERO
    assert by["cpl 40"].should_pause is False
    assert by["cpl 81"].should_pause is True and by["cpl 81"].reason == _OVER
