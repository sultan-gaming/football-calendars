"""UEFA Champions League auto-updating calendar.

Builds (in the repository root):
  ucl.ics             all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (Central European Time)

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import share as _share
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ucl")
SITE = "sultan-gaming.github.io/football-calendars/ucl"
CET = ZoneInfo("Europe/Paris")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ATM": "Atlético de Madrid",
    "AEK": "AEK Athens",
    "ARS": "Arsenal",
    "AVL": "Aston Villa",
    "BAR": "FC Barcelona",
    "BAY": "Bayern München",
    "BET": "Real Betis",
    "BOD": "Bodø/Glimt",
    "BVB": "Borussia Dortmund",
    "BRU": "Club Brugge",
    "COM": "Como",
    "FEN": "Fenerbahçe",
    "FEY": "Feyenoord",
    "GAL": "Galatasaray",
    "INT": "Inter",
    "LAS": "LASK",
    "RBL": "RB Leipzig",
    "RCL": "RC Lens",
    "LIL": "Lille",
    "LIV": "Liverpool",
    "MCI": "Manchester City",
    "MUN": "Manchester United",
    "NAP": "Napoli",
    "PSG": "Paris Saint-Germain",
    "POR": "FC Porto",
    "PSV": "PSV Eindhoven",
    "RMA": "Real Madrid",
    "ROM": "AS Roma",
    "SAB": "Sabah FK",
    "SHK": "Shakhtar Donetsk",
    "SLA": "Slavia Praha",
    "SLO": "Slovan Bratislava",
    "SPO": "Sporting CP",
    "VFB": "VfB Stuttgart",
    "VIK": "Viking FK",
    "VIL": "Villarreal",
}
CITY = {
    "ATM": "Madrid",
    "AEK": "Athens",
    "ARS": "London",
    "AVL": "Birmingham",
    "BAR": "Barcelona",
    "BAY": "Munich",
    "BET": "Seville",
    "BOD": "Bodø",
    "BVB": "Dortmund",
    "BRU": "Bruges",
    "COM": "Como",
    "FEN": "Istanbul",
    "FEY": "Rotterdam",
    "GAL": "Istanbul",
    "INT": "Milan",
    "LAS": "Linz",
    "RBL": "Leipzig",
    "RCL": "Lens",
    "LIL": "Lille",
    "LIV": "Liverpool",
    "MCI": "Manchester",
    "MUN": "Manchester",
    "NAP": "Naples",
    "PSG": "Paris",
    "POR": "Porto",
    "PSV": "Eindhoven",
    "RMA": "Madrid",
    "ROM": "Rome",
    "SAB": "Baku",
    "SHK": "home venue abroad",
    "SLA": "Prague",
    "SLO": "Bratislava",
    "SPO": "Lisbon",
    "VFB": "Stuttgart",
    "VIK": "Stavanger",
    "VIL": "Villarreal",
}  # used as the event location
COLOUR = {
    "ATM": "❤️🤍",
    "AEK": "💛🖤",
    "ARS": "❤️🤍",
    "AVL": "❤️🩵",
    "BAR": "❤️💙",
    "BAY": "❤️❤️",
    "BET": "💚🤍",
    "BOD": "💛💛",
    "BVB": "💛🖤",
    "BRU": "💙🖤",
    "COM": "💙🤍",
    "FEN": "💛💙",
    "FEY": "❤️🤍",
    "GAL": "💛❤️",
    "INT": "💙🖤",
    "LAS": "🖤🤍",
    "RBL": "🤍❤️",
    "RCL": "❤️💛",
    "LIL": "❤️💙",
    "LIV": "❤️❤️",
    "MCI": "🩵🤍",
    "MUN": "❤️🖤",
    "NAP": "🩵🩵",
    "PSG": "💙❤️",
    "POR": "💙🤍",
    "PSV": "❤️🤍",
    "RMA": "🤍💛",
    "ROM": "❤️🧡",
    "SAB": "💚🤍",
    "SHK": "🧡🖤",
    "SLA": "❤️🤍",
    "SLO": "🩵💙",
    "SPO": "💚🤍",
    "VFB": "🤍❤️",
    "VIK": "💙💙",
    "VIL": "💛💛",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official league phase table (36 clubs)
AS_OF = "14 Dec 2026, after Matchday 6"
TABLE = {
    "RMA": (1, 6, 6, 0, 0, 12, 18),
    "BAR": (2, 6, 5, 0, 1, 12, 15),
    "PSG": (3, 6, 4, 2, 0, 15, 14),
    "COM": (4, 6, 4, 1, 1, 14, 13),
    "BET": (5, 6, 4, 1, 1, 4, 13),
    "BVB": (6, 6, 4, 1, 1, 3, 13),
    "LIV": (7, 6, 4, 0, 2, 6, 12),
    "SPO": (8, 6, 3, 2, 1, 4, 11),
    "ARS": (9, 6, 3, 2, 1, 3, 11),
    "AVL": (10, 6, 3, 1, 2, 5, 10),
    "MCI": (11, 6, 3, 1, 2, 4, 10),
    "GAL": (12, 6, 3, 1, 2, 0, 10),
    "INT": (13, 6, 3, 0, 3, 3, 9),
    "POR": (14, 6, 3, 0, 3, 1, 9),
    "BRU": (15, 6, 3, 0, 3, 0, 9),
    "VIL": (16, 6, 3, 0, 3, -3, 9),
    "FEN": (17, 6, 2, 3, 1, -4, 9),
    "BAY": (18, 6, 2, 2, 2, 4, 8),
    "ATM": (19, 6, 2, 2, 2, 1, 8),
    "MUN": (20, 6, 2, 2, 2, 0, 8),
    "SHK": (21, 6, 2, 1, 3, 2, 7),
    "LAS": (22, 6, 2, 1, 3, 0, 7),
    "VFB": (23, 6, 2, 1, 3, 0, 7),
    "VIK": (24, 6, 2, 1, 3, -2, 7),
    "NAP": (25, 6, 2, 1, 3, -4, 7),
    "RBL": (26, 6, 2, 1, 3, -4, 7),
    "LIL": (27, 6, 2, 1, 3, -4, 7),
    "BOD": (28, 6, 2, 1, 3, -8, 7),
    "ROM": (29, 6, 1, 3, 2, 2, 6),
    "RCL": (30, 6, 2, 0, 4, -10, 6),
    "PSV": (31, 6, 1, 2, 3, -5, 5),
    "SLA": (32, 6, 1, 1, 4, -3, 4),
    "AEK": (33, 6, 1, 1, 4, -7, 4),
    "FEY": (34, 6, 1, 0, 5, -9, 3),
    "SAB": (35, 6, 1, 0, 5, -11, 3),
    "SLO": (36, 6, 0, 0, 6, -21, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2027-01-19", "17:45", "BOD", "ATM", 7),
    ("2027-01-19", "17:45", "GAL", "FEY", 7),
    ("2027-01-19", "20:00", "RMA", "LAS", 7),
    ("2027-01-19", "20:00", "INT", "LIV", 7),
    ("2027-01-19", "20:00", "AVL", "BVB", 7),
    ("2027-01-19", "20:00", "POR", "SLA", 7),
    ("2027-01-19", "20:00", "LIL", "SLO", 7),
    ("2027-01-19", "20:00", "VFB", "BRU", 7),
    ("2027-01-19", "20:00", "AEK", "ROM", 7),
    ("2027-01-20", "17:45", "FEN", "VIL", 7),
    ("2027-01-20", "17:45", "SAB", "NAP", 7),
    ("2027-01-20", "20:00", "SPO", "BAR", 7),
    ("2027-01-20", "20:00", "MUN", "BAY", 7),
    ("2027-01-20", "20:00", "BET", "ARS", 7),
    ("2027-01-20", "20:00", "RBL", "SHK", 7),
    ("2027-01-20", "20:00", "COM", "PSG", 7),
    ("2027-01-20", "20:00", "RCL", "MCI", 7),
    ("2027-01-20", "20:00", "VIK", "PSV", 7),
    ("2027-01-27", "20:00", "PSG", "GAL", 8),
    ("2027-01-27", "20:00", "BAY", "BET", 8),
    ("2027-01-27", "20:00", "LIV", "RCL", 8),
    ("2027-01-27", "20:00", "MCI", "SPO", 8),
    ("2027-01-27", "20:00", "ARS", "SAB", 8),
    ("2027-01-27", "20:00", "BAR", "COM", 8),
    ("2027-01-27", "20:00", "ATM", "FEN", 8),
    ("2027-01-27", "20:00", "BVB", "AEK", 8),
    ("2027-01-27", "20:00", "ROM", "LIL", 8),
    ("2027-01-27", "20:00", "BRU", "BOD", 8),
    ("2027-01-27", "20:00", "PSV", "VFB", 8),
    ("2027-01-27", "20:00", "FEY", "RBL", 8),
    ("2027-01-27", "20:00", "NAP", "VIK", 8),
    ("2027-01-27", "20:00", "VIL", "MUN", 8),
    ("2027-01-27", "20:00", "SHK", "RMA", 8),
    ("2027-01-27", "20:00", "SLA", "AVL", 8),
    ("2027-01-27", "20:00", "SLO", "INT", 8),
    ("2027-01-27", "20:00", "LAS", "POR", 8),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'AEK', 'ROM'})] = [('12 Nov 2002', 'ROM', 1, 1, 'AEK', 'UEFA Champions League'), ('25 Sep 2002', 'AEK', 0, 0, 'ROM', 'UEFA Champions League')]
H2H[frozenset({'AVL', 'BVB'})] = []
H2H[frozenset({'BET', 'ARS'})] = []
H2H[frozenset({'BOD', 'ATM'})] = [('28 Jan 2026', 'ATM', 1, 2, 'BOD', 'UEFA Champions League')]
H2H[frozenset({'COM', 'PSG'})] = []
H2H[frozenset({'FEN', 'VIL'})] = []
H2H[frozenset({'GAL', 'FEY'})] = []
H2H[frozenset({'INT', 'LIV'})] = [('09 Dec 2025', 'INT', 0, 1, 'LIV', 'UEFA Champions League'), ('08 Mar 2022', 'LIV', 0, 1, 'INT', 'UEFA Champions League'), ('16 Feb 2022', 'INT', 0, 2, 'LIV', 'UEFA Champions League'), ('11 Mar 2008', 'INT', 0, 1, 'LIV', 'UEFA Champions League'), ('19 Feb 2008', 'LIV', 2, 0, 'INT', 'UEFA Champions League')]
H2H[frozenset({'LIL', 'SLO'})] = [('09 Nov 2023', 'SLO', 1, 1, 'LIL', 'UEFA Conference League'), ('26 Oct 2023', 'LIL', 2, 1, 'SLO', 'UEFA Conference League')]
H2H[frozenset({'MUN', 'BAY'})] = [('12 Dec 2023', 'MUN', 0, 1, 'BAY', 'UEFA Champions League'), ('20 Sep 2023', 'BAY', 4, 3, 'MUN', 'UEFA Champions League'), ('09 Apr 2014', 'BAY', 3, 1, 'MUN', 'UEFA Champions League'), ('01 Apr 2014', 'MUN', 1, 1, 'BAY', 'UEFA Champions League'), ('07 Apr 2010', 'MUN', 3, 2, 'BAY', 'UEFA Champions League')]
H2H[frozenset({'POR', 'SLA'})] = []
H2H[frozenset({'RBL', 'SHK'})] = [('02 Nov 2022', 'SHK', 0, 4, 'RBL', 'UEFA Champions League'), ('06 Sep 2022', 'RBL', 1, 4, 'SHK', 'UEFA Champions League')]
H2H[frozenset({'RCL', 'MCI'})] = []
H2H[frozenset({'RMA', 'LAS'})] = []
H2H[frozenset({'SAB', 'NAP'})] = []
H2H[frozenset({'SPO', 'BAR'})] = [('05 Dec 2017', 'BAR', 2, 0, 'SPO', 'UEFA Champions League'), ('27 Sep 2017', 'SPO', 0, 1, 'BAR', 'UEFA Champions League'), ('26 Nov 2008', 'SPO', 2, 5, 'BAR', 'UEFA Champions League'), ('16 Sep 2008', 'BAR', 3, 1, 'SPO', 'UEFA Champions League'), ('04 Nov 1986', 'SPO', 2, 1, 'BAR', 'UEFA Cup')]
H2H[frozenset({'VFB', 'BRU'})] = [('12 Dec 2002', 'VFB', 1, 0, 'BRU', 'UEFA Cup'), ('28 Nov 2002', 'BRU', 1, 2, 'VFB', 'UEFA Cup'), ('03 Nov 1998', 'BRU', 3, 2, 'VFB', 'UEFA Cup, after extra time'), ('20 Oct 1998', 'VFB', 1, 1, 'BRU', 'UEFA Cup')]
H2H[frozenset({'VIK', 'PSV'})] = []

TBC_RAW = ""   # league phase times are all set; knockout ties go in FIX once drawn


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
    if not games:
        return "HEAD TO HEAD\n  No earlier competitive meeting found."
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
        lines.append(f"  Only {n} competitive meeting{'s' if n != 1 else ''} found.")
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
                + f"\n\nFull league phase table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by UEFA. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - UCL (MD {md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-02-16", "20:00", "🏆 UCL Knockout play-offs · 1st legs (day 1)"),
    ("2027-02-17", "20:00", "🏆 UCL Knockout play-offs · 1st legs (day 2)"),
    ("2027-02-23", "20:00", "🏆 UCL Knockout play-offs · 2nd legs (day 1)"),
    ("2027-02-24", "20:00", "🏆 UCL Knockout play-offs · 2nd legs (day 2)"),
    ("2027-03-09", "20:00", "🏆 UCL Round of 16 · 1st legs (day 1)"),
    ("2027-03-10", "20:00", "🏆 UCL Round of 16 · 1st legs (day 2)"),
    ("2027-03-16", "20:00", "🏆 UCL Round of 16 · 2nd legs (day 1)"),
    ("2027-03-17", "20:00", "🏆 UCL Round of 16 · 2nd legs (day 2)"),
    ("2027-04-06", "19:00", "🏆 UCL Quarter-finals · 1st legs (day 1)"),
    ("2027-04-07", "19:00", "🏆 UCL Quarter-finals · 1st legs (day 2)"),
    ("2027-04-13", "19:00", "🏆 UCL Quarter-finals · 2nd legs (day 1)"),
    ("2027-04-14", "19:00", "🏆 UCL Quarter-finals · 2nd legs (day 2)"),
    ("2027-04-27", "19:00", "🏆 UCL Semi-final · 1st leg"),
    ("2027-04-28", "19:00", "🏆 UCL Semi-final · 1st leg"),
    ("2027-05-04", "19:00", "🏆 UCL Semi-final · 2nd leg"),
    ("2027-05-05", "19:00", "🏆 UCL Semi-final · 2nd leg"),
    ("2027-06-05", "19:00", "🏆 UCL FINAL · Estadio Metropolitano, Madrid"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Champions League//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Paris",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Champions League fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:ucl-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
    for d, ko, ttl in KNOCKOUT:
        st = datetime.strptime(f"{d} {ko}", "%Y-%m-%d %H:%M")
        out += ["BEGIN:VEVENT", f"UID:ucl-{SEASON}-ko-{d}@claude", f"DTSTAMP:{STAMP}",
                f"DTSTART:{st:%Y%m%dT%H%M%S}Z", f"DTEND:{st + timedelta(hours=2):%Y%m%dT%H%M%S}Z",
                fold(f"SUMMARY:{esc(ttl)}"),
                fold(f"DESCRIPTION:{esc('Ties decided by the draw / league phase. Replaced with the real matches once known. Updates automatically.')}"),
                "END:VEVENT"]
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


write("ucl.ics", build_ics(ALL, "Champions League (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Champions League · {CLUBS[c]}", team=c))

# ---------------------------------------------------------------- preview page
def es_time(date, ko):
    if not ko:
        return None
    return datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(CET)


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
updated = datetime.now(timezone.utc).astimezone(CET).strftime("%d %b %Y, %H:%M %Z")
SHARE_PAGE = f"https://{SITE}/"
SHARE_TEXT = ("⭐ Champions League calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko):%a %d %b, %H:%M}</b> · {_h.escape(t.replace("🏆 UCL ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Champions League {SEASON} calendar</title>
{_share.head("ucl")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0b1f6b;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#7fa8ff;--pre:#262626}}}}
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
.tag.next{{background:#e2e8fb;color:#0b1f6b}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><span class="cur">⭐ Champions League</span><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>⭐ Champions League {SEASON} calendar</h1>
<p class="sub">All times Central European Time (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("ucl")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>League phase table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}. 1–8: Round of 16 · 9–24: knockout play-offs · 25–36: out.</p></div>\n<h2>Knockout dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the before-match table, then the match report and full table · knockout dates are in every club's calendar until the draws decide the ties.<br>Unofficial fan-made calendar, not affiliated with UEFA or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('UCL ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('ucl.ics', 'All Champions League matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('ucl_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('ucl_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("ucl")}
</body></html>"""
write("index.html", _share.finish(page, "ucl"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote ucl.ics, {len(CLUBS)} team feeds, index.html")
