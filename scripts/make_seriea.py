"""Serie A auto-updating calendar.

Builds (in the repository root):
  seriea.ics  all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (Italy time (CET/CEST))

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "seriea")
SITE = "sultan-gaming.github.io/football-calendars/seriea"
LONDON = ZoneInfo("Europe/Rome")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "LAZ": "Lazio",
    "ROM": "AS Roma",
    "INT": "Inter",
    "MIL": "AC Milan",
    "COM": "Como",
    "FRO": "Frosinone",
    "JUV": "Juventus",
    "BOL": "Bologna",
    "NAP": "Napoli",
    "ATA": "Atalanta",
    "GEN": "Genoa",
    "CAG": "Cagliari",
    "TOR": "Torino",
    "MON": "Monza",
    "LEC": "Lecce",
    "FIO": "Fiorentina",
    "SAS": "Sassuolo",
    "VEN": "Venezia",
    "UDI": "Udinese",
    "PAR": "Parma",
}
CITY = {
    "LAZ": "Stadio Olimpico, Rome",
    "ROM": "Stadio Olimpico, Rome",
    "INT": "San Siro, Milan",
    "MIL": "San Siro, Milan",
    "COM": "Stadio Sinigaglia, Como",
    "FRO": "Stadio Stirpe, Frosinone",
    "JUV": "Allianz Stadium, Turin",
    "BOL": "Stadio Dall'Ara, Bologna",
    "NAP": "Stadio Maradona, Naples",
    "ATA": "Gewiss Stadium, Bergamo",
    "GEN": "Stadio Ferraris, Genoa",
    "CAG": "Unipol Domus, Cagliari",
    "TOR": "Stadio Olimpico Grande Torino, Turin",
    "MON": "U-Power Stadium, Monza",
    "LEC": "Stadio Via del Mare, Lecce",
    "FIO": "Stadio Franchi, Florence",
    "SAS": "Mapei Stadium, Reggio Emilia",
    "VEN": "Stadio Penzo, Venice",
    "UDI": "Bluenergy Stadium, Udine",
    "PAR": "Stadio Tardini, Parma",
}  # home ground (event location)
COLOUR = {
    "LAZ": "🩵🤍",
    "ROM": "❤️🧡",
    "INT": "💙🖤",
    "MIL": "❤️🖤",
    "COM": "💙🤍",
    "FRO": "💛💙",
    "JUV": "🤍🖤",
    "BOL": "❤️💙",
    "NAP": "🩵🩵",
    "ATA": "🖤💙",
    "GEN": "💙❤️",
    "CAG": "❤️💙",
    "TOR": "🤎🤍",
    "MON": "❤️🤍",
    "LEC": "💛❤️",
    "FIO": "💜🤍",
    "SAS": "💚🖤",
    "VEN": "🖤🧡",
    "UDI": "🖤🤍",
    "PAR": "💛💙",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official Serie A table
AS_OF = "14 Dec 2026, after Saturday's Matchday 15 games (Sunday's results added in tonight's update)"
TABLE = {
    "LAZ": (1, 14, 11, 3, 0, 20, 36),
    "ROM": (2, 14, 10, 3, 1, 28, 33),
    "INT": (3, 14, 10, 3, 1, 19, 33),
    "MIL": (4, 14, 10, 3, 1, 16, 33),
    "COM": (5, 15, 10, 2, 3, 12, 32),
    "FRO": (6, 15, 8, 3, 4, 9, 27),
    "JUV": (7, 14, 7, 3, 4, 8, 24),
    "BOL": (8, 15, 6, 4, 5, 2, 22),
    "NAP": (9, 14, 5, 4, 5, 4, 19),
    "ATA": (10, 14, 5, 4, 5, -2, 19),
    "GEN": (11, 14, 5, 2, 7, -7, 17),
    "CAG": (12, 15, 5, 2, 8, -10, 17),
    "TOR": (13, 14, 4, 3, 7, -4, 15),
    "MON": (14, 14, 4, 1, 9, -7, 13),
    "LEC": (15, 15, 4, 1, 10, -14, 13),
    "FIO": (16, 14, 3, 3, 8, -10, 12),
    "SAS": (17, 15, 3, 3, 9, -15, 12),
    "VEN": (18, 15, 3, 2, 10, -16, 11),
    "UDI": (19, 15, 2, 3, 10, -17, 9),
    "PAR": (20, 14, 2, 2, 10, -16, 8),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2026-12-13", "11:30", "LAZ", "ROM", 15),
    ("2026-12-13", "14:00", "INT", "TOR", 15),
    ("2026-12-13", "17:00", "PAR", "FIO", 15),
    ("2026-12-13", "19:45", "NAP", "MIL", 15),
    ("2026-12-14", "17:30", "ATA", "GEN", 15),
    ("2026-12-14", "19:45", "JUV", "MON", 15),
    ("2026-12-18", "17:30", "FRO", "LAZ", 16),
    ("2026-12-18", "19:45", "LEC", "INT", 16),
    ("2026-12-19", "14:00", "SAS", "PAR", 16),
    ("2026-12-19", "17:00", "MIL", "COM", 16),
    ("2026-12-19", "19:45", "ROM", "JUV", 16),
    ("2026-12-20", "11:30", "FIO", "BOL", 16),
    ("2026-12-20", "14:00", "TOR", "CAG", 16),
    ("2026-12-20", "14:00", "VEN", "MON", 16),
    ("2026-12-20", "17:00", "GEN", "UDI", 16),
    ("2026-12-20", "19:45", "ATA", "NAP", 16),
    ("2027-01-02", "11:30", "CAG", "GEN", 17),
    ("2027-01-02", "14:00", "FIO", "LAZ", 17),
    ("2027-01-02", "14:00", "TOR", "VEN", 17),
    ("2027-01-02", "17:00", "ROM", "FRO", 17),
    ("2027-01-02", "19:45", "MON", "MIL", 17),
    ("2027-01-03", "11:30", "INT", "SAS", 17),
    ("2027-01-03", "14:00", "COM", "LEC", 17),
    ("2027-01-03", "14:00", "UDI", "ATA", 17),
    ("2027-01-03", "17:00", "PAR", "NAP", 17),
    ("2027-01-03", "19:45", "BOL", "JUV", 17),
    ("2027-01-05", "17:30", "GEN", "MON", 18),
    ("2027-01-05", "17:30", "VEN", "ROM", 18),
    ("2027-01-05", "19:45", "MIL", "FIO", 18),
    ("2027-01-06", "11:30", "JUV", "TOR", 18),
    ("2027-01-06", "14:00", "FRO", "BOL", 18),
    ("2027-01-06", "14:00", "LEC", "PAR", 18),
    ("2027-01-06", "17:00", "ATA", "COM", 18),
    ("2027-01-06", "19:45", "LAZ", "INT", 18),
    ("2027-01-07", "17:30", "SAS", "UDI", 18),
    ("2027-01-07", "19:45", "NAP", "CAG", 18),
    ("2027-01-09", "14:00", "MON", "FRO", 19),
    ("2027-01-09", "17:00", "ROM", "MIL", 19),
    ("2027-01-09", "19:45", "BOL", "GEN", 19),
    ("2027-01-10", "11:30", "COM", "LAZ", 19),
    ("2027-01-10", "14:00", "FIO", "LEC", 19),
    ("2027-01-10", "14:00", "PAR", "VEN", 19),
    ("2027-01-10", "17:00", "TOR", "ATA", 19),
    ("2027-01-10", "19:45", "INT", "JUV", 19),
    ("2027-01-11", "17:30", "CAG", "SAS", 19),
    ("2027-01-11", "19:45", "UDI", "NAP", 19),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match

TBC_RAW = """
2027-01-17|ATA|ROM|20 2027-01-17|CAG|COM|20 2027-01-17|JUV|GEN|20 2027-01-17|LAZ|BOL|20 2027-01-17|LEC|UDI|20
2027-01-17|MIL|TOR|20 2027-01-17|NAP|FIO|20 2027-01-17|PAR|INT|20 2027-01-17|SAS|MON|20 2027-01-17|VEN|FRO|20
2027-01-24|BOL|ATA|21 2027-01-24|COM|NAP|21 2027-01-24|FIO|SAS|21 2027-01-24|FRO|MIL|21 2027-01-24|GEN|PAR|21
2027-01-24|INT|VEN|21 2027-01-24|JUV|CAG|21 2027-01-24|LEC|TOR|21 2027-01-24|MON|LAZ|21 2027-01-24|ROM|UDI|21
2027-01-31|ATA|FIO|22 2027-01-31|CAG|PAR|22 2027-01-31|GEN|LEC|22 2027-01-31|LAZ|VEN|22 2027-01-31|MIL|JUV|22
2027-01-31|MON|ROM|22 2027-01-31|NAP|INT|22 2027-01-31|SAS|COM|22 2027-01-31|TOR|FRO|22 2027-01-31|UDI|BOL|22
2027-02-07|ATA|LAZ|23 2027-02-07|BOL|MIL|23 2027-02-07|COM|MON|23 2027-02-07|FIO|UDI|23 2027-02-07|INT|CAG|23
2027-02-07|JUV|SAS|23 2027-02-07|LEC|NAP|23 2027-02-07|PAR|FRO|23 2027-02-07|ROM|TOR|23 2027-02-07|VEN|GEN|23
2027-02-14|BOL|COM|24 2027-02-14|CAG|LAZ|24 2027-02-14|FRO|FIO|24 2027-02-14|GEN|ATA|24 2027-02-14|INT|MIL|24
2027-02-14|MON|LEC|24 2027-02-14|NAP|JUV|24 2027-02-14|ROM|PAR|24 2027-02-14|TOR|SAS|24 2027-02-14|UDI|VEN|24
2027-02-21|ATA|MON|25 2027-02-21|COM|TOR|25 2027-02-21|FIO|INT|25 2027-02-21|JUV|BOL|25 2027-02-21|LAZ|NAP|25
2027-02-21|LEC|FRO|25 2027-02-21|MIL|GEN|25 2027-02-21|SAS|ROM|25 2027-02-21|UDI|PAR|25 2027-02-21|VEN|CAG|25
2027-02-28|BOL|LEC|26 2027-02-28|CAG|UDI|26 2027-02-28|COM|MIL|26 2027-02-28|FRO|NAP|26 2027-02-28|GEN|LAZ|26
2027-02-28|INT|ATA|26 2027-02-28|MON|JUV|26 2027-02-28|PAR|SAS|26 2027-02-28|ROM|VEN|26 2027-02-28|TOR|FIO|26
2027-03-07|ATA|TOR|27 2027-03-07|FIO|VEN|27 2027-03-07|JUV|ROM|27 2027-03-07|LAZ|FRO|27 2027-03-07|LEC|COM|27
2027-03-07|MIL|CAG|27 2027-03-07|MON|GEN|27 2027-03-07|NAP|PAR|27 2027-03-07|SAS|BOL|27 2027-03-07|UDI|INT|27
2027-03-14|BOL|NAP|28 2027-03-14|CAG|FIO|28 2027-03-14|COM|UDI|28 2027-03-14|FRO|MON|28 2027-03-14|GEN|ROM|28
2027-03-14|LAZ|JUV|28 2027-03-14|MIL|SAS|28 2027-03-14|PAR|LEC|28 2027-03-14|TOR|INT|28 2027-03-14|VEN|ATA|28
2027-03-21|ATA|MIL|29 2027-03-21|FIO|GEN|29 2027-03-21|INT|FRO|29 2027-03-21|JUV|COM|29 2027-03-21|MON|BOL|29
2027-03-21|NAP|VEN|29 2027-03-21|PAR|LAZ|29 2027-03-21|ROM|LEC|29 2027-03-21|SAS|CAG|29 2027-03-21|UDI|TOR|29
2027-04-04|CAG|NAP|30 2027-04-04|COM|FIO|30 2027-04-04|FRO|UDI|30 2027-04-04|GEN|INT|30 2027-04-04|LEC|LAZ|30
2027-04-04|MIL|MON|30 2027-04-04|ROM|BOL|30 2027-04-04|SAS|ATA|30 2027-04-04|TOR|JUV|30 2027-04-04|VEN|PAR|30
2027-04-11|BOL|VEN|31 2027-04-11|CAG|ATA|31 2027-04-11|FIO|MIL|31 2027-04-11|FRO|GEN|31 2027-04-11|INT|ROM|31
2027-04-11|JUV|LEC|31 2027-04-11|LAZ|TOR|31 2027-04-11|NAP|SAS|31 2027-04-11|PAR|COM|31 2027-04-11|UDI|MON|31
2027-04-18|ATA|UDI|32 2027-04-18|BOL|CAG|32 2027-04-18|COM|FRO|32 2027-04-18|FIO|PAR|32 2027-04-18|MIL|NAP|32
2027-04-18|MON|INT|32 2027-04-18|ROM|LAZ|32 2027-04-18|SAS|LEC|32 2027-04-18|TOR|GEN|32 2027-04-18|VEN|JUV|32
2027-04-25|CAG|MON|33 2027-04-25|FRO|ROM|33 2027-04-25|GEN|SAS|33 2027-04-25|INT|BOL|33 2027-04-25|JUV|FIO|33
2027-04-25|LAZ|COM|33 2027-04-25|LEC|MIL|33 2027-04-25|NAP|UDI|33 2027-04-25|PAR|ATA|33 2027-04-25|VEN|TOR|33
2027-05-02|ATA|JUV|34 2027-05-02|BOL|FIO|34 2027-05-02|COM|INT|34 2027-05-02|LEC|CAG|34 2027-05-02|MIL|LAZ|34
2027-05-02|MON|VEN|34 2027-05-02|ROM|NAP|34 2027-05-02|SAS|FRO|34 2027-05-02|TOR|PAR|34 2027-05-02|UDI|GEN|34
2027-05-09|FIO|ROM|35 2027-05-09|FRO|ATA|35 2027-05-09|GEN|CAG|35 2027-05-09|INT|LEC|35 2027-05-09|LAZ|SAS|35
2027-05-09|NAP|MON|35 2027-05-09|PAR|MIL|35 2027-05-09|TOR|BOL|35 2027-05-09|UDI|JUV|35 2027-05-09|VEN|COM|35
2027-05-16|BOL|FRO|36 2027-05-16|CAG|TOR|36 2027-05-16|COM|ATA|36 2027-05-16|JUV|INT|36 2027-05-16|LAZ|UDI|36
2027-05-16|LEC|FIO|36 2027-05-16|MIL|ROM|36 2027-05-16|MON|PAR|36 2027-05-16|NAP|GEN|36 2027-05-16|SAS|VEN|36
2027-05-23|ATA|LEC|37 2027-05-23|FIO|MON|37 2027-05-23|FRO|CAG|37 2027-05-23|GEN|BOL|37 2027-05-23|INT|LAZ|37
2027-05-23|PAR|JUV|37 2027-05-23|ROM|COM|37 2027-05-23|TOR|NAP|37 2027-05-23|UDI|SAS|37 2027-05-23|VEN|MIL|37
2027-05-30|BOL|PAR|38 2027-05-30|CAG|ROM|38 2027-05-30|COM|GEN|38 2027-05-30|JUV|FRO|38 2027-05-30|LAZ|FIO|38
2027-05-30|LEC|VEN|38 2027-05-30|MIL|UDI|38 2027-05-30|MON|TOR|38 2027-05-30|NAP|ATA|38 2027-05-30|SAS|INT|38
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
                + f"\n\nFull Serie A table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by the league (TV selections); the day may still move within the weekend. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - SA (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Serie A//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Rome",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Serie A fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:seriea-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("seriea.ics", build_ics(ALL, "Serie A (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Serie A · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("⚽ Serie A calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Serie A {SEASON} calendar</title>
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0a3c8c;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#6fa0ff;--pre:#262626}}}}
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
.tag.next{{background:#e1e9f8;color:#0a3c8c}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><span class="cur">🇮🇹 Serie A</span><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇮🇹 Serie A {SEASON} calendar</h1>
<p class="sub">All times Italy time (CET/CEST) · Updated {updated}</p>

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
<h2>Serie A table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means the kick-off time hasn't been set for TV yet, and the date can still move.<br>Unofficial fan-made calendar, not affiliated with the Serie A or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('SA ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('seriea.ics', 'All Serie A matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('seriea_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('seriea_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
document.getElementById('share').addEventListener('click', async () => {{
  const url = location.href;
  if (navigator.share) {{ try {{ await navigator.share({{title: 'Serie A Calendar', text: 'Serie A calendar for your phone', url}}); }} catch (e) {{}} return; }}
  try {{ await navigator.clipboard.writeText(url); }} catch (e) {{}}
  const c = document.getElementById('copied'); c.style.display = 'block'; setTimeout(() => c.style.display = 'none', 2500);
}});
</script>
</body></html>"""
write("index.html", page)
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote seriea/seriea.ics, {len(CLUBS)} team feeds, index.html")
