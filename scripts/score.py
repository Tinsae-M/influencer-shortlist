#!/usr/bin/env python3
"""Work out the engagement numbers for a list of creators and flag anything odd.

Usage:
    python3 scripts/score.py creators.csv --market "UAE"

The CSV needs these columns:
    handle, platform, followers, avg_likes, avg_comments, avg_views,
    posts_checked, sponsored_posts, top_country, top_country_pct

avg_views and the country columns can be empty if you don't have them.
Use public numbers from the creator's last posts, or from their media kit.

Every creator is compared with the median of THIS list, not with an
industry benchmark, so the flags mean "different from the others here".
Creators are compared within their own platform when the list has at
least 3 on that platform; otherwise with the whole list.
The script only does arithmetic. It never fills in a missing number.
"""

import argparse
import csv
import statistics
import sys


def num(value):
    value = (value or "").strip().replace(",", "").replace("%", "")
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return "bad"


def pct(value):
    return "n/a" if value is None else f"{value:.1f}%"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--market", default="", help="the country the brand is targeting")
    a = p.parse_args()

    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    needed = {"handle", "platform", "followers", "avg_likes", "avg_comments", "posts_checked", "sponsored_posts"}
    if not rows or not needed.issubset(rows[0].keys()):
        sys.exit("Missing columns. Needed: " + ", ".join(sorted(needed)))

    data = []
    for r in rows:
        vals = {k: num(r.get(k)) for k in ["followers", "avg_likes", "avg_comments", "avg_views",
                                            "posts_checked", "sponsored_posts", "top_country_pct"]}
        d = {"handle": r["handle"].strip(), "platform": r["platform"].strip(),
             "country": (r.get("top_country") or "").strip(), "flags": []}
        if "bad" in vals.values():
            d["flags"].append("a value is not a number; fix the CSV")
            data.append(d)
            continue
        fol, likes, comm = vals["followers"], vals["avg_likes"], vals["avg_comments"]
        if not fol or likes is None or comm is None:
            d["flags"].append("followers, likes or comments missing; can't score engagement")
            data.append(d)
            continue
        d["followers"] = fol
        d["er"] = (likes + comm) / fol * 100
        d["comment_share"] = comm / likes * 100 if likes else None
        d["view_rate"] = vals["avg_views"] / fol * 100 if vals["avg_views"] is not None else None
        checked, spon = vals["posts_checked"], vals["sponsored_posts"]
        d["sponsored"] = spon / checked * 100 if checked and spon is not None else None
        d["country_pct"] = vals["top_country_pct"]
        data.append(d)

    scored = [d for d in data if "er" in d]

    def medians(group):
        er = statistics.median([d["er"] for d in group]) if group else None
        cs = [d["comment_share"] for d in group if d["comment_share"] is not None]
        return er, (statistics.median(cs) if cs else None)

    overall = medians(scored)
    by_platform = {}
    for plat in {d["platform"] for d in scored}:
        group = [d for d in scored if d["platform"] == plat]
        by_platform[plat] = (medians(group), len(group)) if len(group) >= 3 else (overall, 0)

    for d in scored:
        (med_er, med_cs), n = by_platform[d["platform"]]
        d["compared_with"] = f"{d['platform']} median" if n else "whole list median"
        if med_er and d["er"] < med_er / 2:
            d["flags"].append(f"engagement under half the {d['compared_with']}")
        if med_er and d["er"] > med_er * 3:
            d["flags"].append(f"engagement over 3x the {d['compared_with']}; check it's real")
        if med_cs and d["comment_share"] is not None and d["comment_share"] < med_cs / 3:
            d["flags"].append("very few comments for the likes; check for bought likes")
        if d["sponsored"] is not None and d["sponsored"] > 50:
            d["flags"].append("more than half of recent posts are sponsored")
        if a.market:
            if not d["country"]:
                d["flags"].append("audience country unknown; ask for the media kit")
            elif d["country"].lower() != a.market.lower():
                d["flags"].append(f"top audience country is {d['country']}, not {a.market}")

    print("| Handle | Platform | Followers | Engagement | Comments per 100 likes | Views vs followers | Sponsored | Top country |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for d in data:
        if "er" not in d:
            print(f"| {d['handle']} | {d['platform']} | n/a | n/a | n/a | n/a | n/a | {d['country'] or 'n/a'} |")
            continue
        cs = "n/a" if d["comment_share"] is None else f"{d['comment_share']:.1f}"
        top = f"{d['country']} {d['country_pct']:.0f}%" if d["country"] and d["country_pct"] is not None else (d["country"] or "n/a")
        print(f"| {d['handle']} | {d['platform']} | {d['followers']:,.0f} | {pct(d['er'])} | {cs} | "
              f"{pct(d['view_rate'])} | {pct(d['sponsored'])} | {top} |")

    print()
    for plat, ((er, _), n) in sorted(by_platform.items()):
        if n:
            print(f"- {plat} median engagement: {er:.1f}% ({n} creators)")
        else:
            print(f"- {plat}: fewer than 3 creators, so compared with the whole list median")
    if overall[0] is not None:
        print(f"- Whole list median engagement: {overall[0]:.1f}%")
    print("\n**Flags**\n")
    any_flag = False
    for d in data:
        for fl in d["flags"]:
            print(f"- {d['handle']}: {fl}")
            any_flag = True
    if not any_flag:
        print("- None")


if __name__ == "__main__":
    main()
