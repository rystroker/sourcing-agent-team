#!/usr/bin/env python3
"""The team in one place: rules/team.json (reps: tag, HubSpot name, display name, first name, HubSpot owner id; page
order; market order). Every script reads reps and markets through here, never its own copy (step 3 of the systems plan,
Ryan, 2026-12-09: "start step 3, lean rules file with schema").

  reps          list order = the Rough's tie-break order (mike, ben)
  page_order    the order rep pages and printouts list them (ben, mike)
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "rules", "team.json")
TEAM = json.load(open(PATH, encoding="utf-8"))
_BY = {r["tag"]: r for r in TEAM["reps"]}


def reps(order="rough"):
    """-> rep dicts, in the Rough's tie-break order ("rough") or the page order ("page")."""
    return list(TEAM["reps"]) if order == "rough" else [_BY[t] for t in TEAM["page_order"]]


def field(name, order="rough"):
    """-> {tag: rep[name]} in the given order, e.g. field("owner_id") == {"mike": "81820750", "ben": "404745642"}."""
    return {r["tag"]: r[name] for r in reps(order)}


def tag_by_owner():
    """-> {HubSpot owner id: tag}."""
    return {r["owner_id"]: r["tag"] for r in TEAM["reps"]}


MARKET_ORDER = list(TEAM["market_order"])
