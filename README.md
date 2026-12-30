# influencer-shortlist

A [Claude Code](https://claude.com/claude-code) skill that scores a list of creators against a brand brief and gives you a shortlist you can defend.

![influencer-shortlist turns a creator list and a brief into verdicts with reasons](assets/banner.png)

Give it a brief and a list of creators, and it will:

1. **Do the maths with a script:** engagement, comments per 100 likes, views against followers and how much of their feed is ads, compared only with other creators on the same platform (3 or more), never across platforms.
2. **Check every creator against the brief:** no go rules first, then size limits, content fit and audience share.
3. **Give a verdict with a reason:** shortlist, maybe, not now or skip, and exactly what to check before you reach out.

A big following isn't a fit. Every verdict points to the number or post behind it.

## Why this exists

Most creator lists are picked on follower count and a quick scroll. Then the brand finds out the audience is in the wrong country, half the feed is ads, or the creator promoted a competitor last week.

I've worked on influencer marketing for brands, and the checks are always the same. This skill runs them on every creator, the same way, and shows its working.

## See it work

The [`examples`](examples) folder runs influencer-shortlist for a made up sunscreen brand launching in the UAE:

- [`brief.md`](examples/brief.md): the brand brief, with its no go rules
- [`creators.csv`](examples/creators.csv): 8 made up creators going in
- [`shortlist.md`](examples/shortlist.md): the numbers, a verdict for each creator, and what to check next

## Requirements

- [Claude Code](https://claude.com/claude-code)
- A Claude account with access to Claude Code, which may need a paid plan. The skill itself is free under the MIT licence.
- Python 3. Check it's there by running `python3 --version`; it comes with macOS and most Linux systems
- A CSV of creators with public numbers from their recent posts or media kits

## Install

```bash
git clone https://github.com/Tinsae-M/influencer-shortlist.git ~/.claude/skills/influencer-shortlist
```

Already installed? Get the latest version with:

```bash
cd ~/.claude/skills/influencer-shortlist && git pull
```

Restart Claude Code and `/influencer-shortlist` is available as a slash command.

## Usage

In Claude Code:

```
/influencer-shortlist
```

Then give it the path to your brief and your creator CSV. It saves `shortlist.md` in your folder and shows the recommended creators.

### The CSV format

```
handle,platform,followers,avg_likes,avg_comments,avg_views,posts_checked,sponsored_posts,top_country,top_country_pct,niche,recent_content
@creator,Instagram,18400,920,64,15200,12,3,UAE,46,skincare,"Routine videos, one sunscreen comparison in November"
```

Views and audience country can be left empty if you don't have them; the skill will mark them as unknown.

You can also run the maths on its own:

```bash
python3 scripts/score.py "creators.csv" --market "UAE" --min-share 40
```

## Not using Claude Code?

Copy [`prompt.md`](prompt.md) into Claude, ChatGPT or any assistant, then paste your brief and creator list underneath. Check its maths table before you use it.

## How it decides

**No go rules first.** A creator who breaks one is skipped, however good the numbers look.

**Compared with the list, not the internet.** Flags mean "different from the other creators here on the same platform", not an industry benchmark. With fewer than 3 creators on a platform, it says there isn't enough to compare.

**Impossible numbers stop it.** Negative followers, more sponsored posts than posts checked, or an audience share over 100% stop the script before anything is scored.

**A flag means check, not fake.** High engagement can be real. The skill tells you what to ask for, such as an audience insights screenshot.

**Unknown stays unknown.** Missing numbers are never filled in.

**Content and numbers only.** No judging people on looks or private life.

Only use public information, or information a creator sent you. The skill never contacts anyone.

## Repo structure

```
influencer-shortlist/
├── SKILL.md                 # the skill prompt Claude Code reads
├── prompt.md                # the same instructions for any assistant
├── scripts/
│   └── score.py             # does the maths, flags anything odd
├── templates/
│   └── shortlist.md         # the layout every shortlist fills in
├── examples/
│   ├── brief.md             # sample brand brief
│   ├── creators.csv         # sample input: 8 made up creators
│   └── shortlist.md         # sample output
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).

Built by [Tinsae M.](https://github.com/Tinsae-M), Growth and Marketing Operations.
