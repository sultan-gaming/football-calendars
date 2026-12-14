# After-matchweek update routine (Premier League)

Everything lives in `scripts/make_epl.py`. Run `python3 scripts/make_epl.py` to rebuild
`epl.ics`, `teams/*.ics` and `index.html` in the `epl/` folder.

## 1. Results (every day)
For each match in FIX or FIX_TBC dated today or earlier and not in RESULTS:
- Look up score, half-time, goals (minute, club code, scorer, assist), cards, subs, stats,
  player of the match, attendance, referee. Never guess a player's club; leave it blank if unsure.
- `BEFORE[(date, home, away)] = ("<date>, before HOME vs AWAY", dict(TABLE))`
- `RESULTS[(date, home, away)] = ("H-A", <table after the match>)`; `DETAILS[...] = dict(...)`
- Update `TABLE` from the official Premier League table and `AS_OF`.

## 2. Head to head (always, every day)
Every club's next match must have head to head. For each one that has no H2H entry yet, add the last 5 competitive meetings:
`H2H[frozenset({"A", "B"})] = [("DD Mon YYYY", home, hg, ag, away, "Premier League"), ...]`

## 3. Kick-off times & schedule changes (Mondays, and daily near the end of the season)
- When the Premier League confirms TV selections (kick-off times, and any move to Sunday/Monday), move those matches from TBC_RAW/FIX_TBC into FIX
  with the exact date and UTC time (FIX entries override TBC_RAW automatically).
- Postponed / rescheduled matches: change their date/time in FIX.
- Matches moved for cup ties (FA Cup, League Cup, Europe): update the date, or move to TBC_RAW until rescheduled.
- New season: start a fresh season in the same files (keep file names and links),
  reset TABLE, update CLUBS/COLOUR/CITY for the 3 promoted clubs, and change SEASON.

## 4. Publish
`git add -A && git commit -m "<summary>" && git push origin main`, then check the page.
