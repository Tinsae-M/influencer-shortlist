#!/usr/bin/env python3
"""Work out the engagement numbers for a list of creators and flag anything odd.

Usage:
    python3 scripts/score.py creators.csv --market "UAE" --min-share 40

The CSV needs these columns:
    handle, platform, followers, avg_likes, avg_comments, avg_views,
    posts_checked, sponsored_posts, top_country, top_country_pct

avg_views and the country columns can be empty if you don't have them.
Use public numbers from the creator's last posts, or from their media kit.

Creators are only compared with others on the SAME platform in this list,
and only when there are at least 3 of them. With fewer, the script says
there isn't enough to compare instead of mixing platforms. Flags mean
"different from the others here", not an industry benchmark.

The script only does arithmetic. It never fills in a missing number, and
it stops if a number is impossible (negative followers, more sponsored
posts than posts checked, an audience share over 100%).
"""

import argparse
import csv
import math
import statistics
import sys

NEEDED = {"handle", "platform", "followers", "avg_likes", "avg_comments", "posts_checked", "sponsored_posts"}
MIN_GROUP = 3


def num(value):
    value = (value or "").strip().replace(",", "").replace("%", "")
    if value == "":
        return None
    x = float(value)
    if math.isnan(x) or math.isinf(x):
        raise ValueError
    return x


def pct(value):
    return "n/a" if value is None else f"{value:.1f}%"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--market", default="", help="the country the brand is targeting")
    p.add_argument("--min-share", type=float, default=None,
                   help="minimum share of the audience (in %%) that must be in the market")
    a = p.parse_args()

    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = {h.strip() for h in (reader.fieldnames or [])}
        rows = list(reader)

    if not NEEDED.issubset(fields):
        sys.exit("Missing columns. Needed: " + ", ".join(sorted(NEEDED)))
    if not rows:
        sys.exit("The CSV has no rows.")

    problems, data = [], []
    for i, raw in enumerate(rows, start=2):
        r = {(k or "").strip(): (v or "") for k, v in raw.items()}
        handle = r.get("handle", "").strip() or f"row {i}"
        vals = {}
        for k in ["followers", "avg_likes", "avg_comments", "avg_views",
                  "posts_checked", "sponsored_posts", "top_country_pct"]:
            try:
                vals[k] = num(r.get(k))
            except ValueError:
                problems.append(f"{handle}: {k} is \"{r.get(k)}\", which isn't a number")
                vals[k] = None
        for k, v in vals.items():
            if v is not None and v < 0:
                problems.append(f"{handle}: {k} can't be negative ({v:g})")
        if vals["followers"] is not None and vals["followers"] == 0:
            problems.append(f"{handle}: followers can't be 0")
        if vals["top_country_pct"] is not None and vals["top_country_pct"] > 100:
            problems.append(f"{handle}: top_country_pct can't be over 100 ({vals['top_country_pct']:g})")
        if (vals["posts_checked"] is not None and vals["sponsored_posts"] is not None
                and vals["sponsored_posts"] > vals["posts_checked"]):
            problems.append(f"{handle}: sponsored_posts ({vals['sponsored_posts']:g}) is more than posts_checked ({vals['posts_checked']:g})")
        if not r.get("platform", "").strip():
            problems.append(f"{handle}: platform is empty")
        data.append({"handle": handle, "platform": r.get("platform", "").strip(),
                     "key": r.get("platform", "").strip().lower(),
                     "country": r.get("top_country", "").strip(), "vals": vals, "flags": []})

    if problems:
        print("Stopped: fix these rows in the CSV, then run again. Nothing was scored.\n", file=sys.stderr)
        for x in problems:
            print(f"- {x}", file=sys.stderr)
        sys.exit(1)

    for d in data:
        v = d["vals"]
        fol, likes, comm = v["followers"], v["avg_likes"], v["avg_comments"]
        if fol is None or likes is None or comm is None:
            d["flags"].append("followers, likes or comments missing; can't score engagement")
            continue
        d["followers"] = fol
        d["er"] = (likes + comm) / fol * 100
        d["comment_share"] = comm / likes * 100 if likes else None
        d["view_rate"] = v["avg_views"] / fol * 100 if v["avg_views"] is not None else None
        checked, spon = v["posts_checked"], v["sponsored_posts"]
        d["sponsored"] = spon / checked * 100 if checked and spon is not None else None
        d["country_pct"] = v["top_country_pct"]

    scored = [d for d in data if "er" in d]
    groups = {}
    for d in scored:
        groups.setdefault(d["key"], []).append(d)

    medians = {}
    for key, group in groups.items():
        if len(group) >= MIN_GROUP:
            er = statistics.median([d["er"] for d in group])
            cs = [d["comment_share"] for d in group if d["comment_share"] is not None]
            medians[key] = (er, statistics.median(cs) if cs else None, len(group))

    for d in scored:
        if d["key"] in medians:
            med_er, med_cs, _ = medians[d["key"]]
            if d["er"] < med_er / 2:
                d["flags"].append(f"engagement under half the {d['platform']} median")
            if d["er"] > med_er * 3:
                d["flags"].append(f"engagement over 3x the {d['platform']} median; ask for audience insights")
            if med_cs and d["comment_share"] is not None and d["comment_share"] < med_cs / 3:
                d["flags"].append(f"far fewer comments per like than other {d['platform']} creators here; ask for audience insights")
        if d["sponsored"] is not None and d["sponsored"] > 50:
            d["flags"].append("more than half of recent posts are sponsored")

    for d in data:
        share = d["vals"]["top_country_pct"]
        if d["country"] and share is None:
            d["flags"].append(f"top country is {d['country']} but its share is missing; ask for the media kit")
        if a.market:
            if not d["country"]:
                d["flags"].append("audience country unknown; ask for the media kit")
            elif d["country"].lower() != a.market.lower():
                d["flags"].append(f"top audience country is {d['country']}, not {a.market}")
            elif a.min_share is not None and share is not None and share < a.min_share:
                d["flags"].append(f"{a.market} is {share:.0f}% of the audience, under the {a.min_share:.0f}% minimum")

    print("| Handle | Platform | Followers | Engagement | Comments per 100 likes | Views vs followers | Sponsored | Top country |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for d in data:
        if "er" not in d:
            print(f"| {d['handle']} | {d['platform']} | n/a | n/a | n/a | n/a | n/a | {d['country'] or 'n/a'} |")
            continue
        cs = "n/a" if d["comment_share"] is None else f"{d['comment_share']:.1f}"
        top = (f"{d['country']} {d['country_pct']:.0f}%" if d["country"] and d["country_pct"] is not None
               else (d["country"] or "n/a"))
        print(f"| {d['handle']} | {d['platform']} | {d['followers']:,.0f} | {pct(d['er'])} | {cs} | "
              f"{pct(d['view_rate'])} | {pct(d['sponsored'])} | {top} |")

    print()
    for key, group in sorted(groups.items()):
        label = group[0]["platform"]
        if key in medians:
            print(f"- {label} median engagement: {medians[key][0]:.1f}% ({medians[key][2]} creators)")
        else:
            print(f"- {label}: only {len(group)} creator(s), not enough to compare engagement. "
                  f"Judge these on content and audience, or add more {label} creators.")

    print("\n**Flags**\n")
    lines = [f"- {d['handle']}: {fl}" for d in data for fl in d["flags"]]
    print("\n".join(lines) if lines else "- None")


if __name__ == "__main__":
    main()
