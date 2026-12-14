# Daily update routine (all competitions in this repository)

Competitions: seriea, bundesliga, ligue1 (more will be added as new folders + scripts/make_<comp>.py).
Each `scripts/make_<comp>.py` holds that competition's data (CLUBS, COLOUR, CITY, TABLE, AS_OF, FIX,
TBC_RAW, RESULTS, BEFORE, DETAILS, H2H, SEASON) and rebuilds `<comp>/<comp>.ics`, `<comp>/teams/*.ics`
and `<comp>/index.html`.

For EACH competition:

## 1. Results
For each match in FIX dated today or earlier and not in RESULTS:
- Look up score, half-time, goals (minute, club code, scorer, assist), cards, subs, stats, player of the
  match, attendance, referee. Never guess a player's club; leave it blank if unsure.
- `BEFORE[(date, home, away)] = ("<date>, before HOME vs AWAY", dict(TABLE))`
- `RESULTS[(date, home, away)] = ("H-A", <table after the match>)`; `DETAILS[...] = dict(...)`
- Update `TABLE` from the official league table and `AS_OF`.
- A match that was postponed: change its date in FIX (or move it to TBC_RAW until rescheduled).

## 2. Head to head (always, after every match)
Every club's next match must have head to head. For each one missing from H2H, add the last 5
competitive meetings you can verify (all competitions, most recent first):
`H2H[frozenset({"A", "B"})] = [("DD Mon YYYY", home, hg, ag, away, "Competition"), ...]`

## 3. Kick-off times (Mondays, and daily near the end of the dated schedule)
When the league confirms a matchday's times, move those matches from TBC_RAW into FIX with the exact
date and UTC time (FIX overrides TBC_RAW). New season: same files and links, update CLUBS/COLOUR/CITY
for promoted clubs, reset TABLE, change SEASON.

## 4. Publish
`git add -A && git commit -m "<summary>" && git push origin main`, then check the pages.
