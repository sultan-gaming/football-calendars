# After-matchday update routine (Champions League)

Everything lives in `scripts/make_ucl.py`. Run `python3 scripts/make_ucl.py` to rebuild
`ucl.ics`, `teams/*.ics` and `index.html` in the `ucl/` folder.

## 1. Results (every day there were matches)
For each match in FIX dated today or earlier and not in RESULTS:
- Look up score, half-time, goals (minute, club code, scorer, assist), cards, subs, stats,
  player of the match, attendance, referee. Never guess a player's club; leave it blank if unsure.
- `BEFORE[(date, home, away)] = ("<date>, before HOME vs AWAY", dict(TABLE))`
- `RESULTS[(date, home, away)] = ("H-A", <table after the match>)`; `DETAILS[...] = dict(...)`
- Update `TABLE` from the official league phase table and `AS_OF` (league phase only).

## 2. Head to head (always, after every match)
Every club's next match must have head to head. For each one missing from H2H, add the last 5
competitive meetings (all competitions, most recent first) that you can verify:
`H2H[frozenset({"A", "B"})] = [("DD Mon YYYY", home, hg, ag, away, "UCL"), ...]`

## 3. Knockouts & schedule
- After the knockout play-off draw (29 Jan 2027) and the round of 16 draw (26 Feb 2027): add each
  tie's two legs to FIX with exact UTC kick-off times (title "<colours> HOME vs AWAY <colours> - UCL (KO)"),
  and remove the matching KNOCKOUT placeholders once every tie of that round is in FIX.
- Eliminated clubs keep their feed (it simply has no more matches).
- New season: start fresh in the same files (keep file names and links), update CLUBS/COLOUR/CITY for
  the new 36 clubs, reset TABLE, change SEASON.

## 4. Publish
`git add -A && git commit -m "<summary>" && git push origin main`, then check the page.
