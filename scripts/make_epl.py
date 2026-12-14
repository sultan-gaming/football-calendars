"""Premier League auto-updating calendar.

Builds (in the repository root):
  epl.ics             all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (UK time)

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "epl")
SITE = "sultan-gaming.github.io/football-calendars/epl"
LONDON = ZoneInfo("Europe/London")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ARS": "Arsenal", "AVL": "Aston Villa", "BOU": "AFC Bournemouth", "BRE": "Brentford",
    "BHA": "Brighton & Hove Albion", "CHE": "Chelsea", "COV": "Coventry City",
    "CRY": "Crystal Palace", "EVE": "Everton", "FUL": "Fulham", "HUL": "Hull City",
    "IPS": "Ipswich Town", "LEE": "Leeds United", "LIV": "Liverpool", "MCI": "Manchester City",
    "MUN": "Manchester United", "NEW": "Newcastle United", "NFO": "Nottingham Forest",
    "SUN": "Sunderland", "TOT": "Tottenham Hotspur",
}
CITY = {  # home ground (used as the event location)
    "ARS": "Emirates Stadium, London", "AVL": "Villa Park, Birmingham",
    "BOU": "Vitality Stadium, Bournemouth", "BRE": "Gtech Community Stadium, London",
    "BHA": "Amex Stadium, Brighton", "CHE": "Stamford Bridge, London",
    "COV": "Coventry Building Society Arena, Coventry", "CRY": "Selhurst Park, London",
    "EVE": "Hill Dickinson Stadium, Liverpool", "FUL": "Craven Cottage, London",
    "HUL": "MKM Stadium, Hull", "IPS": "Portman Road, Ipswich", "LEE": "Elland Road, Leeds",
    "LIV": "Anfield, Liverpool", "MCI": "Etihad Stadium, Manchester",
    "MUN": "Old Trafford, Manchester", "NEW": "St James' Park, Newcastle",
    "NFO": "City Ground, Nottingham", "SUN": "Stadium of Light, Sunderland",
    "TOT": "Tottenham Hotspur Stadium, London",
}
COLOUR = {  # home shirts as heart emoji (closest colours)
    "ARS": "❤️🤍", "AVL": "❤️🩵", "BOU": "🖤❤️", "BRE": "🤍❤️", "BHA": "💙🤍",
    "CHE": "💙💙", "COV": "🩵🩵", "CRY": "❤️💙", "EVE": "💙🤍", "FUL": "🤍🖤",
    "HUL": "🧡🖤", "IPS": "💙🤍", "LEE": "🤍🤍", "LIV": "❤️❤️", "MCI": "🩵🤍",
    "MUN": "❤️🖤", "NEW": "🖤🤍", "NFO": "❤️🤍", "SUN": "❤️🤍", "TOT": "🤍💙",
}

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official Premier League table
AS_OF = "14 Dec 2026, after Sunday's matches (Hull v Spurs to play)"
TABLE = {
    "ARS": (1, 15, 10, 4, 1, 13, 34), "MCI": (2, 15, 8, 4, 3, 10, 28),
    "BHA": (3, 15, 8, 3, 4, 17, 27), "LIV": (4, 15, 7, 5, 3, 6, 26),
    "BRE": (5, 15, 6, 7, 2, 15, 25), "LEE": (6, 15, 6, 6, 3, 7, 24),
    "CHE": (7, 15, 7, 2, 6, 3, 23), "AVL": (8, 15, 5, 7, 3, 4, 22),
    "NEW": (9, 15, 6, 4, 5, 1, 22), "BOU": (10, 15, 6, 4, 5, 0, 22),
    "HUL": (11, 14, 5, 6, 3, 5, 21), "TOT": (12, 14, 5, 5, 4, 3, 20),
    "EVE": (13, 15, 4, 6, 5, -4, 18), "NFO": (14, 15, 3, 6, 6, -5, 15),
    "COV": (15, 15, 5, 0, 10, -17, 15), "FUL": (16, 15, 2, 7, 6, -5, 13),
    "SUN": (17, 15, 3, 4, 8, -11, 13), "IPS": (18, 15, 3, 3, 9, -13, 12),
    "MUN": (19, 15, 2, 5, 8, -13, 11), "CRY": (20, 15, 3, 2, 10, -16, 11),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the Premier League sets the time (TV picks).
FIX = [
    ("2026-12-14", "20:00", "HUL", "TOT", 15),
    ("2026-12-19", "12:30", "BRE", "NEW", 16),
    ("2026-12-19", "15:00", "BOU", "COV", 16),
    ("2026-12-19", "15:00", "LEE", "FUL", 16),
    ("2026-12-19", "15:00", "MCI", "HUL", 16),
    ("2026-12-19", "17:30", "LIV", "TOT", 16),
    ("2026-12-20", "14:00", "BHA", "IPS", 16),
    ("2026-12-20", "14:00", "NFO", "EVE", 16),
    ("2026-12-20", "14:00", "SUN", "CRY", 16),
    ("2026-12-20", "16:30", "ARS", "MUN", 16),
    ("2026-12-21", "20:00", "CHE", "AVL", 16),
    ("2026-12-26", "12:30", "AVL", "LEE", 17),
    ("2026-12-26", "15:00", "EVE", "SUN", 17),
    ("2026-12-26", "15:00", "FUL", "BHA", 17),
    ("2026-12-26", "15:00", "IPS", "BRE", 17),
    ("2026-12-26", "15:00", "TOT", "BOU", 17),
    ("2026-12-26", "17:30", "HUL", "LIV", 17),
    ("2026-12-26", "20:00", "NEW", "MCI", 17),
    ("2026-12-27", "14:00", "COV", "CHE", 17),
    ("2026-12-27", "16:30", "MUN", "NFO", 17),
    ("2026-12-27", "19:00", "CRY", "ARS", 17),
    ("2026-12-29", "19:30", "HUL", "LEE", 18),
    ("2026-12-29", "19:30", "TOT", "BHA", 18),
    ("2026-12-29", "20:15", "EVE", "MCI", 18),
    ("2026-12-30", "19:30", "COV", "BRE", 18),
    ("2026-12-30", "19:30", "CRY", "BOU", 18),
    ("2026-12-30", "19:30", "FUL", "ARS", 18),
    ("2026-12-30", "19:30", "MUN", "SUN", 18),
    ("2026-12-30", "19:30", "NEW", "NFO", 18),
    ("2026-12-30", "20:15", "AVL", "LIV", 18),
    ("2026-12-30", "20:15", "IPS", "CHE", 18),
    ("2027-01-01", "20:00", "LEE", "EVE", 19),
    ("2027-01-02", "12:30", "BHA", "MUN", 19),
    ("2027-01-02", "15:00", "ARS", "IPS", 19),
    ("2027-01-02", "15:00", "BRE", "CRY", 19),
    ("2027-01-02", "15:00", "LIV", "COV", 19),
    ("2027-01-02", "15:00", "NFO", "FUL", 19),
    ("2027-01-02", "15:00", "SUN", "HUL", 19),
    ("2027-01-02", "17:30", "BOU", "AVL", 19),
    ("2027-01-03", "14:00", "CHE", "NEW", 19),
    ("2027-01-03", "16:30", "MCI", "TOT", 19),
    ("2027-01-05", "19:30", "ARS", "BRE", 20),
    ("2027-01-05", "19:30", "BHA", "BOU", 20),
    ("2027-01-05", "19:30", "EVE", "AVL", 20),
    ("2027-01-05", "19:30", "NFO", "HUL", 20),
    ("2027-01-05", "20:15", "SUN", "LIV", 20),
    ("2027-01-06", "19:30", "CRY", "CHE", 20),
    ("2027-01-06", "19:30", "FUL", "TOT", 20),
    ("2027-01-06", "19:30", "IPS", "COV", 20),
    ("2027-01-06", "20:15", "LEE", "MCI", 20),
    ("2027-01-07", "20:00", "MUN", "NEW", 20),
    ("2027-01-16", "12:30", "COV", "EVE", 21),
    ("2027-01-16", "15:00", "CHE", "SUN", 21),
    ("2027-01-16", "15:00", "HUL", "ARS", 21),
    ("2027-01-16", "15:00", "LIV", "CRY", 21),
    ("2027-01-16", "15:00", "MCI", "NFO", 21),
    ("2027-01-16", "15:00", "NEW", "FUL", 21),
    ("2027-01-16", "17:30", "AVL", "MUN", 21),
    ("2027-01-17", "14:00", "BOU", "IPS", 21),
    ("2027-01-17", "16:30", "TOT", "LEE", 21),
    ("2027-01-18", "20:00", "BRE", "BHA", 21),
    ("2027-01-23", "15:00", "FUL", "AVL", 22),
    ("2027-01-23", "15:00", "IPS", "HUL", 22),
    ("2027-01-23", "17:30", "ARS", "NEW", 22),
    ("2027-01-23", "20:00", "BHA", "MCI", 22),
    ("2027-01-24", "14:00", "CRY", "TOT", 22),
    ("2027-01-24", "14:00", "EVE", "BRE", 22),
    ("2027-01-24", "14:00", "NFO", "BOU", 22),
    ("2027-01-24", "14:00", "SUN", "COV", 22),
    ("2027-01-24", "16:30", "MUN", "LIV", 22),
    ("2027-01-25", "20:00", "LEE", "CHE", 22),
    ("2027-01-30", "12:30", "LIV", "EVE", 23),
    ("2027-01-30", "15:00", "AVL", "IPS", 23),
    ("2027-01-30", "15:00", "NEW", "BHA", 23),
    ("2027-01-30", "17:30", "CHE", "NFO", 23),
    ("2027-01-31", "14:00", "BOU", "FUL", 23),
    ("2027-01-31", "14:00", "COV", "LEE", 23),
    ("2027-01-31", "14:00", "HUL", "CRY", 23),
    ("2027-01-31", "14:00", "TOT", "SUN", 23),
    ("2027-01-31", "16:30", "MCI", "ARS", 23),
    ("2027-02-01", "20:00", "BRE", "MUN", 23),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {
    frozenset({"HUL", "TOT"}): [
        ("21 May 2017", "HUL", 1, 7, "TOT", "Premier League"),
        ("14 Dec 2016", "TOT", 3, 0, "HUL", "Premier League"),
        ("16 May 2015", "TOT", 2, 0, "HUL", "Premier League"),
        ("23 Nov 2014", "HUL", 1, 2, "TOT", "Premier League"),
        ("01 Feb 2014", "HUL", 1, 1, "TOT", "Premier League"),
    ],
}

TBC_RAW = """
2027-02-06|ARS|LIV|24 2027-02-06|BHA|HUL|24 2027-02-06|CRY|COV|24 2027-02-06|EVE|NEW|24 2027-02-06|FUL|MCI|24
2027-02-06|IPS|TOT|24 2027-02-06|LEE|BOU|24 2027-02-06|MUN|CHE|24 2027-02-06|NFO|BRE|24 2027-02-06|SUN|AVL|24
2027-02-10|AVL|BOU|25 2027-02-10|COV|LIV|25 2027-02-10|CRY|BRE|25 2027-02-10|EVE|LEE|25 2027-02-10|FUL|NFO|25
2027-02-10|HUL|SUN|25 2027-02-10|IPS|ARS|25 2027-02-10|MUN|BHA|25 2027-02-10|NEW|CHE|25 2027-02-10|TOT|MCI|25
2027-02-20|BOU|CRY|26 2027-02-20|ARS|FUL|26 2027-02-20|BRE|COV|26 2027-02-20|BHA|TOT|26 2027-02-20|CHE|IPS|26
2027-02-20|LEE|AVL|26 2027-02-20|LIV|HUL|26 2027-02-20|MCI|NEW|26 2027-02-20|NFO|MUN|26 2027-02-20|SUN|EVE|26
2027-02-27|AVL|CHE|27 2027-02-27|COV|BOU|27 2027-02-27|CRY|SUN|27 2027-02-27|EVE|NFO|27 2027-02-27|FUL|LEE|27
2027-02-27|HUL|MCI|27 2027-02-27|IPS|BHA|27 2027-02-27|MUN|ARS|27 2027-02-27|NEW|BRE|27 2027-02-27|TOT|LIV|27
2027-03-03|BOU|TOT|28 2027-03-03|ARS|CRY|28 2027-03-03|BRE|IPS|28 2027-03-03|BHA|FUL|28 2027-03-03|CHE|COV|28
2027-03-03|LEE|HUL|28 2027-03-03|LIV|AVL|28 2027-03-03|MCI|EVE|28 2027-03-03|NFO|NEW|28 2027-03-03|SUN|MUN|28
2027-03-13|BOU|NEW|29 2027-03-13|AVL|HUL|29 2027-03-13|CHE|ARS|29 2027-03-13|COV|MCI|29 2027-03-13|CRY|FUL|29
2027-03-13|LEE|BHA|29 2027-03-13|LIV|IPS|29 2027-03-13|MUN|EVE|29 2027-03-13|SUN|BRE|29 2027-03-13|TOT|NFO|29
2027-03-20|ARS|SUN|30 2027-03-20|BRE|BOU|30 2027-03-20|BHA|COV|30 2027-03-20|EVE|TOT|30 2027-03-20|FUL|LIV|30
2027-03-20|HUL|CHE|30 2027-03-20|IPS|CRY|30 2027-03-20|MCI|MUN|30 2027-03-20|NEW|LEE|30 2027-03-20|NFO|AVL|30
2027-04-10|BOU|MCI|31 2027-04-10|AVL|BHA|31 2027-04-10|CHE|FUL|31 2027-04-10|COV|ARS|31 2027-04-10|CRY|EVE|31
2027-04-10|LEE|NFO|31 2027-04-10|LIV|NEW|31 2027-04-10|MUN|HUL|31 2027-04-10|SUN|IPS|31 2027-04-10|TOT|BRE|31
2027-04-17|ARS|AVL|32 2027-04-17|BRE|LEE|32 2027-04-17|BHA|CHE|32 2027-04-17|EVE|BOU|32 2027-04-17|FUL|SUN|32
2027-04-17|HUL|COV|32 2027-04-17|IPS|MUN|32 2027-04-17|MCI|CRY|32 2027-04-17|NEW|TOT|32 2027-04-17|NFO|LIV|32
2027-04-24|BOU|ARS|33 2027-04-24|AVL|COV|33 2027-04-24|BRE|FUL|33 2027-04-24|CHE|MCI|33 2027-04-24|EVE|BHA|33
2027-04-24|LEE|LIV|33 2027-04-24|MUN|CRY|33 2027-04-24|NEW|IPS|33 2027-04-24|NFO|SUN|33 2027-04-24|TOT|HUL|33
2027-05-01|ARS|TOT|34 2027-05-01|BHA|NFO|34 2027-05-01|COV|MUN|34 2027-05-01|CRY|AVL|34 2027-05-01|FUL|EVE|34
2027-05-01|HUL|BOU|34 2027-05-01|IPS|LEE|34 2027-05-01|LIV|CHE|34 2027-05-01|MCI|BRE|34 2027-05-01|SUN|NEW|34
2027-05-08|BOU|MUN|35 2027-05-08|BRE|AVL|35 2027-05-08|BHA|SUN|35 2027-05-08|EVE|HUL|35 2027-05-08|FUL|IPS|35
2027-05-08|LEE|ARS|35 2027-05-08|MCI|LIV|35 2027-05-08|NEW|COV|35 2027-05-08|NFO|CRY|35 2027-05-08|TOT|CHE|35
2027-05-15|ARS|NFO|36 2027-05-15|AVL|NEW|36 2027-05-15|CHE|EVE|36 2027-05-15|COV|TOT|36 2027-05-15|CRY|BHA|36
2027-05-15|HUL|FUL|36 2027-05-15|IPS|MCI|36 2027-05-15|LIV|BRE|36 2027-05-15|MUN|LEE|36 2027-05-15|SUN|BOU|36
2027-05-23|BOU|CHE|37 2027-05-23|BRE|HUL|37 2027-05-23|BHA|LIV|37 2027-05-23|EVE|ARS|37 2027-05-23|FUL|COV|37
2027-05-23|LEE|SUN|37 2027-05-23|MCI|AVL|37 2027-05-23|NEW|CRY|37 2027-05-23|NFO|IPS|37 2027-05-23|TOT|MUN|37
2027-05-30|ARS|BHA|38 2027-05-30|AVL|TOT|38 2027-05-30|CHE|BRE|38 2027-05-30|COV|NFO|38 2027-05-30|CRY|LEE|38
2027-05-30|HUL|NEW|38 2027-05-30|IPS|EVE|38 2027-05-30|LIV|BOU|38 2027-05-30|MUN|FUL|38 2027-05-30|SUN|MCI|38
"""


def _load_tbc():
    for tok in TBC_RAW.split():
        d, h, a, md = tok.split("|")
        key = (d, h, a)
        if not any((f[0], f[2], f[3]) == key for f in FIX):
            FIX_TBC.append((d, None, h, a, int(md)))


_load_tbc()
ALL = sorted(FIX + FIX_TBC, key=lambda f: (f[0], f[1] or "99:99"))


# ---------------------------------------------------------------- text helpers
def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    out, cur = [], b""
    for ch in line:
        b = ch.encode()
        if len(cur) + len(b) > 73:
            out.append(cur.decode())
            cur = b""
        cur += b
    out.append(cur.decode())
    return "\r\n ".join(out)


def table_rows(table, teams):
    lines = ["Pos  Team    P  W  D  L   GD  Pts", "-" * 33]
    for t in sorted(teams, key=lambda t: table[t][0]):
        pos, p, w, d, l, gd, pts = table[t]
        lines.append(f"{pos:>3}  {t:<6} {p:>2} {w:>2} {d:>2} {l:>2}  {gd:>+3}  {pts:>3}")
    return lines


def h2h_text(a, b):
    games = H2H.get(frozenset({a, b}))
    if games is None:
        return ""
    games = games[:5]
    wa = sum(1 for _, h, hg, ag, aw, _c in games if (h == a and hg > ag) or (aw == a and ag > hg))
    wb = sum(1 for _, h, hg, ag, aw, _c in games if (h == b and hg > ag) or (aw == b and ag > hg))
    dr = len(games) - wa - wb
    pl = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    n = len(games)
    lines = [f"HEAD TO HEAD (last {n} meeting{'s' if n != 1 else ''})"]
    for d, h, hg, ag, aw, c in games:
        lines.append(f"  {d}  {h} {hg}-{ag} {aw}  ({c})")
    lines.append(f"  {a} {pl(wa, 'win')} · {pl(dr, 'draw')} · {b} {pl(wb, 'win')}")
    if n < 5:
        lines.append(f"  Only {n} competitive meeting{'s' if n != 1 else ''} so far.")
    return "\n".join(lines)


def two_team(h, a, table=None, asof=None, h2h=False):
    lines = table_rows(table or TABLE, [h, a]) + ["", f"Standings as of {asof or AS_OF}."]
    if h2h:
        t = h2h_text(h, a)
        if t:
            lines += ["", t]
    return "\n".join(lines)


def report(key, score):
    d = DETAILS.get(key, {})
    h, a = key[1], key[2]
    out = [f"FT: {h} {score} {a}" + (f"  (HT {d['ht']})" if d.get("ht") else "")]
    for title, rows, fmt in (
        ("GOALS", d.get("goals"), lambda r: f"{r[0]:>4}'  {r[1]:<5} {r[2]}" + (f" (assist: {r[3]})" if r[3] else "")),
        ("CARDS", d.get("cards"), lambda r: f"{r[0]:>4}'  {r[1]:<5} {r[2]} - {r[3]}"),
        ("SUBSTITUTIONS", d.get("subs"), lambda r: f"{r[0]:>4}'  {r[1]:<5} {r[2]} on, {r[3]} off"),
    ):
        if rows:
            out += ["", title] + [fmt(r) for r in rows]
    if d.get("stats"):
        out += ["", f"STATS            {h:>5} {a:>5}"]
        out += [f"{k:<16} {x:>5} {y:>5}" for k, (x, y) in d["stats"].items()]
    extra = [f"Player of the match: {d['potm']}" if d.get("potm") else "",
             f"Attendance: {d['attendance']}" if d.get("attendance") else "",
             f"Referee: {d['referee']}" if d.get("referee") else ""]
    extra = [e for e in extra if e]
    return "\n".join(out + ([""] + extra if extra else []))


def next_match(team=None):
    for f in ALL:
        if (f[0], f[2], f[3]) in RESULTS:
            continue
        if team is None or team in (f[2], f[3]):
            return f
    return None


def describe(f, team=None):
    """Finished: report + full table. Next match (of this feed): 2-team table + H2H. Others: nothing."""
    date, ko, h, a, md = f
    key = (date, h, a)
    if key in RESULTS:
        score, snap = RESULTS[key]
        return (report(key, score) + "\n\nFULL TABLE\n" + "\n".join(table_rows(snap, list(snap)))
                + f"\n\nFull Premier League table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed (TV selections). The date may also move to Sunday or Monday. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - PL (MW {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Premier League//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/London",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Premier League fixtures with standings, updated after each matchweek. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:epl-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
        if ko:
            st = datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M")
            out += [f"DTSTART:{st:%Y%m%dT%H%M%S}Z", f"DTEND:{st + timedelta(hours=2):%Y%m%dT%H%M%S}Z"]
        else:
            d0 = datetime.strptime(date, "%Y-%m-%d")
            out += [f"DTSTART;VALUE=DATE:{d0:%Y%m%d}", f"DTEND;VALUE=DATE:{d0 + timedelta(days=1):%Y%m%d}",
                    "TRANSP:TRANSPARENT"]
        out += [fold(f"SUMMARY:{esc(title(f))}"), fold(f"LOCATION:{esc(CITY[h])}")]
        desc = describe(f, team)
        if desc:
            out.append(fold(f"DESCRIPTION:{esc(desc)}"))
        out.append("END:VEVENT")
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


write("epl.ics", build_ics(ALL, "Premier League (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Premier League · {CLUBS[c]}", team=c))

# ---------------------------------------------------------------- preview page
def es_time(date, ko):
    if not ko:
        return None
    return datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(LONDON)


cards, last_month, last_day = [], None, None
nxt_all = next_match()
TEAM_NEXT = {}
for _c in CLUBS:
    _f = next_match(_c)
    if _f:
        TEAM_NEXT[_c] = (_f[0], _f[2], _f[3])
for f in ALL:
    date, ko, h, a, md = f
    key = (date, h, a)
    t = es_time(date, ko)
    d = datetime.strptime(date, "%Y-%m-%d")
    month = d.strftime("%B %Y")
    if month != last_month:
        cards.append(f'<h2 class="mo" data-month="{month}">{month}</h2>')
        last_month = month
    if date != last_day:
        cards.append(f'<div class="day" data-day="{date}">{d.strftime("%a %d %b")}</div>')
        last_day = date
    nx_for = []
    if key in RESULTS:
        tag = '<span class="tag done">Finished</span>'
        bt = BEFORE.get(key)
        notes = ((f'<details open><summary>Before match</summary><pre>{_h.escape(two_team(h, a, bt[1], bt[0]))}</pre></details>' if bt else "")
                 + f'<details open><summary>After match</summary><pre>{_h.escape(describe(f))}</pre></details>')
    else:
        nx_for = [c for c, k in TEAM_NEXT.items() if k == key]
        if nxt_all and (nxt_all[0], nxt_all[2], nxt_all[3]) == key:
            nx_for.append("ALL")
        tag = '<span class="tag next nxt">Next match</span>' if nx_for else ""
        body = two_team(h, a, h2h=True)
        notes = f'<details class="nxd"><summary>Table{" · head to head" if frozenset({h, a}) in H2H else ""}</summary><pre>{_h.escape(body)}</pre></details>'
    tm = (f"{t:%H:%M}<br><span>{t + timedelta(hours=2):%H:%M}</span>" if t else "TBC")
    cards.append(
        f'<div class="ev" data-t="{h} {a}" data-when="{date} {ko or '99:99'}" data-next="{" ".join(nx_for)}"><div class="t">{tm}</div>'
        f'<div class="b">{tag}<div class="n">{_h.escape(title(f))}</div>'
        f'<div class="v">📍 {_h.escape(CITY[h])}</div>{notes}</div></div>')

pick = "".join(
    f'<label class="ck"><input type="checkbox" value="{c}"><span>{COLOUR[c]} {_h.escape(CLUBS[c])}</span></label>'
    for c in sorted(CLUBS, key=lambda c: CLUBS[c]))
full_rows = "".join(
    f"<tr><td>{TABLE[c][0]}</td><td>{COLOUR[c]} {c}</td>" + "".join(f"<td>{v}</td>" for v in TABLE[c][1:5])
    + f"<td>{TABLE[c][5]:+d}</td><td><b>{TABLE[c][6]}</b></td></tr>"
    for c in sorted(TABLE, key=lambda c: TABLE[c][0]))
updated = datetime.now(timezone.utc).astimezone(LONDON).strftime("%d %b %Y, %H:%M %Z")
SHARE_PAGE = f"https://{SITE}/"
SHARE_TEXT = ("⚽ Premier League calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchweek. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Premier League {SEASON} calendar</title>
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#3d195b;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#b98cf0;--pre:#262626}}}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 -apple-system,system-ui,sans-serif;background:var(--bg);color:var(--tx)}}
main{{max-width:600px;margin:auto;padding:20px 14px 40px}}h1{{font-size:22px;margin:0 0 4px}}h2{{font-size:17px;margin:24px 0 4px}}
.sub{{color:var(--mu);font-size:13px;margin:0 0 12px}}
.box{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px;margin:12px 0}}
.q{{font-weight:700;margin:0 0 8px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:6px}}
.ck{{display:flex;gap:8px;align-items:center;font-size:14px;padding:6px 8px;border:1px solid var(--bd);border-radius:8px;cursor:pointer}}
.ck input{{width:18px;height:18px;accent-color:var(--ac)}}
.row{{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}}
.btn{{display:inline-block;padding:8px 12px;border-radius:10px;background:var(--ac);color:#fff;text-decoration:none;font-weight:600;font-size:13px;border:0;font-family:inherit;cursor:pointer}}
.btn.alt{{background:transparent;color:var(--ac);border:1px solid var(--ac)}}
.subrow{{border-top:1px solid var(--bd);padding:10px 0 2px;margin-top:10px}}.subrow b{{display:block;margin-bottom:6px}}
.once{{border-color:var(--ac);font-size:14px}}
.day{{font-size:12px;color:var(--mu);font-weight:600;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em}}
.ev{{display:flex;gap:12px;background:var(--card);border:1px solid var(--bd);border-left:4px solid var(--bd);border-radius:10px;padding:10px 12px;margin-bottom:8px}}
.ev.hl{{border-left-color:var(--ac)}}.t{{font-size:13px;font-weight:600;min-width:44px}}.t span{{color:var(--mu);font-weight:400}}
.b{{flex:1;min-width:0}}.n{{font-weight:600}}.v{{font-size:13px;color:var(--mu)}}
.tag{{font-size:11px;font-weight:700;padding:2px 8px;border-radius:6px;display:inline-block;margin-bottom:4px}}
.tag.next{{background:#ece3f7;color:#3d195b}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><span class="cur">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</span><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>⚽ Premier League {SEASON} calendar</h1>
<p class="sub">All times UK (GMT/BST) · Updated {updated}</p>

<div class="box">
<p class="q">Which team's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
<div class="row"><button class="btn alt" id="share" type="button">📤 Share</button>
<a class="btn alt" href="https://wa.me/?text={_up.quote(SHARE_TEXT)}">WhatsApp</a></div>
<p class="sub" id="copied" style="display:none;margin-top:8px">✅ Link copied</p>

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Premier League table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means the kick-off time hasn't been set for TV yet, and the date can still move.<br>Unofficial fan-made calendar, not affiliated with the Premier League or any club.</footer>
</main>
<script>
const norm = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
document.getElementById('q').addEventListener('input', e => {{
  const q = norm(e.target.value.trim());
  document.querySelectorAll('.ck').forEach(l => {{
    const inp = l.querySelector('input');
    const hit = !q || norm(l.textContent + ' ' + inp.value).includes(q) || inp.checked;
    l.classList.toggle('off', !hit);
  }});
}});
const CLUBS = {CLUBS_JS};
const SITE = "{SITE}";
const boxes = [...document.querySelectorAll('.ck input')];
function feedUrls(path, label) {{
  const https = "https://" + SITE + "/" + path;
  return '<div class="subrow"><b>' + label + '</b><div class="row">'
    + '<a class="btn" href="webcal://' + SITE + '/' + path + '">Subscribe (iPhone / Mac)</a>'
    + '<a class="btn alt" href="https://calendar.google.com/calendar/r?cid=' + encodeURIComponent('webcal://' + SITE + '/' + path) + '">Google</a>'
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('PL ' + label) + '">Outlook</a>'
    + '</div></div>';
}}
// Only the soonest of the picked clubs' next matches is "Next match" (several only if they kick off at the same time).
function markNext(sel, showAll) {{
  const evs = [...document.querySelectorAll('.ev')];
  const cand = evs.filter(e => {{
    const nx = (e.dataset.next || '').split(' ').filter(Boolean);
    return showAll ? nx.includes('ALL') : nx.some(x => sel.includes(x));
  }});
  const first = cand.map(e => e.dataset.when).sort()[0];
  evs.forEach(e => {{
    const on = cand.includes(e) && e.dataset.when === first;
    e.classList.toggle('on', on);
    const d = e.querySelector('details.nxd'); if (d && d.tagName === 'DETAILS' && !d.classList.contains('keep')) d.open = on;
  }});
}}
function render() {{
  const sel = boxes.filter(b => b.checked).map(b => b.value);
  const showAll = sel.length === 0;
  document.querySelectorAll('.ev').forEach(e => {{
    const t = e.dataset.t.split(' ');
    e.classList.toggle('hide', !showAll && !t.some(x => sel.includes(x)));
  }});
  markNext(sel, showAll);
  document.querySelectorAll('.day').forEach(d => {{
    let n = d.nextElementSibling, any = false;
    while (n && n.classList.contains('ev')) {{ if (!n.classList.contains('hide')) any = true; n = n.nextElementSibling; }}
    d.classList.toggle('hide', !any);
  }});
  document.querySelectorAll('.mo').forEach(m => {{
    let n = m.nextElementSibling, any = false;
    while (n && !n.classList.contains('mo') && n.id !== 'end') {{ if (n.classList.contains('ev') && !n.classList.contains('hide')) any = true; n = n.nextElementSibling; }}
    m.classList.toggle('hide', !any);
  }});
  document.getElementById('fxh').textContent = showAll ? 'Fixtures (all teams)' : 'Fixtures: ' + sel.join(', ');
  let html = showAll ? feedUrls('epl.ics', 'All Premier League matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('epl_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('epl_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
document.getElementById('share').addEventListener('click', async () => {{
  const url = location.href;
  if (navigator.share) {{ try {{ await navigator.share({{title: 'Premier League Calendar', text: 'Premier League calendar for your phone', url}}); }} catch (e) {{}} return; }}
  try {{ await navigator.clipboard.writeText(url); }} catch (e) {{}}
  const c = document.getElementById('copied'); c.style.display = 'block'; setTimeout(() => c.style.display = 'none', 2500);
}});
</script>
</body></html>"""
write("index.html", page)
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote epl.ics, {len(CLUBS)} team feeds, index.html")
