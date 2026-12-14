"""La Liga auto-updating calendar.

Builds (in the repository root):
  laliga.ics          all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (Spain time)

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "laliga")
SITE = "sultan-gaming.github.io/football-calendars/laliga"
MADRID = ZoneInfo("Europe/Madrid")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ALA": "Deportivo Alavés", "ATH": "Athletic Club", "ATM": "Atlético de Madrid",
    "BAR": "FC Barcelona", "BET": "Real Betis", "CEL": "Celta de Vigo",
    "DEP": "Deportivo de La Coruña", "ELC": "Elche", "ESP": "Espanyol",
    "GET": "Getafe", "LEV": "Levante", "MAL": "Málaga", "OSA": "Osasuna",
    "RAC": "Racing de Santander", "RAY": "Rayo Vallecano", "RMA": "Real Madrid",
    "RSO": "Real Sociedad", "SEV": "Sevilla", "VAL": "Valencia", "VIL": "Villarreal",
}
CITY = {
    "ALA": "Vitoria-Gasteiz", "ATH": "Bilbao", "ATM": "Madrid", "BAR": "Barcelona",
    "BET": "Seville", "CEL": "Vigo", "DEP": "A Coruña", "ELC": "Elche",
    "ESP": "Cornellà (Barcelona)", "GET": "Getafe (Madrid)", "LEV": "Valencia",
    "MAL": "Málaga", "OSA": "Pamplona", "RAC": "Santander", "RAY": "Madrid",
    "RMA": "Madrid", "RSO": "San Sebastián", "SEV": "Seville", "VAL": "Valencia",
    "VIL": "Villarreal",
}
COLOUR = {  # home shirts as heart emoji (closest colours)
    "ALA": "💙💙", "ATH": "❤️🖤", "ATM": "❤️🤍", "BAR": "❤️💙", "BET": "💚🤍",
    "CEL": "🩵🩵", "DEP": "💙🤍", "ELC": "🤍💚", "ESP": "🤍💙", "GET": "💙🖤",
    "LEV": "💙❤️", "MAL": "🩵🤍", "OSA": "❤️💙", "RAC": "💚💚", "RAY": "🤍❤️",
    "RMA": "🤍💛", "RSO": "💙🤍", "SEV": "🤍🤍", "VAL": "🤍🖤", "VIL": "💛💛",
}

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official LaLiga table
AS_OF = "14 Dec 2026, after Matchday 16 (Espanyol v Celta to play)"
TABLE = {
    "BAR": (1, 17, 16, 0, 1, 50, 48), "RMA": (2, 17, 13, 1, 3, 30, 40),
    "ATM": (3, 17, 11, 2, 4, 15, 35), "BET": (4, 16, 9, 4, 3, 5, 31),
    "SEV": (5, 16, 7, 5, 4, 5, 26), "RSO": (6, 17, 8, 1, 8, -6, 25),
    "ATH": (7, 16, 6, 6, 4, 9, 24), "VIL": (8, 16, 7, 3, 6, 6, 24),
    "ALA": (9, 16, 5, 6, 5, 1, 21), "RAC": (10, 16, 6, 3, 7, -11, 21),
    "DEP": (11, 16, 4, 7, 5, -4, 19), "OSA": (12, 16, 5, 4, 7, -13, 19),
    "RAY": (13, 16, 5, 3, 8, -12, 18), "ESP": (14, 15, 4, 5, 6, 0, 17),
    "VAL": (15, 16, 4, 5, 7, -8, 17), "CEL": (16, 15, 2, 7, 6, -5, 13),
    "LEV": (17, 16, 2, 7, 7, -8, 13), "GET": (18, 16, 3, 4, 9, -18, 13),
    "ELC": (19, 16, 2, 6, 8, -9, 12), "MAL": (20, 16, 0, 5, 11, -27, 5),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until LaLiga sets the time.
FIX = [
    ("2026-12-14", "20:00", "ESP", "CEL", 16),
    ("2026-12-19", "13:00", "SEV", "RAC", 17), ("2026-12-19", "15:15", "VAL", "ESP", 17),
    ("2026-12-19", "17:30", "OSA", "VIL", 17), ("2026-12-19", "20:00", "BAR", "RSO", 17),
    ("2026-12-20", "13:00", "RAY", "MAL", 17), ("2026-12-20", "15:15", "CEL", "ATM", 17),
    ("2026-12-20", "17:30", "GET", "LEV", 17), ("2026-12-20", "17:30", "ALA", "ELC", 17),
    ("2026-12-20", "20:00", "DEP", "RMA", 17), ("2026-12-21", "20:00", "ATH", "BET", 17),
    ("2027-01-02", "13:00", "RAY", "ATM", 18), ("2027-01-02", "15:15", "LEV", "VAL", 18),
    ("2027-01-02", "17:30", "RSO", "OSA", 18), ("2027-01-02", "20:00", "ESP", "BAR", 18),
    ("2027-01-03", "13:00", "VIL", "SEV", 18), ("2027-01-03", "15:15", "RMA", "GET", 18),
    ("2027-01-03", "17:30", "RAC", "ATH", 18), ("2027-01-03", "17:30", "MAL", "ELC", 18),
    ("2027-01-03", "20:00", "CEL", "DEP", 18), ("2027-01-04", "20:00", "BET", "ALA", 18),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {
    frozenset({"ESP", "CEL"}): [
        ("14 Feb 2026", "ESP", 2, 2, "CEL", "LaLiga"),
        ("30 Nov 2025", "CEL", 0, 1, "ESP", "LaLiga"),
        ("12 Apr 2025", "CEL", 0, 2, "ESP", "LaLiga"),
        ("30 Nov 2024", "ESP", 3, 1, "CEL", "LaLiga"),
        ("18 Mar 2023", "ESP", 1, 3, "CEL", "LaLiga"),
    ],
}

TBC_RAW = """
2027-01-10|ATH|VIL|19 2027-01-10|ELC|GET|19 2027-01-10|RMA|LEV|19 2027-01-10|OSA|BAR|19 2027-01-10|DEP|RAY|19
2027-01-10|ATM|RAC|19 2027-01-10|ALA|RSO|19 2027-01-10|SEV|CEL|19 2027-01-10|ESP|BET|19 2027-01-10|VAL|MAL|19
2027-01-17|MAL|RMA|20 2027-01-17|BAR|ELC|20 2027-01-17|VIL|ALA|20 2027-01-17|RAC|OSA|20 2027-01-17|LEV|ESP|20
2027-01-17|CEL|VAL|20 2027-01-17|GET|ATH|20 2027-01-17|RAY|SEV|20 2027-01-17|BET|DEP|20 2027-01-17|ATM|RSO|20
2027-01-24|RMA|BET|21 2027-01-24|GET|OSA|21 2027-01-24|VAL|SEV|21 2027-01-24|ELC|RAY|21 2027-01-24|ALA|BAR|21
2027-01-24|RSO|MAL|21 2027-01-24|RAC|CEL|21 2027-01-24|ATH|LEV|21 2027-01-24|ESP|VIL|21 2027-01-24|DEP|ATM|21
2027-01-31|BET|ELC|22 2027-01-31|RAY|RMA|22 2027-01-31|ATM|ESP|22 2027-01-31|CEL|GET|22 2027-01-31|VIL|RAC|22
2027-01-31|LEV|RSO|22 2027-01-31|BAR|VAL|22 2027-01-31|SEV|ATH|22 2027-01-31|OSA|DEP|22 2027-01-31|MAL|ALA|22
2027-02-07|ATH|OSA|23 2027-02-07|ALA|CEL|23 2027-02-07|BET|SEV|23 2027-02-07|ELC|LEV|23 2027-02-07|ESP|RAY|23
2027-02-07|GET|VIL|23 2027-02-07|DEP|MAL|23 2027-02-07|VAL|RAC|23
2027-02-14|SEV|ESP|24 2027-02-14|OSA|ATM|24 2027-02-14|CEL|RAY|24 2027-02-14|VIL|BAR|24 2027-02-14|RSO|BET|24
2027-02-14|ELC|DEP|24 2027-02-14|VAL|ALA|24 2027-02-14|LEV|MAL|24 2027-02-14|RAC|GET|24 2027-02-14|RMA|ATH|24
2027-02-21|ALA|RAC|25 2027-02-21|MAL|BET|25 2027-02-21|VIL|VAL|25 2027-02-21|BAR|LEV|25 2027-02-21|ATH|CEL|25
2027-02-21|ESP|OSA|25 2027-02-21|SEV|RMA|25 2027-02-21|ATM|ELC|25 2027-02-21|DEP|RSO|25 2027-02-21|RAY|GET|25
2027-02-28|CEL|ESP|26 2027-02-28|LEV|DEP|26 2027-02-28|MAL|ATM|26 2027-02-28|OSA|SEV|26 2027-02-28|RMA|VAL|26
2027-02-28|GET|ALA|26 2027-02-28|ATH|BAR|26 2027-02-28|RAC|RAY|26 2027-02-28|BET|VIL|26 2027-02-28|RSO|ELC|26
2027-03-07|BAR|BET|27 2027-03-07|ELC|MAL|27 2027-03-07|ALA|ATH|27 2027-03-07|RAY|OSA|27 2027-03-07|SEV|RSO|27
2027-03-07|ATM|CEL|27 2027-03-07|VIL|RMA|27 2027-03-07|VAL|LEV|27 2027-03-07|DEP|GET|27 2027-03-07|ESP|RAC|27
2027-03-14|OSA|CEL|28 2027-03-14|ELC|VIL|28 2027-03-14|ALA|SEV|28 2027-03-14|ATH|VAL|28 2027-03-14|BET|LEV|28
2027-03-14|RAC|ATM|28 2027-03-14|MAL|RAY|28 2027-03-14|GET|RSO|28 2027-03-14|BAR|DEP|28 2027-03-14|RMA|ESP|28
2027-03-21|VIL|MAL|29 2027-03-21|SEV|ELC|29 2027-03-21|LEV|OSA|29 2027-03-21|CEL|RMA|29 2027-03-21|RAY|BAR|29
2027-03-21|RSO|ALA|29 2027-03-21|ESP|ATH|29 2027-03-21|RAC|BET|29 2027-03-21|VAL|DEP|29 2027-03-21|ATM|GET|29
2027-04-04|LEV|RAY|30 2027-04-04|BAR|SEV|30 2027-04-04|MAL|OSA|30 2027-04-04|ATH|RAC|30 2027-04-04|DEP|VIL|30
2027-04-04|RSO|VAL|30 2027-04-04|ELC|ALA|30 2027-04-04|RMA|ATM|30 2027-04-04|GET|ESP|30 2027-04-04|BET|CEL|30
2027-04-11|RAY|RSO|31 2027-04-11|ESP|MAL|31 2027-04-11|VIL|ATH|31 2027-04-11|ALA|BET|31 2027-04-11|VAL|GET|31
2027-04-11|SEV|DEP|31 2027-04-11|CEL|ELC|31 2027-04-11|RAC|BAR|31 2027-04-11|OSA|RMA|31 2027-04-11|ATM|LEV|31
2027-04-18|ATM|SEV|32 2027-04-18|BAR|ESP|32 2027-04-18|LEV|VIL|32 2027-04-18|RSO|RAC|32 2027-04-18|MAL|VAL|32
2027-04-18|DEP|CEL|32 2027-04-18|ELC|OSA|32 2027-04-18|ALA|RAY|32 2027-04-18|BET|ATH|32 2027-04-18|GET|RMA|32
2027-04-21|GET|BET|33 2027-04-21|VAL|RAY|33 2027-04-21|CEL|BAR|33 2027-04-21|OSA|ALA|33 2027-04-21|RMA|ELC|33
2027-04-21|ATH|DEP|33 2027-04-21|RAC|MAL|33 2027-04-21|VIL|ATM|33 2027-04-21|SEV|LEV|33 2027-04-21|ESP|RSO|33
2027-05-02|DEP|RAC|34 2027-05-02|CEL|SEV|34 2027-05-02|RSO|ATH|34 2027-05-02|BAR|OSA|34 2027-05-02|RAY|VIL|34
2027-05-02|MAL|GET|34 2027-05-02|BET|VAL|34 2027-05-02|ELC|ESP|34 2027-05-02|LEV|RMA|34 2027-05-02|ATM|ALA|34
2027-05-09|VAL|ATM|35 2027-05-09|OSA|RSO|35 2027-05-09|ALA|LEV|35 2027-05-09|ATH|MAL|35 2027-05-09|RAC|SEV|35
2027-05-09|RAY|DEP|35 2027-05-09|BET|ESP|35 2027-05-09|RMA|BAR|35 2027-05-09|GET|ELC|35 2027-05-09|VIL|CEL|35
2027-05-16|ATM|RAY|36 2027-05-16|SEV|VIL|36 2027-05-16|RSO|BAR|36 2027-05-16|ELC|ATH|36 2027-05-16|MAL|CEL|36
2027-05-16|DEP|ALA|36 2027-05-16|LEV|GET|36 2027-05-16|ESP|VAL|36 2027-05-16|RMA|RAC|36 2027-05-16|OSA|BET|36
2027-05-23|RAY|BET|37 2027-05-23|BAR|MAL|37 2027-05-23|VAL|ELC|37 2027-05-23|CEL|RSO|37 2027-05-23|ATM|ATH|37
2027-05-23|ALA|RMA|37 2027-05-23|SEV|GET|37 2027-05-23|VIL|OSA|37 2027-05-23|RAC|LEV|37 2027-05-23|DEP|ESP|37
2027-05-30|LEV|CEL|38 2027-05-30|RMA|DEP|38 2027-05-30|BET|ATM|38 2027-05-30|RSO|VIL|38 2027-05-30|MAL|SEV|38
2027-05-30|ELC|RAC|38 2027-05-30|ATH|RAY|38 2027-05-30|ESP|ALA|38 2027-05-30|GET|BAR|38 2027-05-30|OSA|VAL|38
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
                + f"\n\nFull LaLiga table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by LaLiga. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - LaLiga (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//LaLiga//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Madrid",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "LaLiga fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:laliga-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("laliga.ics", build_ics(ALL, "LaLiga (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"LaLiga · {CLUBS[c]}", team=c))

# ---------------------------------------------------------------- preview page
def es_time(date, ko):
    if not ko:
        return None
    return datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(MADRID)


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
updated = datetime.now(timezone.utc).astimezone(MADRID).strftime("%d %b %Y, %H:%M %Z")
SHARE_PAGE = f"https://{SITE}/"
SHARE_TEXT = ("⚽ LaLiga calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LaLiga {SEASON} calendar</title>
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#c8102e;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#ff5a6e;--pre:#262626}}}}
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
.tag.next{{background:#fde3e7;color:#a00d25}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><span class="cur">🇪🇸 LaLiga</span><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>⚽ LaLiga {SEASON} calendar</h1>
<p class="sub">All times Spain (CET/CEST) · Updated {updated}</p>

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
<h2>LaLiga table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means LaLiga hasn't set the kick-off time yet.<br>Unofficial fan-made calendar, not affiliated with LaLiga or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('LaLiga ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('laliga.ics', 'All LaLiga matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('ll_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('ll_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
document.getElementById('share').addEventListener('click', async () => {{
  const url = location.href;
  if (navigator.share) {{ try {{ await navigator.share({{title: 'LaLiga Calendar', text: 'LaLiga calendar for your phone', url}}); }} catch (e) {{}} return; }}
  try {{ await navigator.clipboard.writeText(url); }} catch (e) {{}}
  const c = document.getElementById('copied'); c.style.display = 'block'; setTimeout(() => c.style.display = 'none', 2500);
}});
</script>
</body></html>"""
write("index.html", page)
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote laliga.ics, {len(CLUBS)} team feeds, index.html")
