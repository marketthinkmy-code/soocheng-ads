# -*- coding: utf-8 -*-
"""READ-ONLY (2026-12-04, owner「live 那个建错 pixel… 你看我原本的」「我要 Website completed registration」):
print the conversion setup of the owner's original MY 1008/1012 campaigns vs the (LIVE) NEW VIDEO · News 1203 build —
campaign objective, ad set promoted_object / optimization_goal / billing_event / attribution_spec, ad tracking_specs."""
from __future__ import annotations

import json

from adbot.commands import graph_client
from adbot.settings import REPO_ROOT, load_settings

CAMPS = {"BROAD MY 30+ 1008": "120251329174460329", "LUXURY MY 1012": "120251390705930329",
         "ENGAGED SHOPPER 1012": "120251391222070329", "(LIVE) NEW VIDEO · News 1203": "120252220777470329"}

s = load_settings(REPO_ROOT / "config" / "config.my5.yaml")
g = graph_client(s)
print(f"config.my5 pixel_id {s.meta.pixel_id} · conversion_event {s.meta.conversion_event} · custom_conversions {s.meta.custom_conversions}")
for lab, cid in CAMPS.items():
    c = g.get_object(cid, "name,objective,status,daily_budget,buying_type,special_ad_categories,bid_strategy")
    print(f"\n######## {lab} · campaign {cid} «{c['name']}» · objective {c.get('objective')} · {c.get('status')} · "
          f"CBO {c.get('daily_budget')} · bid {c.get('bid_strategy')} · special {c.get('special_ad_categories')}")
    for a in g._get_all(cid + "/adsets", {"fields": "name,status,daily_budget,promoted_object,optimization_goal,billing_event,"
                                          "attribution_spec,bid_strategy,destination_type", "limit": "50"})[:2]:
        print(f"  ad set «{a['name']}» {a['id']} · {a.get('status')} · opt {a.get('optimization_goal')} · billing {a.get('billing_event')} · "
              f"dest {a.get('destination_type')} · bid {a.get('bid_strategy')}")
        print(f"      promoted_object {json.dumps(a.get('promoted_object'), ensure_ascii=False)}")
        print(f"      attribution_spec {json.dumps(a.get('attribution_spec'))}")
    for ad in g._get_all(cid + "/ads", {"fields": "name,status,tracking_specs,conversion_specs,creative{id,url_tags}", "limit": "50"})[:2]:
        print(f"  ad «{ad['name']}» {ad['id']} · {ad.get('status')} · creative {(ad.get('creative') or {}).get('id')} · url_tags {(ad.get('creative') or {}).get('url_tags')}")
        print(f"      tracking_specs {json.dumps(ad.get('tracking_specs'), ensure_ascii=False)}")
        print(f"      conversion_specs {json.dumps(ad.get('conversion_specs'), ensure_ascii=False)}")
print("\nORIGINAL SETUP DONE (read-only)")
