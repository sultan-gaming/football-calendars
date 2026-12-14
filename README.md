# ⚽ Football Calendars: Your Club, Your Phone

Auto-updating football calendars for your phone (iPhone, Android, Google, Outlook). Pick your club and subscribe once. Every match then shows up in your calendar and stays up to date.

**👉 Start here: https://sultan-gaming.github.io/football-calendars/**

## ✨ What you get

- **Your clubs only**: tick one or more clubs, or take the whole competition.
- **Kit colours in every title**, e.g. `💛💙 KBFC vs PFC 🧡🖤 - ISL (Wk 10)`.
- **Before your next match**: the two-team table and the last 5 head-to-head meetings.
- **After every match**: score, scorers, cards, subs, stats and the updated full table.
- **Always current**: kick-off times, postponements, cup draws and next season's fixtures appear automatically.
- **Clubs search**: find any club and see all its competitions in one place.

> ✅ **Add it once and that's it.** The same link keeps working every season. Each page shows the competition's local time; your calendar uses your phone's time zone.

## 🏆 Competitions

| | Competition | Page | Time shown |
|---|---|---|---|
| 🇮🇳 | Indian Super League | [isl](https://sultan-gaming.github.io/football-calendars/isl/) | India (IST) |
| 🏴󠁧󠁢󠁥󠁮󠁧󠁿 | Premier League | [epl](https://sultan-gaming.github.io/football-calendars/epl/) | UK |
| 🇪🇸 | LaLiga | [laliga](https://sultan-gaming.github.io/football-calendars/laliga/) | Spain |
| 🇮🇹 | Serie A | [seriea](https://sultan-gaming.github.io/football-calendars/seriea/) | Italy |
| 🇩🇪 | Bundesliga | [bundesliga](https://sultan-gaming.github.io/football-calendars/bundesliga/) | Germany |
| 🇫🇷 | Ligue 1 | [ligue1](https://sultan-gaming.github.io/football-calendars/ligue1/) | France |
| 🇸🇦 | Saudi Pro League | [spl](https://sultan-gaming.github.io/football-calendars/spl/) | Saudi Arabia |
| ⭐ | UEFA Champions League | [ucl](https://sultan-gaming.github.io/football-calendars/ucl/) | Central Europe |
| 🟠 | UEFA Europa League | [uel](https://sultan-gaming.github.io/football-calendars/uel/) | Central Europe |
| 🟢 | UEFA Conference League | [uecl](https://sultan-gaming.github.io/football-calendars/uecl/) | Central Europe |
| 🌏 | AFC Champions League Elite (West) | [aclw](https://sultan-gaming.github.io/football-calendars/aclw/) | Saudi Arabia |
| 🌏 | AFC Champions League Elite (East) | [acle](https://sultan-gaming.github.io/football-calendars/acle/) | Japan |
| 🌎 | Concacaf Champions Cup | [concacaf](https://sultan-gaming.github.io/football-calendars/concacaf/) | US Eastern |

**Cups**

| | Cup | Page |
|---|---|---|
| 🏴󠁧󠁢󠁥󠁮󠁧󠁿 | FA Cup | [facup](https://sultan-gaming.github.io/football-calendars/facup/) |
| 🇪🇸 | Copa del Rey | [copadelrey](https://sultan-gaming.github.io/football-calendars/copadelrey/) |
| 🇮🇹 | Coppa Italia | [coppaitalia](https://sultan-gaming.github.io/football-calendars/coppaitalia/) |
| 🇩🇪 | DFB-Pokal | [dfbpokal](https://sultan-gaming.github.io/football-calendars/dfbpokal/) |
| 🇫🇷 | Coupe de France | [coupedefrance](https://sultan-gaming.github.io/football-calendars/coupedefrance/) |
| 🇸🇦 | King's Cup | [kingscup](https://sultan-gaming.github.io/football-calendars/kingscup/) |
| 🇸🇦 | Saudi Super Cup | [supercup](https://sultan-gaming.github.io/football-calendars/supercup/) |

🔍 **Any club, every competition:** https://sultan-gaming.github.io/football-calendars/clubs/

## 📱 How to subscribe

1. Open a competition page and tick your club(s).
2. Tap **Subscribe** (iPhone / Mac), **Google** or **Outlook**.
3. Done. Updates arrive on their own, usually within a few hours.

## 📁 Layout

```
football-calendars/
├── index.html                    ← list of all competitions
├── <comp>/index.html             ← page with club checkboxes
├── <comp>/<comp>.ics             ← all matches of the competition
├── <comp>/teams/<CLUB>.ics       ← one calendar per club
├── clubs/index.html              ← search any club across competitions
├── scripts/make_<comp>.py        ← data + builder for each competition
├── scripts/make_clubs.py         ← builds the Clubs search page
└── docs/UPDATING.md (+ docs/<comp>/)  ← daily update routine
```

Rebuild a competition with `python3 scripts/make_<comp>.py`. Keep folder and file names as they are, because the subscribe links depend on them.

## 🔄 Updates

Daily scheduled updates add results, match reports, tables, head to head, confirmed kick-off times and cup draws, then rebuild and publish. The details are in [docs/UPDATING.md](docs/UPDATING.md).

<sub>Unofficial fan-made calendars, not affiliated with any league, federation or club.</sub>
