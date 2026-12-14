# ⚽ Football Calendars: Your Club, Your Phone

Auto-updating phone calendars for more leagues, with the same features as the ISL, LaLiga, Premier League and Champions League calendars: tick your club, kit colours in every title, the two-team table and last-5 head to head before your club's next match, a full match report and table after it.

| Competition | Page (pick your club & subscribe) |
|---|---|
| 🇮🇹 Serie A | https://sultan-gaming.github.io/football-calendars/seriea/ |
| 🇩🇪 Bundesliga | https://sultan-gaming.github.io/football-calendars/bundesliga/ |
| 🇫🇷 Ligue 1 | https://sultan-gaming.github.io/football-calendars/ligue1/ |
| 🔍 Any club, every competition | https://sultan-gaming.github.io/football-calendars/clubs/ |

> ✅ **Add it once — that's it.** The same link keeps working every season. Kick-off times and next season's fixtures appear automatically. Each page shows the league's local time; your calendar uses your phone's time zone.

## 📁 Layout

```
football-calendars/
├── index.html                  ← list of all competitions
├── <league>/index.html         ← page with club checkboxes (seriea, bundesliga, ligue1)
├── <league>/<league>.ics       ← all matches
├── <league>/teams/<CLUB>.ics   ← one calendar per club
├── scripts/make_<league>.py    ← data + builder for each league
└── docs/UPDATING.md            ← daily update routine
```

Rebuild a league with `python3 scripts/make_<league>.py`. Keep folder and file names: the subscribe links depend on them.

<sub>Unofficial fan-made calendars, not affiliated with any league or club.</sub>

ISL, LaLiga, Premier League and Champions League moved here from their own repositories (Dec 2026). Their old links still work: pages redirect, and calendar feeds are mirrored by `scripts/mirror_old_links.sh`.
