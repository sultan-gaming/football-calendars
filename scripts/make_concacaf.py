"""Concacaf Champions Cup auto-updating calendar.

Builds (in the repository root):
  concacaf.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "concacaf")
SITE = "sultan-gaming.github.io/football-calendars/concacaf"
CET = ZoneInfo("America/New_York")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "MIA": "Inter Miami",
    "NSH": "Nashville SC",
    "VAN": "Vancouver Whitecaps",
    "NE": "New England Revolution",
    "STL": "St. Louis City SC",
    "FOR": "Forge FC",
    "CAV": "Cavalry FC",
    "OTT": "Atlético Ottawa",
    "AME": "Club América",
    "CAZ": "Cruz Azul",
    "TIG": "Tigres UANL",
    "PUM": "Pumas UNAM",
    "GDL": "Guadalajara",
    "PAC": "Pachuca",
    "TOL": "Toluca",
    "MTY": "Monterrey",
    "LEO": "León",
    "OLI": "Olimpia",
    "CAR": "Cartaginés",
    "ALA": "Alajuelense",
    "MOT": "Motagua",
    "MAR": "Marathón",
    "SAP": "Saprissa",
    "MPL": "Mount Pleasant",
    "PMU": "Portmore United",
    "DAL": "FC Dallas",
    "VIO": "Violette AC",
}
CITY = {
    "MIA": "Miami",
    "NSH": "Nashville",
    "VAN": "Vancouver",
    "NE": "Foxborough",
    "STL": "St. Louis",
    "FOR": "Hamilton",
    "CAV": "Calgary",
    "OTT": "Ottawa",
    "AME": "Mexico City",
    "CAZ": "Mexico City",
    "TIG": "Monterrey",
    "PUM": "Mexico City",
    "GDL": "Guadalajara",
    "PAC": "Pachuca",
    "TOL": "Toluca",
    "MTY": "Monterrey",
    "LEO": "León",
    "OLI": "Tegucigalpa",
    "CAR": "Cartago",
    "ALA": "Alajuela",
    "MOT": "Tegucigalpa",
    "MAR": "San Pedro Sula",
    "SAP": "San José (Costa Rica)",
    "MPL": "Mount Pleasant (Jamaica)",
    "PMU": "Kingston (Jamaica)",
    "DAL": "Frisco",
    "VIO": "Kingston (Jamaica)",
}  # used as the event location
COLOUR = {
    "MIA": "🩷🖤",
    "NSH": "💛💙",
    "VAN": "💙🤍",
    "NE": "💙❤️",
    "STL": "❤️💙",
    "FOR": "🧡🖤",
    "CAV": "❤️💚",
    "OTT": "❤️🤍",
    "AME": "💛💙",
    "CAZ": "💙🤍",
    "TIG": "💛💙",
    "PUM": "💙💛",
    "GDL": "❤️🤍",
    "PAC": "💙🤍",
    "TOL": "❤️🤍",
    "MTY": "💙🤍",
    "LEO": "💚🤍",
    "OLI": "🤍💙",
    "CAR": "💙🤍",
    "ALA": "❤️🖤",
    "MOT": "💙🤍",
    "MAR": "💚❤️",
    "SAP": "💜🤍",
    "MPL": "💙🤍",
    "PMU": "🖤🤍",
    "DAL": "❤️💙",
    "VIO": "💙🤍",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# cup competition: no table (zeros kept only so shared helpers work)
AS_OF = "—"
TABLE = {
    "MIA": (1, 0, 0, 0, 0, 0, 0),
    "NSH": (2, 0, 0, 0, 0, 0, 0),
    "VAN": (3, 0, 0, 0, 0, 0, 0),
    "NE": (4, 0, 0, 0, 0, 0, 0),
    "STL": (5, 0, 0, 0, 0, 0, 0),
    "FOR": (6, 0, 0, 0, 0, 0, 0),
    "CAV": (7, 0, 0, 0, 0, 0, 0),
    "OTT": (8, 0, 0, 0, 0, 0, 0),
    "AME": (9, 0, 0, 0, 0, 0, 0),
    "CAZ": (10, 0, 0, 0, 0, 0, 0),
    "TIG": (11, 0, 0, 0, 0, 0, 0),
    "PUM": (12, 0, 0, 0, 0, 0, 0),
    "GDL": (13, 0, 0, 0, 0, 0, 0),
    "PAC": (14, 0, 0, 0, 0, 0, 0),
    "TOL": (15, 0, 0, 0, 0, 0, 0),
    "MTY": (16, 0, 0, 0, 0, 0, 0),
    "LEO": (17, 0, 0, 0, 0, 0, 0),
    "OLI": (18, 0, 0, 0, 0, 0, 0),
    "CAR": (19, 0, 0, 0, 0, 0, 0),
    "ALA": (20, 0, 0, 0, 0, 0, 0),
    "MOT": (21, 0, 0, 0, 0, 0, 0),
    "MAR": (22, 0, 0, 0, 0, 0, 0),
    "SAP": (23, 0, 0, 0, 0, 0, 0),
    "MPL": (24, 0, 0, 0, 0, 0, 0),
    "PMU": (25, 0, 0, 0, 0, 0, 0),
    "DAL": (26, 0, 0, 0, 0, 0, 0),
    "VIO": (27, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
# Dates are UTC dates: an evening kick-off in the Americas is usually the next day in UTC.
FIX = [
    ("2027-02-03", "00:00", "CAV", "TIG", "Round One, 1st leg"),
    ("2027-02-03", "02:00", "SAP", "GDL", "Round One, 1st leg"),
    ("2027-02-04", "00:00", "OTT", "MTY", "Round One, 1st leg"),
    ("2027-02-04", "02:00", "VIO", "PAC", "Round One, 1st leg"),
    ("2027-02-05", "02:00", "OLI", "LEO", "Round One, 1st leg"),
    ("2027-02-17", "00:00", "NE", "NSH", "Round One, 1st leg"),
    ("2027-02-17", "02:00", "CAR", "MIA", "Round One, 1st leg"),
    ("2027-02-18", "01:00", "MAR", "DAL", "Round One, 1st leg"),
    ("2027-02-18", "03:00", "MOT", "STL", "Round One, 1st leg"),
    ("2027-02-18", "23:00", "PMU", "PUM", "Round One, 1st leg"),
    ("2027-02-19", "01:00", "FOR", "AME", "Round One, 1st leg"),
    ("2027-02-10", "01:00", "TIG", "CAV", "Round One, 2nd leg"),
    ("2027-02-10", "03:00", "GDL", "SAP", "Round One, 2nd leg"),
    ("2027-02-11", "01:00", "LEO", "OLI", "Round One, 2nd leg"),
    ("2027-02-11", "03:00", "MTY", "OTT", "Round One, 2nd leg"),
    ("2027-02-12", "02:00", "PAC", "VIO", "Round One, 2nd leg"),
    ("2027-02-24", "00:00", "MIA", "CAR", "Round One, 2nd leg"),
    ("2027-02-24", "02:00", "NSH", "NE", "Round One, 2nd leg"),
    ("2027-02-25", "01:00", "STL", "MOT", "Round One, 2nd leg"),
    ("2027-02-25", "03:00", "AME", "FOR", "Round One, 2nd leg"),
    ("2027-02-26", "01:00", "DAL", "MAR", "Round One, 2nd leg"),
    ("2027-02-26", "03:00", "PUM", "PMU", "Round One, 2nd leg"),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match
H2H[frozenset({"NE", "NSH"})] = [("13 May 2026", "NE", 0, 3, "NSH", "MLS"), ("21 Feb 2026", "NSH", 4, 1, "NE", "MLS"), ("25 Jun 2025", "NE", 2, 3, "NSH", "MLS"), ("22 Feb 2025", "NSH", 0, 0, "NE", "MLS"), ("28 Sep 2024", "NE", 1, 0, "NSH", "MLS")]
H2H[frozenset({"SAP", "GDL"})] = [("18 Aug 1963", "SAP", 0, 2, "GDL", "Champions Cup"), ("14 Aug 1963", "SAP", 0, 1, "GDL", "Champions Cup")]
# No earlier competitive meeting found (ESPN schedules back to 2007 checked)
for _p in ("CAV TIG", "OTT MTY", "VIO PAC", "OLI LEO", "CAR MIA", "MAR DAL", "MOT STL", "PMU PUM", "FOR AME"):
    H2H[frozenset(_p.split())] = []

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
    games = games[:5]
    wa = sum(1 for _, h, hg, ag, aw, _c in games if (h == a and hg > ag) or (aw == a and ag > hg))
    wb = sum(1 for _, h, hg, ag, aw, _c in games if (h == b and hg > ag) or (aw == b and ag > hg))
    dr = len(games) - wa - wb
    pl = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    n = len(games)
    if not n:
        return "HEAD TO HEAD\n  No earlier competitive meeting found."
    lines = [f"HEAD TO HEAD (last {n} meeting{'s' if n != 1 else ''})"]
    for d, h, hg, ag, aw, c in games:
        lines.append(f"  {d}  {h} {hg}-{ag} {aw}  ({c})")
    lines.append(f"  {a} {pl(wa, 'win')} · {pl(dr, 'draw')} · {b} {pl(wb, 'win')}")
    if n < 5:
        lines.append(f"  Only {n} competitive meeting{'s' if n != 1 else ''} found.")
    return "\n".join(lines)


def two_team(h, a, table=None, asof=None, h2h=False):
    lines = []  # cup: no table
    if h2h:
        t = h2h_text(h, a)
        if t:
            lines += ["", t]
    return "\n".join(lines).strip()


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
        return report(key, score)
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by Concacaf. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - CCC ({md})"


# Knockout placeholders (UTC): (date, time or None, title, codes of the clubs that can play in it, or None for all).
# Replaced by real ties once the clubs are known. Times announced by Concacaf on 22 Dec 2026.
KNOCKOUT = [
    ("2027-03-10", "01:00", "🌎 CCC R16, 1st leg: LEO/OLI vs TIG/CAV", "LEO OLI TIG CAV"),
    ("2027-03-10", "01:00", "🌎 CCC R16, 1st leg: DAL/MAR vs VAN", "DAL MAR VAN"),
    ("2027-03-10", "03:00", "🌎 CCC R16, 1st leg: PUM/PMU vs TOL", "PUM PMU TOL"),
    ("2027-03-10", "23:30", "🌎 CCC R16, 1st leg: MIA/CAR vs CAZ", "MIA CAR CAZ"),
    ("2027-03-11", "01:30", "🌎 CCC R16, 1st leg: AME/FOR vs ALA", "AME FOR ALA"),
    ("2027-03-11", "03:30", "🌎 CCC R16, 1st leg: PAC/VIO vs GDL/SAP", "PAC VIO GDL SAP"),
    ("2027-03-12", "01:00", "🌎 CCC R16, 1st leg: STL/MOT vs MPL", "STL MOT MPL"),
    ("2027-03-12", "03:00", "🌎 CCC R16, 1st leg: MTY/OTT vs NSH/NE", "MTY OTT NSH NE"),
    ("2027-03-17", "01:00", "🌎 CCC R16, 2nd leg: CAZ vs MIA/CAR", "CAZ MIA CAR"),
    ("2027-03-17", "03:00", "🌎 CCC R16, 2nd leg: TIG/CAV vs LEO/OLI", "TIG CAV LEO OLI"),
    ("2027-03-17", "03:00", "🌎 CCC R16, 2nd leg: ALA vs AME/FOR", "ALA AME FOR"),
    ("2027-03-18", "01:00", "🌎 CCC R16, 2nd leg: TOL vs PUM/PMU", "TOL PUM PMU"),
    ("2027-03-18", "02:00", "🌎 CCC R16, 2nd leg: VAN vs DAL/MAR", "VAN DAL MAR"),
    ("2027-03-18", "03:00", "🌎 CCC R16, 2nd leg: GDL/SAP vs PAC/VIO", "GDL SAP PAC VIO"),
    ("2027-03-18", "22:30", "🌎 CCC R16, 2nd leg: MPL vs STL/MOT", "MPL STL MOT"),
    ("2027-03-19", "00:30", "🌎 CCC R16, 2nd leg: NSH/NE vs MTY/OTT", "NSH NE MTY OTT"),
    ("2027-04-06", None, "🌎 CCC Quarter-finals · 1st legs (6–8 Apr)", None),
    ("2027-04-13", None, "🌎 CCC Quarter-finals · 2nd legs (13–15 Apr)", None),
    ("2027-04-27", None, "🌎 CCC Semi-finals · 1st legs (27–29 Apr)", None),
    ("2027-05-04", None, "🌎 CCC Semi-finals · 2nd legs (4–6 May)", None),
    ("2027-06-05", None, "🌎 CCC FINAL (single match)", None),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Concacaf Champions Cup//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:America/New_York",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Concacaf Champions Cup fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:concacaf-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
    for i, (d, ko, ttl, who) in enumerate(KNOCKOUT):
        if team and who and team not in who.split():
            continue
        if ko:
            st = datetime.strptime(f"{d} {ko}", "%Y-%m-%d %H:%M")
            when = [f"DTSTART:{st:%Y%m%dT%H%M%S}Z", f"DTEND:{st + timedelta(hours=2):%Y%m%dT%H%M%S}Z"]
        else:
            d0 = datetime.strptime(d, "%Y-%m-%d")
            when = [f"DTSTART;VALUE=DATE:{d0:%Y%m%d}", f"DTEND;VALUE=DATE:{d0 + timedelta(days=1):%Y%m%d}", "TRANSP:TRANSPARENT"]
        out += ["BEGIN:VEVENT", f"UID:concacaf-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
                fold(f"SUMMARY:{esc(ttl)}"),
                fold(f"DESCRIPTION:{esc('Clubs depend on the earlier rounds. Replaced with the real match once known. Updates automatically.')}"),
                "END:VEVENT"]
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


write("concacaf.ics", build_ics(ALL, "Concacaf Champions Cup (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Concacaf Champions Cup · {CLUBS[c]}", team=c))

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
    d = t or datetime.strptime(date, "%Y-%m-%d")  # local (ET) day, not the UTC one
    day = d.strftime("%Y-%m-%d")
    month = d.strftime("%B %Y")
    if month != last_month:
        cards.append(f'<h2 class="mo" data-month="{month}">{month}</h2>')
        last_month = month
    if day != last_day:
        cards.append(f'<div class="day" data-day="{day}">{d.strftime("%a %d %b")}</div>')
        last_day = day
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
        notes = f'<details class="nxd"><summary>Head to head</summary><pre>{_h.escape(body)}</pre></details>' if body else ""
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
SHARE_TEXT = ("🌎 Concacaf Champions Cup calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🌎 CCC ", ""))}</div>' for d, ko, t, _w in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Concacaf Champions Cup {SEASON} calendar</title>
{_share.head("concacaf")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#1d1d6b;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#7c83ff;--pre:#262626}}}}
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
.tag.next{{background:#e1e3fb;color:#1d1d6b}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><span class="cur">🌎 Concacaf CC</span><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🌎 Concacaf Champions Cup {SEASON} calendar</h1>
<p class="sub">All times US Eastern Time (ET) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("concacaf")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Round dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the match report · later-round dates are in the calendars until the clubs are known. All 27 clubs are in: Cruz Azul, Toluca, Vancouver, Alajuelense and Mount Pleasant start in the Round of 16.<br>Unofficial fan-made calendar, not affiliated with the organisers or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('CCC ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('concacaf.ics', 'All Concacaf Champions Cup matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('concacaf_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('concacaf_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("concacaf")}
</body></html>"""
write("index.html", _share.finish(page, "concacaf"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote concacaf/concacaf.ics, {len(CLUBS)} team feeds, index.html")
