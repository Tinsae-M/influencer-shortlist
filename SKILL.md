---
name: influencer-shortlist
description: Score a list of creators against a brand brief and turn it into a shortlist with evidence. A script works out engagement, sponsored share and audience flags; the skill checks fit, brand safety and the brief's no go rules, then gives each creator a verdict. Use when someone shares a creator list and a brief and asks who to work with.
---

# influencer-shortlist

influencer-shortlist turns a creator list and a brand brief into a shortlist you can defend.

## Before you start

You need two things:

1. **The brief.** Brand, market, audience, goal, budget limits, must haves and no go rules. `examples/brief.md` shows the format. If there are no no go rules, ask for them once; they matter most.
2. **The creators.** A CSV with the columns in `examples/creators.csv`. The numbers should be public numbers from each creator's recent posts, or from a media kit they sent. Add a `recent_content` column with a short, factual note on what they've posted lately.

Only use public information or information the creator shared with you. Never look up personal details about a creator, and never contact anyone.

## Step 1: Do the maths with the script

Run:

```
python3 scripts/score.py <path to the CSV> --market "<market from the brief>"
```

Use the table and flags exactly as printed. **Never calculate engagement yourself**, and never change a number. Flags compare creators with others on the same platform in this list, not with an industry benchmark; say so if you mention them.

## Step 2: Check each creator against the brief

For every creator, work through these in order:

1. **No go rules first.** If any no go rule is broken, the verdict is Skip (or Not now, if the rule is about timing, such as "no rival promotion in the last 30 days"). Quote the note that broke it.
2. **Hard limits.** Budget or size limits from the brief (for example, follower caps).
3. **Fit.** Does their content match the must haves? Use the `recent_content` note, not the handle.
4. **Audience.** Is their top country the brief's market, and what share?
5. **Engagement health.** Use the script's numbers and flags. A flag means "check", not "fake". Say what to check, for example "ask for a screenshot of their audience insights".

## Step 3: Give a verdict

| Verdict | Means |
| --- | --- |
| Shortlist | Fits the brief, no no go rules broken, no open flags |
| Maybe | Fits, but a flag needs checking first. Say exactly what to check |
| Not now | Fits, but a timing rule blocks them today. Say when to revisit |
| Skip | Breaks a no go rule or a hard limit, or doesn't fit |

Rules:

- **Every verdict has a reason** in one or two sentences, with the number or note behind it.
- **Don't fill gaps.** Missing data is "unknown", and unknown audience country means Maybe at best.
- **Don't judge people.** Judge content and numbers against the brief only. No comments on looks, personality or private life.
- **Respect the count.** If the brief asks for 3, recommend 3 and name the backups.

## Step 4: Hand over

Fill in `templates/shortlist.md`, save it as `shortlist.md` in the user's folder, and show the recommended creators in chat.

Never contact, follow, message or brief any creator. The user does that.
