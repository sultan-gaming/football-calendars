# After-match update routine

Run after each match day (scheduled checks at 16:15 GMT). Everything lives in `scripts/make_isl.py`.

## 1. Look up
- Final score, half-time score, goals (minute, team, scorer, assist), cards, substitutions,
  stats, player of the match, attendance, referee. Use the official ISL match centre first,
  then reliable live-score sites. **Never guess a player's team**: leave the team blank if unsure.
- Official standings: https://www.indiansuperleague.com/standings. If it hasn't counted the
  match yet, apply the result to the last official table and say so.

## 2. Update data in `scripts/make_isl.py` (in this order)
1. `BEFORE[(date, home, away)] = ("<date>, before HOME vs AWAY", {copy of current TABLE})`
2. `RESULTS[(date, home, away)] = ("H-A", <full table after the match>)`
3. `DETAILS[(date, home, away)] = dict(ht=..., goals=[...], cards=[...], subs=[...], stats={...},
   potm=..., attendance=..., referee=...)` (include only what was found)
4. `TABLE = {...}` new standings; `AS_OF = "<date>, after HOME x-y AWAY"`

## 3. Head to head for EVERY club's next match (always, every day)
- Every club's next match must have head to head (the page and each club's calendar show it
  when that club is ticked). For each one missing from H2H, find the last 5 competitive meetings between the two clubs (all competitions,
  most recent first) and add:
  `H2H[frozenset({"A", "B"})] = [("DD Mon YYYY", home, hg, ag, away, "ISL"), ...]`
- If they have met fewer than 5 times, list what exists; the text notes it automatically.
  If they have never met, use an empty list `[]`.

## 4. Build and publish
```
python3 scripts/make_isl.py  # writes isl.ics, teams/*.ics + index.html in the `isl/` folder
git add -A && git commit -m "<result summary>" && git push origin main
```
Wait ~1 minute, then check https://sultan-gaming.github.io/football-calendars/isl/?v=<n>.

## 5. Tell the user
Result(s) · full 13-team table · next match two-team table with head to head.

## What each event shows
| Event | Calendar notes | Preview page |
|---|---|---|
| Finished | Match report + full table | **Before match** (2-team table) and **After match** (report + full table) |
| Next match | 2-team table + head to head | Same |
| Later | Title, time, venue only | Same |
