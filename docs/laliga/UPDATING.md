# After-matchday update routine (LaLiga)

Everything lives in `scripts/make_laliga.py`. Run `python3 scripts/make_laliga.py` to rebuild
`laliga.ics`, `teams/*.ics` and `index.html` in the `laliga/` folder.

## 1. Results (every day)
For each match in FIX or FIX_TBC dated today or earlier and not in RESULTS:
- Look up score, half-time, goals (minute, club code, scorer, assist), cards, subs, stats,
  player of the match, attendance, referee. Never guess a player's club; leave it blank if unsure.
- `BEFORE[(date, home, away)] = ("<date>, before HOME vs AWAY", dict(TABLE))`
- `RESULTS[(date, home, away)] = ("H-A", <table after the match>)`; `DETAILS[...] = dict(...)`
- Update `TABLE` from the official LaLiga standings and `AS_OF`.

## 2. Head to head (always, every day)
Every club's next match must have head to head. For each one that has no H2H entry yet, add the last 5 competitive meetings:
`H2H[frozenset({"A", "B"})] = [("DD Mon YYYY", home, hg, ag, away, "LaLiga"), ...]`

## 3. Kick-off times & schedule changes (Mondays, and daily near the end of the season)
- When LaLiga confirms a matchday's times, move those matches from TBC_RAW/FIX_TBC into FIX
  with the exact date and UTC time (FIX entries override TBC_RAW automatically).
- Postponed / rescheduled matches: change their date/time in FIX.
- Matchday 23 lists 8 of 10 on purpose: Barcelona v Atlético and Real Sociedad v Real Madrid were already played on 2 Dec 2026.
- New season: start a fresh season in the same files (keep file names and links),
  reset TABLE, update CLUBS/COLOUR/CITY for promoted clubs, and change SEASON.

## 4. Publish
`git add -A && git commit -m "<summary>" && git push origin main`, then check the page.
