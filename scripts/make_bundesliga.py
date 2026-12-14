"""Bundesliga auto-updating calendar.

Builds (in the repository root):
  bundesliga.ics  all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (German time (CET/CEST))

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bundesliga")
SITE = "sultan-gaming.github.io/football-calendars/bundesliga"
LONDON = ZoneInfo("Europe/Berlin")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "BVB": "Borussia Dortmund",
    "FCB": "Bayern München",
    "B04": "Bayer Leverkusen",
    "SCF": "SC Freiburg",
    "RBL": "RB Leipzig",
    "SGE": "Eintracht Frankfurt",
    "SVW": "Werder Bremen",
    "SVE": "SV Elversberg",
    "FCA": "FC Augsburg",
    "VFB": "VfB Stuttgart",
    "KOE": "1. FC Köln",
    "M05": "Mainz 05",
    "HSV": "Hamburger SV",
    "SCP": "SC Paderborn",
    "TSG": "TSG Hoffenheim",
    "S04": "Schalke 04",
    "FCU": "Union Berlin",
    "BMG": "Borussia Mönchengladbach",
}
CITY = {
    "BVB": "Signal Iduna Park, Dortmund",
    "FCB": "Allianz Arena, Munich",
    "B04": "BayArena, Leverkusen",
    "SCF": "Europa-Park Stadion, Freiburg",
    "RBL": "Red Bull Arena, Leipzig",
    "SGE": "Deutsche Bank Park, Frankfurt",
    "SVW": "Weserstadion, Bremen",
    "SVE": "Ursapharm-Arena, Spiesen-Elversberg",
    "FCA": "WWK Arena, Augsburg",
    "VFB": "MHPArena, Stuttgart",
    "KOE": "RheinEnergieStadion, Cologne",
    "M05": "Mewa Arena, Mainz",
    "HSV": "Volksparkstadion, Hamburg",
    "SCP": "Home Deluxe Arena, Paderborn",
    "TSG": "PreZero Arena, Sinsheim",
    "S04": "Veltins-Arena, Gelsenkirchen",
    "FCU": "Stadion An der Alten Försterei, Berlin",
    "BMG": "Borussia-Park, Mönchengladbach",
}  # home ground (event location)
COLOUR = {
    "BVB": "💛🖤",
    "FCB": "❤️🤍",
    "B04": "❤️🖤",
    "SCF": "🖤❤️",
    "RBL": "🤍❤️",
    "SGE": "🖤🤍",
    "SVW": "💚🤍",
    "SVE": "🤍🖤",
    "FCA": "❤️💚",
    "VFB": "🤍❤️",
    "KOE": "❤️🤍",
    "M05": "❤️❤️",
    "HSV": "🤍💙",
    "SCP": "💙🖤",
    "TSG": "💙🤍",
    "S04": "💙💙",
    "FCU": "❤️💛",
    "BMG": "🤍💚",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official Bundesliga table
AS_OF = "14 Dec 2026, after Saturday's Matchday 13 games (Sunday's results added in tonight's update)"
TABLE = {
    "BVB": (1, 13, 9, 3, 1, 12, 30),
    "FCB": (2, 12, 7, 5, 0, 21, 26),
    "B04": (3, 12, 8, 1, 3, 10, 25),
    "SCF": (4, 12, 7, 3, 2, 11, 24),
    "RBL": (5, 13, 7, 1, 5, 13, 22),
    "SGE": (6, 13, 5, 5, 3, -3, 20),
    "SVW": (7, 12, 5, 4, 3, 5, 19),
    "SVE": (8, 13, 6, 1, 6, -1, 19),
    "FCA": (9, 13, 5, 3, 5, 6, 18),
    "VFB": (10, 13, 5, 2, 6, -2, 17),
    "KOE": (11, 13, 4, 4, 5, 2, 16),
    "M05": (12, 12, 5, 1, 6, 0, 16),
    "HSV": (13, 13, 5, 1, 7, -15, 16),
    "SCP": (14, 13, 3, 4, 6, -4, 13),
    "TSG": (15, 12, 4, 1, 7, -6, 13),
    "S04": (16, 13, 2, 4, 7, -12, 10),
    "FCU": (17, 13, 1, 4, 8, -21, 7),
    "BMG": (18, 13, 1, 3, 9, -16, 6),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2026-12-13", "14:30", "M05", "SCF", 13),
    ("2026-12-13", "16:30", "TSG", "FCB", 13),
    ("2026-12-13", "18:30", "SVW", "B04", 13),
    ("2026-12-18", "19:30", "FCB", "SVW", 14),
    ("2026-12-19", "14:30", "SVE", "HSV", 14),
    ("2026-12-19", "14:30", "M05", "KOE", 14),
    ("2026-12-19", "14:30", "FCA", "SCP", 14),
    ("2026-12-19", "14:30", "B04", "SGE", 14),
    ("2026-12-19", "17:30", "RBL", "BVB", 14),
    ("2026-12-20", "14:30", "SCF", "VFB", 14),
    ("2026-12-20", "16:30", "FCU", "TSG", 14),
    ("2026-12-20", "18:30", "S04", "BMG", 14),
    ("2027-01-08", "19:30", "BVB", "M05", 15),
    ("2027-01-09", "14:30", "SCP", "RBL", 15),
    ("2027-01-09", "14:30", "KOE", "SCF", 15),
    ("2027-01-09", "14:30", "SGE", "S04", 15),
    ("2027-01-09", "14:30", "TSG", "SVE", 15),
    ("2027-01-09", "14:30", "VFB", "FCA", 15),
    ("2027-01-09", "17:30", "BMG", "FCB", 15),
    ("2027-01-10", "14:30", "SVW", "FCU", 15),
    ("2027-01-10", "16:30", "HSV", "B04", 15),
    ("2027-01-12", "17:30", "RBL", "VFB", 16),
    ("2027-01-12", "19:30", "KOE", "BVB", 16),
    ("2027-01-12", "19:30", "M05", "TSG", 16),
    ("2027-01-12", "19:30", "FCA", "BMG", 16),
    ("2027-01-13", "17:30", "SVE", "SGE", 16),
    ("2027-01-13", "19:30", "FCU", "SCP", 16),
    ("2027-01-13", "19:30", "SCF", "HSV", 16),
    ("2027-01-13", "19:30", "FCB", "B04", 16),
    ("2027-01-14", "19:30", "S04", "SVW", 16),
    ("2027-01-15", "19:30", "VFB", "M05", 17),
    ("2027-01-16", "14:30", "SCP", "KOE", 17),
    ("2027-01-16", "14:30", "HSV", "FCA", 17),
    ("2027-01-16", "14:30", "BMG", "FCU", 17),
    ("2027-01-16", "14:30", "TSG", "RBL", 17),
    ("2027-01-16", "14:30", "BVB", "SCF", 17),
    ("2027-01-16", "17:30", "SGE", "FCB", 17),
    ("2027-01-17", "14:30", "SVW", "SVE", 17),
    ("2027-01-17", "16:30", "B04", "S04", 17),
    ("2027-01-22", "19:30", "SVW", "SCF", 18),
    ("2027-01-23", "14:30", "SCP", "M05", 18),
    ("2027-01-23", "14:30", "S04", "FCA", 18),
    ("2027-01-23", "14:30", "BMG", "RBL", 18),
    ("2027-01-23", "14:30", "VFB", "FCB", 18),
    ("2027-01-23", "17:30", "HSV", "BVB", 18),
    ("2027-01-24", "14:30", "SGE", "FCU", 18),
    ("2027-01-24", "16:30", "B04", "SVE", 18),
    ("2027-01-24", "18:30", "TSG", "KOE", 18),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match

TBC_RAW = """
2027-01-30|SVE|BMG|19 2027-01-30|KOE|VFB|19 2027-01-30|FCU|B04|19 2027-01-30|M05|HSV|19 2027-01-30|FCA|SGE|19
2027-01-30|SCF|SCP|19 2027-01-30|RBL|SVW|19 2027-01-30|BVB|TSG|19 2027-01-30|FCB|S04|19 2027-02-06|SCP|BVB|20
2027-02-06|S04|FCU|20 2027-02-06|SVW|KOE|20 2027-02-06|HSV|RBL|20 2027-02-06|BMG|SCF|20 2027-02-06|SGE|M05|20
2027-02-06|B04|FCA|20 2027-02-06|VFB|TSG|20 2027-02-06|FCB|SVE|20 2027-02-13|SVE|S04|21 2027-02-13|KOE|HSV|21
2027-02-13|FCU|FCB|21 2027-02-13|M05|BMG|21 2027-02-13|FCA|SVW|21 2027-02-13|SCF|SGE|21 2027-02-13|TSG|SCP|21
2027-02-13|RBL|B04|21 2027-02-13|BVB|VFB|21 2027-02-20|SVE|FCU|22 2027-02-20|S04|SCF|22 2027-02-20|SVW|BVB|22
2027-02-20|HSV|TSG|22 2027-02-20|BMG|KOE|22 2027-02-20|SGE|RBL|22 2027-02-20|B04|M05|22 2027-02-20|VFB|SCP|22
2027-02-20|FCB|FCA|22 2027-02-27|SCP|SVW|23 2027-02-27|KOE|SGE|23 2027-02-27|M05|S04|23 2027-02-27|FCA|SVE|23
2027-02-27|SCF|B04|23 2027-02-27|TSG|BMG|23 2027-02-27|VFB|HSV|23 2027-02-27|RBL|FCB|23 2027-02-27|BVB|FCU|23
2027-03-02|SVE|RBL|24 2027-03-02|S04|KOE|24 2027-03-02|SVW|M05|24 2027-03-02|HSV|SCP|24 2027-03-02|BMG|VFB|24
2027-03-02|FCU|FCA|24 2027-03-02|SGE|BVB|24 2027-03-02|B04|TSG|24 2027-03-02|FCB|SCF|24 2027-03-06|SCP|BMG|25
2027-03-06|KOE|FCU|25 2027-03-06|HSV|SGE|25 2027-03-06|M05|SVE|25 2027-03-06|SCF|FCA|25 2027-03-06|TSG|SVW|25
2027-03-06|VFB|B04|25 2027-03-06|RBL|S04|25 2027-03-06|BVB|FCB|25 2027-03-12|FCB|M05|26 2027-03-13|SVE|BVB|26
2027-03-13|S04|TSG|26 2027-03-13|SVW|VFB|26 2027-03-13|BMG|HSV|26 2027-03-13|FCU|SCF|26 2027-03-13|FCA|RBL|26
2027-03-13|SGE|SCP|26 2027-03-13|B04|KOE|26 2027-03-20|SCP|B04|27 2027-03-20|KOE|FCB|27 2027-03-20|HSV|SVW|27
2027-03-20|M05|FCA|27 2027-03-20|SCF|SVE|27 2027-03-20|TSG|SGE|27 2027-03-20|VFB|S04|27 2027-03-20|RBL|FCU|27
2027-03-20|BVB|BMG|27 2027-04-03|SVE|KOE|28 2027-04-03|S04|SCP|28 2027-04-03|BMG|SVW|28 2027-04-03|FCU|M05|28
2027-04-03|FCA|TSG|28 2027-04-03|SGE|VFB|28 2027-04-03|B04|BVB|28 2027-04-03|RBL|SCF|28 2027-04-03|FCB|HSV|28
2027-04-10|SCP|FCB|29 2027-04-10|SVW|SGE|29 2027-04-10|KOE|FCA|29 2027-04-10|HSV|FCU|29 2027-04-10|BMG|B04|29
2027-04-10|M05|RBL|29 2027-04-10|TSG|SCF|29 2027-04-10|VFB|SVE|29 2027-04-10|BVB|S04|29 2027-04-17|SVE|SCP|30
2027-04-17|S04|HSV|30 2027-04-17|FCU|VFB|30 2027-04-17|FCA|BVB|30 2027-04-17|SGE|BMG|30 2027-04-17|SCF|M05|30
2027-04-17|B04|SVW|30 2027-04-17|RBL|KOE|30 2027-04-17|FCB|TSG|30 2027-04-24|SCP|FCA|31 2027-04-24|SVW|FCB|31
2027-04-24|KOE|M05|31 2027-04-24|HSV|SVE|31 2027-04-24|BMG|S04|31 2027-04-24|SGE|B04|31 2027-04-24|TSG|FCU|31
2027-04-24|VFB|SCF|31 2027-04-24|BVB|RBL|31 2027-05-08|SVE|TSG|32 2027-05-08|S04|SGE|32 2027-05-08|FCU|SVW|32
2027-05-08|M05|BVB|32 2027-05-08|FCA|VFB|32 2027-05-08|SCF|KOE|32 2027-05-08|B04|HSV|32 2027-05-08|RBL|SCP|32
2027-05-08|FCB|BMG|32 2027-05-15|SCP|FCU|33 2027-05-15|SVW|S04|33 2027-05-15|HSV|SCF|33 2027-05-15|BMG|FCA|33
2027-05-15|SGE|SVE|33 2027-05-15|B04|FCB|33 2027-05-15|TSG|M05|33 2027-05-15|VFB|RBL|33 2027-05-15|BVB|KOE|33
2027-05-22|SVE|SVW|34 2027-05-22|S04|B04|34 2027-05-22|KOE|SCP|34 2027-05-22|FCU|BMG|34 2027-05-22|M05|VFB|34
2027-05-22|FCA|HSV|34 2027-05-22|SCF|BVB|34 2027-05-22|RBL|TSG|34 2027-05-22|FCB|SGE|34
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
                + f"\n\nFull Bundesliga table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by the league (TV selections); the day may still move within the weekend. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - BL (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Bundesliga//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Berlin",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Bundesliga fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:bundesliga-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("bundesliga.ics", build_ics(ALL, "Bundesliga (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Bundesliga · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("⚽ Bundesliga calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bundesliga {SEASON} calendar</title>
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#d20515;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#ff6b6b;--pre:#262626}}}}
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
.tag.next{{background:#fde2e4;color:#d20515}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><span class="cur">🇩🇪 Bundesliga</span><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇩🇪 Bundesliga {SEASON} calendar</h1>
<p class="sub">All times German time (CET/CEST) · Updated {updated}</p>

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
<h2>Bundesliga table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means the kick-off time hasn't been set for TV yet, and the date can still move.<br>Unofficial fan-made calendar, not affiliated with the Bundesliga or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('BL ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('bundesliga.ics', 'All Bundesliga matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('bundesliga_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('bundesliga_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
document.getElementById('share').addEventListener('click', async () => {{
  const url = location.href;
  if (navigator.share) {{ try {{ await navigator.share({{title: 'Bundesliga Calendar', text: 'Bundesliga calendar for your phone', url}}); }} catch (e) {{}} return; }}
  try {{ await navigator.clipboard.writeText(url); }} catch (e) {{}}
  const c = document.getElementById('copied'); c.style.display = 'block'; setTimeout(() => c.style.display = 'none', 2500);
}});
</script>
</body></html>"""
write("index.html", page)
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote bundesliga/bundesliga.ics, {len(CLUBS)} team feeds, index.html")
