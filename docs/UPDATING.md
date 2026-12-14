# Updating football-calendars (ONE repository for everything)

Every competition lives here: `scripts/make_<comp>.py` writes `<comp>/<comp>.ics`, `<comp>/teams/*.ics`
and `<comp>/index.html`. Competition-specific notes: `docs/isl/`, `docs/laliga/`, `docs/epl/`, `docs/ucl/`.
The Clubs search page is `scripts/make_clubs.py` -> `clubs/index.html`.

**After every rebuild, run `sh scripts/mirror_old_links.sh`.** ISL, LaLiga, Premier League and Champions League
used to live in their own repositories; people subscribed to those old links, so the script copies the fresh
feeds there. Never edit those old repositories by hand and never delete them.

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

## Cup pages (facup, copadelrey, coppaitalia, dfbpokal, coupedefrance, kingscup, supercup, concacaf)

These scripts are "cup mode": no league table (TABLE is all zeros and is never shown), titles use the round name
(e.g. `- FAC (Round 3)`), and `KNOCKOUT` holds all-day placeholders for later rounds (time `None`).
Every day:
1. Add results of finished ties to RESULTS (score string) and a short report in DETAILS. Leave the TABLE alone.
2. After each draw, add the new ties to FIX as `("YYYY-MM-DD", "HH:MM" UTC or None, HOME, AWAY, "Round name")`,
   add any new clubs to CLUBS/CITY/COLOUR (reuse the league page's full name and code so the Clubs search merges them),
   and remove the placeholder line for that round from KNOCKOUT.
3. When an exact date/time is published for a tie shown as all-day (None), set it (UTC).
4. Head to head for every club's next match (same as the leagues).
Known upcoming: Concacaf Champions Cup draw on 21 Dec 2026 (Round One 2–25 Feb); MLS Cup winner and one Caribbean club still to be added.
Coppa Italia round of 16 already played before this page existed: Inter 1-0 Genoa; Como v Cremonese and Juventus v Sassuolo (1–3 Dec) — add those results.
