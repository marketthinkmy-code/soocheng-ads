# -*- coding: utf-8 -*-
"""READ-ONLY (2026-12-04, owner「MY SG 的全部都要重新建」): SG original conversion setup (ANDRO POOL 30+ 0922, BROAD SG 1030 template)
vs the (LIVE) [SG] NEW VIDEO · Broad 1203 build — incl. the 1203 ad sets' CURRENT targeting (owner edited audience / placements 12/03 11:08)."""
from __future__ import annotations

import json

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CAMPS = {"ANDRO POOL 30+ 0922": "120249526319970521", "BROAD SG 1030": "120250144810670521",
         "(LIVE) [SG] NEW VIDEO · Broad 1203": "120250907821230521"}
AUD = ("geo_locations", "locales", "age_min", "age_max", "age_range", "genders", "targeting_automation", "flexible_spec",
       "exclusions", "excluded_custom_audiences", "custom_audiences")
PLC = ("publisher_platforms", "facebook_positions", "instagram_positions", "audience_network_positions", "messenger_positions",
       "threads_positions", "whatsapp_positions", "device_platforms")

s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
g = graph_client(s)
print(f"config.sg pixel_id {s.meta.pixel_id} · conversion_event {s.meta.conversion_event} · custom_conversions {s.meta.custom_conversions}")
for lab, cid in CAMPS.items():
    c = g.get_object(cid, "name,objective,status,daily_budget,special_ad_categories")
    print(f"\n######## {lab} · campaign {cid} «{c['name']}» · {c.get('objective')} · {c.get('status')} · CBO {c.get('daily_budget')} · special {c.get('special_ad_categories')}")
    sets = g._get_all(cid + "/adsets", {"fields": "name,status,daily_budget,promoted_object,optimization_goal,billing_event,attribution_spec,"
                                        "targeting,updated_time", "limit": "50"})
    for a in sets[: (9 if "LIVE" in lab else 1)]:
        t = a.get("targeting") or {}
        print(f"  ad set «{a['name']}» {a['id']} · {a.get('status')} · upd {a.get('updated_time')} · opt {a.get('optimization_goal')} · attribution {json.dumps(a.get('attribution_spec'))}")
        print(f"      promoted_object {json.dumps(a.get('promoted_object'), ensure_ascii=False)}")
        print(f"      受众 {json.dumps({k: t[k] for k in AUD if k in t}, ensure_ascii=False)}")
        print(f"      版位 {json.dumps({k: t[k] for k in PLC if k in t}, ensure_ascii=False)}")
    for ad in g._get_all(cid + "/ads", {"fields": "name,status,tracking_specs", "limit": "50"})[:1]:
        px = sorted({p for tt in (ad.get("tracking_specs") or []) for p in (tt.get("fb_pixel") or [])})
        print(f"  ad «{ad['name']}» {ad['id']} · {ad.get('status')} · 追踪像素 {px}")
print("\nSG ORIGINAL SETUP DONE (read-only)")
