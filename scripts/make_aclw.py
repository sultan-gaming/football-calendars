"""AFC Champions League Elite · West auto-updating calendar.

Builds (in the repository root):
  aclw.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aclw")
SITE = "sultan-gaming.github.io/football-calendars/aclw"
CET = ZoneInfo("Asia/Riyadh")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "QAD": "Al Qadsiah",
    "AIN": "Al Ain",
    "HIL": "Al Hilal",
    "EST": "Esteghlal",
    "WAS": "Al Wasl",
    "NSR": "Al Nassr",
    "SAH": "Shabab Al Ahli",
    "AHL": "Al Ahli",
    "SHM": "Al Shamal",
    "ITT": "Al Ittihad",
    "NEF": "Neftchi Fergana",
    "QWJ": "Al Quwa Al Jawiya",
    "SAD": "Al Sadd",
    "PAK": "Pakhtakor",
    "TRC": "Tractor",
    "GHA": "Al Gharafa",
}
CITY = {
    "QAD": "Khobar",
    "AIN": "Al Ain",
    "HIL": "Riyadh",
    "EST": "Tehran",
    "WAS": "Dubai",
    "NSR": "Riyadh",
    "SAH": "Dubai",
    "AHL": "Jeddah",
    "SHM": "Al Shamal",
    "ITT": "Jeddah",
    "NEF": "Fergana",
    "QWJ": "Baghdad",
    "SAD": "Doha",
    "PAK": "Tashkent",
    "TRC": "Tabriz",
    "GHA": "Doha",
}  # used as the event location
COLOUR = {
    "QAD": "❤️💛",
    "AIN": "💜🤍",
    "HIL": "💙🤍",
    "EST": "💙💙",
    "WAS": "💛🖤",
    "NSR": "💛💙",
    "SAH": "❤️🖤",
    "AHL": "💚🤍",
    "SHM": "🤍💙",
    "ITT": "💛🖤",
    "NEF": "🤍💙",
    "QWJ": "💙🤍",
    "SAD": "🤍🤍",
    "PAK": "💚🤍",
    "TRC": "❤️🤍",
    "GHA": "💛💙",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official league phase table
AS_OF = "27 Dec 2026, after Matchday 6 (all 16 clubs have played 6)"
TABLE = {
    "QAD": (1, 6, 4, 2, 0, 11, 14),
    "AIN": (2, 6, 4, 1, 1, 10, 13),
    "HIL": (3, 6, 4, 1, 1, 4, 13),
    "WAS": (4, 6, 4, 0, 2, 5, 12),
    "NSR": (5, 6, 4, 0, 2, 4, 12),
    "AHL": (6, 6, 3, 2, 1, 6, 11),
    "EST": (7, 6, 3, 2, 1, 3, 11),
    "SAH": (8, 6, 3, 0, 3, -6, 9),
    "SHM": (9, 6, 2, 2, 2, 1, 8),
    "ITT": (10, 6, 2, 1, 3, -3, 7),
    "NEF": (11, 6, 1, 3, 2, -2, 6),
    "QWJ": (12, 6, 2, 0, 4, -8, 6),
    "SAD": (13, 6, 1, 2, 3, -1, 5),
    "PAK": (14, 6, 1, 2, 3, -6, 5),
    "TRC": (15, 6, 0, 2, 4, -7, 2),
    "GHA": (16, 6, 0, 0, 6, -11, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2026-12-27", "16:00", "NSR", "WAS", 3),
    ("2027-02-08", "13:45", "PAK", "EST", 7),
    ("2027-02-08", "16:00", "AIN", "QAD", 7),
    ("2027-02-08", "16:00", "TRC", "SAD", 7),
    ("2027-02-08", "18:15", "NSR", "SHM", 7),
    ("2027-02-08", "18:15", "ITT", "GHA", 7),
    ("2027-02-08", "18:15", "QWJ", "SAH", 7),
    ("2027-02-09", "13:45", "NEF", "AHL", 7),
    ("2027-02-09", "16:00", "WAS", "HIL", 7),
    ("2027-02-15", "18:15", "AHL", "AIN", 8),
    ("2027-02-15", "18:15", "HIL", "PAK", 8),
    ("2027-02-15", "18:15", "QAD", "NEF", 8),
    ("2027-02-15", "18:15", "SAD", "ITT", 8),
    ("2027-02-15", "18:15", "EST", "WAS", 8),
    ("2027-02-15", "18:15", "GHA", "TRC", 8),
    ("2027-02-15", "18:15", "SAH", "NSR", 8),
    ("2027-02-15", "18:15", "SHM", "QWJ", 8),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'AIN', 'QAD'})] = []
H2H[frozenset({'ITT', 'GHA'})] = [('10 Feb 2026', 'ITT', 7, 0, 'GHA', 'AFC Champions League Elite')]
H2H[frozenset({'NEF', 'AHL'})] = []
H2H[frozenset({'NSR', 'SHM'})] = []
H2H[frozenset({'NSR', 'WAS'})] = [('19 Apr 2026', 'WAS', 0, 4, 'NSR', 'AFC Champions League Two'), ('03 Feb 2025', 'NSR', 4, 0, 'WAS', 'AFC Champions League Elite'), ('07 May 2019', 'NSR', 3, 1, 'WAS', 'AFC Champions League Elite'), ('04 Mar 2019', 'WAS', 1, 0, 'NSR', 'AFC Champions League Elite')]
H2H[frozenset({'PAK', 'EST'})] = [('25 Nov 2024', 'EST', 0, 0, 'PAK', 'AFC Champions League Elite'), ('26 Sep 2020', 'PAK', 2, 1, 'EST', 'AFC Champions League Elite')]
H2H[frozenset({'QWJ', 'SAH'})] = []
H2H[frozenset({'TRC', 'SAD'})] = [('10 Feb 2026', 'TRC', 0, 2, 'SAD', 'AFC Champions League Elite')]
H2H[frozenset({'WAS', 'HIL'})] = [('18 Feb 2025', 'WAS', 0, 2, 'HIL', 'AFC Champions League Elite')]

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'PAK', 'EST'})] = [('25 Nov 2024', 'EST', 0, 0, 'PAK', 'AFC Champions League Elite'), ('26 Sep 2020', 'PAK', 2, 1, 'EST', 'AFC Champions League Elite'), ('19 Apr 2011', 'PAK', 2, 1, 'EST', 'AFC Champions League Elite'), ('06 Apr 2011', 'EST', 4, 2, 'PAK', 'AFC Champions League Elite'), ('09 May 2007', 'EST', 0, 3, 'PAK', 'AFC Champions League Elite')]

# ---- update 2026-12-27 (rearranged Matchday 3 match; the before table includes AHL 4-0 SAH and GHA 1-3 NSR of 8 Dec)
BEFORE[('2026-12-27', 'NSR', 'WAS')] = ("27 Dec 2026, before NSR vs WAS", {'QAD': (1, 6, 4, 2, 0, 11, 14), 'AIN': (2, 6, 4, 1, 1, 10, 13), 'HIL': (3, 6, 4, 1, 1, 4, 13), 'NSR': (4, 5, 4, 0, 1, 5, 12), 'AHL': (5, 6, 3, 2, 1, 6, 11), 'EST': (6, 6, 3, 2, 1, 3, 11), 'WAS': (7, 5, 3, 0, 2, 4, 9), 'SAH': (8, 6, 3, 0, 3, -6, 9), 'SHM': (9, 6, 2, 2, 2, 1, 8), 'ITT': (10, 6, 2, 1, 3, -3, 7), 'NEF': (11, 6, 1, 3, 2, -2, 6), 'QWJ': (12, 6, 2, 0, 4, -8, 6), 'SAD': (13, 6, 1, 2, 3, -1, 5), 'PAK': (14, 6, 1, 2, 3, -6, 5), 'TRC': (15, 6, 0, 2, 4, -7, 2), 'GHA': (16, 6, 0, 0, 6, -11, 0)})
RESULTS[('2026-12-27', 'NSR', 'WAS')] = ("1-2", dict(TABLE))
DETAILS[('2026-12-27', 'NSR', 'WAS')] = {'ht': '0-1', 'goals': [(18, 'WAS', 'Serginho', 'Mehdi Taremi'), (66, 'WAS', 'Mehdi Taremi', 'Nicolás Giménez'), ('90+3', 'NSR', 'Mohammed Marran', 'Yassine Sallem')], 'cards': [(9, 'WAS', 'Gabriel Vareta', 'Yellow'), (27, 'NSR', 'Aiman Yahya', 'Yellow'), (29, 'NSR', 'Salem Al Najdi', 'Yellow'), (88, 'NSR', 'Salem Al Najdi', 'Red (second yellow)')], 'subs': [(31, 'NSR', 'Hayder Abdulkareem', 'Kingsley Coman'), (68, 'NSR', 'Mohammed Marran', 'Saad Haqawi'), (68, 'NSR', 'Abdulrahman Sufyani', 'Abdulrahman Ghareeb'), (77, 'NSR', 'Saad Al Nasser', 'Majed Qasheesh'), (77, 'NSR', 'Yassine Sallem', 'Sami Al-Najei'), (77, 'WAS', 'Ali Saleh', 'Brahian Palacios'), (89, 'WAS', 'Siaka Sidibe', 'Serginho'), ('90+1', 'WAS', 'Matheus Saldanha', 'Mehdi Taremi')], 'stats': {'Possession %': (64, 36), 'Shots': (11, 11), 'On target': (5, 5), 'Corners': (5, 5), 'Fouls': (8, 18), 'Saves': (3, 4)}, 'referee': 'Ammar Ebrahim Hasan Mahfoodh (Bahrain)'}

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
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - ACLE (MD {md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-03-02", "19:15", "🏆 ACLE Round of 16 · 1st legs (dates TBC)"),
    ("2027-03-09", "19:15", "🏆 ACLE Round of 16 · 2nd legs (dates TBC)"),
    ("2027-05-01", "17:00", "🏆 ACLE FINAL (Finals stage, Saudi Arabia · details TBC)"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//AFC Champions League Elite · West//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Asia/Riyadh",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "AFC Champions League Elite · West fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:aclw-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
        out += ["BEGIN:VEVENT", f"UID:aclw-{SEASON}-ko-{d}@claude", f"DTSTAMP:{STAMP}",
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


write("aclw.ics", build_ics(ALL, "AFC Champions League Elite · West (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"AFC Champions League Elite · West · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("🌏 AFC Champions League Elite · West calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko):%a %d %b, %H:%M}</b> · {_h.escape(t.replace("🏆 ACLE ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AFC Champions League Elite · West {SEASON} calendar</title>
{_share.head("aclw")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0b5a8c;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#5ab2ff;--pre:#262626}}}}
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
.tag.next{{background:#dceefc;color:#0b5a8c}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><span class="cur">🌏 ACL Elite West</span><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🌏 AFC Champions League Elite · West {SEASON} calendar</h1>
<p class="sub">All times Saudi time (AST, UTC+3) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("aclw")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>League phase table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}. 1–8: Round of 16 · 9–16: out.</p></div>\n<h2>Knockout dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the before-match table, then the match report and full table · knockout dates are in every club's calendar until the draws decide the ties.<br>Unofficial fan-made calendar, not affiliated with the organisers or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('ACLE ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('aclw.ics', 'All AFC Champions League Elite · West matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('aclw_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('aclw_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("aclw")}
</body></html>"""
write("index.html", _share.finish(page, "aclw"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote aclw/aclw.ics, {len(CLUBS)} team feeds, index.html")
