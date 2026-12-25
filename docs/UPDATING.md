# Updating football-calendars (ONE repository for everything)

Every competition lives here: `scripts/make_<comp>.py` writes `<comp>/<comp>.ics`, `<comp>/teams/*.ics`
and `<comp>/index.html`. Competition-specific notes: `docs/isl/`, `docs/laliga/`, `docs/epl/`, `docs/ucl/`.
The Clubs search page is `scripts/make_clubs.py` -> `clubs/index.html`.

ISL, LaLiga, Premier League and Champions League used to have their own repositories; those were deleted (Dec 2026). Everything is here now.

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
Concacaf Champions Cup: Round One ties and times are in; each Round of 16 placeholder in KNOCKOUT lists the clubs that can reach it, so it only shows in their feeds. After each Round One 2nd leg, turn it into real FIX rows. ESPN covers it (slug concacaf.champions).
Coppa Italia round of 16 already played before this page existed: Inter 1-0 Genoa; Como v Cremonese and Juventus v Sassuolo (1–3 Dec) — add those results.

## MLS (mls)

League mode with two conference tables: `TABLE` holds all 30 clubs, positions count within `EAST` / `WEST`.
The last field of a `FIX` row is `"East"` / `"West"`, or the round name for a playoff tie (its feed id then gets `-po`,
so a playoff rematch does not overwrite the regular-season match). ESPN slug `usa.1`. FIX dates are UTC; the page groups
by US Eastern day. Two kick-offs were still TBC on 25 Dec 2026: MTL v DC (7 Mar) and SD v POR (11 Apr).
Playoff dates were not published yet; MLS Cup is on the weekend of 29–31 May 2027. The 2027-28 season starts July 2027.
There is no `img/logos/mls.svg` yet: when one is added, put `mls` in `share.LOGO_SLUGS`.

## Share button and link previews

Every page (home, clubs and each competition) uses the same share buttons and link
preview from `scripts/share.py`:

- `share.head(slug)` adds the Open Graph tags, so a link pasted in WhatsApp, iMessage,
  Telegram, X or Facebook shows the page title, a short description and a picture.
- `share.bar(slug)` and `share.script(slug)` add **📤 Share** (the phone's share sheet),
  **💬 WhatsApp** and **🔗 Copy link**. On every page they share the same common link: the
  home page, with the message in `COMMON_TEXT` (main leagues plus what you get). The home
  preview picture (`img/share/home.jpg`) is drawn from `scripts/share_home.html` with headless
  Chrome (`python3 scripts/share.py --home`) over a floodlit stadium photo licensed free from
  Adobe Stock (`img/share/stadium.jpg`, asset 239375308); it shows only the main leagues, with their
  logos from `img/logos/` (SVGs from github.com/JoseArroyave/football-logos).
- Preview pictures are `img/share/<slug>.png` (1200×630). Redraw them with
  `python3 scripts/share.py`, then bump `IMG_VERSION` in that file and rebuild the pages so
  apps fetch the new picture. WhatsApp caches a link's preview, so changes can take a while.
- Competition logos: `img/logos/<slug>.svg`. Every generator passes its finished page through
  `share.finish(page, slug)`, which puts the logo in the title and tab bar and ends the footer with
  the common line "Unofficial fan site, not affiliated with any league or club. Logos and names
  belong to their owners." A new competition also needs its slug in `share.LOGO_SLUGS` and a logo file.
- A new competition needs one line in `PAGES` in `scripts/share.py`, then the three calls
  in its generator (copy any existing `make_<comp>.py`).
- The root `index.html` is edited by hand; its share tags were inserted with the same helpers.
