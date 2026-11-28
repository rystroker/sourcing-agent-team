#!/usr/bin/env python3 -I
"""GTM Strategist: assemble runs/<date>/conversion.md from the Scoreboard's files. No model.

    python3 -I scripts/strategist_conversion.py --date 2026-11-27

Reads runs/<date>/scoreboard-data.json (per-rep periods and weeks, with the query ids),
scoreboard-engagement.json (newly engaged builders by the activity method) and, when present,
reply-rate-by-touches.json (reply, submission and Capital Review rate by number of touches).
Touch -> reply -> Engaged -> submitted -> Capital Review per rep. Every number names its file and
query. A rate is shown only when its denominator is 10 or more; otherwise the counts. Cuts HubSpot
cannot make (opener, timing, builder stage) read "not logged". Stdlib only.
"""
import argparse, datetime as dt, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rate(num, den):
    if den is None or num is None:
        return "not logged"
    if den < 10:
        return f"{num} of {den} (under 10, no rate)"
    return f"{100.0 * num / den:.1f}% ({num} of {den})"


def load(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    sd = load(os.path.join(run, "scoreboard-data.json"))
    eng = load(os.path.join(run, "scoreboard-engagement.json"))
    rr = load(os.path.join(run, "reply-rate-by-touches.json"))
    if not sd:
        raise SystemExit(f"missing {run}/scoreboard-data.json: run the Scoreboard first")
    L = [f"# Conversion read, {a.date}", "",
         "Touch -> reply -> Engaged -> submitted -> Capital Review, per rep. HubSpot only; every number names the file and query it came from "
         "(query SQL in `reference/scoreboard-queries.md`, raw results in `runs/<date>/scoreboard-raw/`). A rate is shown only when the denominator is 10 or more.", ""]
    L += ["## Blocked / flagged", ""]
    flags = ["Calls are not logged (Michael: none since 2026-09-21; Ben: 2 in the trailing 8 weeks, last 2026-10-14; scoreboard-data.json `last_call_logged`), so every touch below is an email and the call channel reads \"not logged\".",
             "Opener, timing of day and builder stage at touch are not in HubSpot: those cuts read \"not logged\" until Keenan's closed-loop fields ship (research/stage-timing/build-plan.md).",
             "Replies are incoming emails on sourcing-flagged companies plus connected calls and logged meetings (queries E2, C2, M1); the flag is stale (latest outreach-attempted date Michael 2026-08-06, Ben 2026-11-04; X3), so replies on newer builders can be missed.",
             "\"Engaged\" below is the lifecycle-stage entry (G2d) for the Scoreboard rows and the activity method (first-ever reply or meeting; scoreboard-engagement.json) for the monthly table; Ryan's rule (2026-11-27) is the activity method."]
    if not rr:
        flags.append("reply-rate-by-touches.json is absent: the by-touches table is not shown; re-run once the Scoreboard session writes it.")
    L += [f"- {f}" for f in flags] + [""]

    # per rep, trailing 8 full weeks + month to date
    L += ["## Funnel per rep", ""]
    L += ["| Rep | Period | Touches (emails sent + calls) | Replies | Reply rate | Engaged entered | Submissions | Capital Review | CR per submission |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, r in sd["reps"].items():
        full = [w for w in r["weeks"] if not w.get("partial")]
        s = {m: sum((w.get(m) or 0) for w in full) for m in ("touches", "replies", "engaged_entered", "submissions", "capital_review", "emails_sent", "calls_outbound")}
        n = len(full)
        L.append(f"| {r['name']} | trailing {n} full weeks from {sd['week_window_start']} | {s['touches']} ({s['emails_sent']} emails, {s['calls_outbound']} calls; E1, C1) | {s['replies']} (E2, C2, M1) | "
                 f"{rate(s['replies'], s['touches'])} per touch | {s['engaged_entered']} (G2) | {s['submissions']} (D5) | {s['capital_review']} (D6) | {rate(s['capital_review'], s['submissions'])} |")
        m = r["periods"]["month_to_date"]
        L.append(f"| {r['name']} | month to date | {m['touches']} ({m['emails_sent']} emails, {m['calls_outbound']} calls) | {m['replies']} | {rate(m['replies'], m['touches'])} per touch | "
                 f"{m['engaged_entered']} (G2d) | {m['submissions']} (D4) | {m['capital_review']} (D3) | {rate(m['capital_review'], m['submissions'])} |")
    L += ["", "Reply per touch is replies in the period over touches in the period (not per builder; a builder gets several touches). "
          "Capital Review per submission in a period compares deals that entered each stage in that period, not the same deals.", ""]

    # newly engaged, activity method
    if eng:
        L += ["## Newly engaged builders per month (activity method; Ryan's rule 2026-11-27)", "",
              "Source: scoreboard-engagement.json (`scripts/scoreboard_engagement.py`; queries RW, MW, RP, MP, EM). Newly engaged = first-ever incoming email or logged meeting, credited to the owner of that first activity.", ""]
        months = eng.get("months") or []
        ne, em = eng.get("newly_engaged") or {}, eng.get("unique_builders_emailed") or {}
        if months and ne:
            idx = list(range(len(months)))[-6:]
            keys = [months[i] for i in idx]
            L += ["| Rep | " + " | ".join(keys) + " | last 6 months |", "|---|" + "---|" * (len(keys) + 1)]
            for rep, vals in ne.items():
                cells, tn, te = [], 0, 0
                for i in idx:
                    n = vals[i]; e_ = (em.get(rep) or [None] * len(months))[i]
                    tn += n or 0; te += e_ or 0
                    cells.append(f"{n} of {e_} emailed" if e_ is not None else str(n))
                tot = f"{tn} of {te} emailed, {rate(tn, te)}" if rep in em else str(tn)
                L.append(f"| {rep} | " + " | ".join(cells) + f" | {tot} |")
            team = eng.get("team_newly_engaged") or []
            if team:
                L.append("| Team | " + " | ".join(str(team[i]) for i in idx) + f" | {sum(team[i] for i in idx)} |")
            L.append("")
        else:
            L += ["The engagement file has no month table this run; see `scoreboard-engagement.md` for the rendered table.", ""]

    # by touches
    if rr:
        L += ["## Reply, submission and Capital Review by number of touches (cold builders, since 2025-05-01)", "",
              "Source: reply-rate-by-touches.json (`scripts/scoreboard_touches.py`; queries in `reference/scoreboard-queries.md`, \"Reply rate by touches\"). "
              "Population: Homebuilder-tagged builders that had never replied or met before the rep's first touch. Buckets under 30 builders are marked small.", "",
              "| Rep | Builders | Blended reply | Reply at touch 1 | touch 2 | touch 3 | touch 4+ | Cumulative by 4th+ touch | Submissions per engaged | CR per submission | Builders a month for 10 submissions (cadence; today) |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        groups = list(rr["reps"].items()) + [("pooled", {"name": "All three (pooled)", **rr["pooled"]})]
        for _, r in groups:
            al = r["all"]; hz = {str(h["touch"]): h for h in al["hazard"]}
            def hcell(t):
                h = hz.get(t)
                if not h: return "none"
                return rate(h["replies"], h["at_risk"]) + (" (small)" if h["at_risk"] < 30 else "")
            L.append(f"| {r['name']} | {al['n']} | {rate(al['replied'], al['n'])} | {hcell('1')} | {hcell('2')} | {hcell('3')} | {hcell('4+')} | {al['cumulative_reply_pct_through_4plus']}% | "
                     f"{rate(al['submitted_of_replied'], al['replied'])} | {rate(al['capital_review_all'], al['submitted_all'])} | {al['builders_per_month_for_10_submissions_cumulative']}; {al['builders_per_month_for_10_submissions_blended']} |")
        L += ["", "\"Cumulative by 4th+ touch\" chains the observed reply rate at each touch (the chance a builder replies by its fourth or later touch if every builder got that many); "
              "the 4+ bucket alone understates because it holds only builders that had not replied after three touches. \"Builders a month for 10 submissions\" = 10 / (cumulative reply x submissions per engaged) and 10 / (blended reply x submissions per engaged).", ""]

    # cuts HubSpot cannot make
    L += ["## By opener, channel, timing and builder stage", "",
          "| Cut | Status | Why |", "|---|---|---|",
          "| Channel: email | measured above | every touch in HubSpot since 2026-10-14 is an email (E1, C1) |",
          "| Channel: call | not logged | 0 outbound calls logged by either rep in the month to date (C1); the call reply rate cannot be measured until calls are logged |",
          "| Channel: text | not logged | HubSpot has no text object; 0 calls carry the Texted disposition (C2) |",
          "| Opener / hook version | not logged | no opener field on EMAIL; Outreach Prep's hooks.csv will carry the version per brief once briefs run, and HubSpot still cannot tie a reply to it |",
          "| Timing (day, hour) | not logged | hs_timestamp exists on every email, but no reply can be tied to the touch it answers; a time-of-day cut needs the closed-loop fields |",
          "| Builder stage at touch (plat / plan / building) | not logged | no filing field on COMPANY or on an activity; Keenan's closed-loop build adds county stage at first touch and filing date |", ""]
    out = os.path.join(run, "conversion.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"wrote {os.path.relpath(out, ROOT)} ({len(L)} lines)")


if __name__ == "__main__":
    main()
