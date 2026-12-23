"""Coppa Italia auto-updating calendar.

Builds (in the repository root):
  coppaitalia.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "coppaitalia")
SITE = "sultan-gaming.github.io/football-calendars/coppaitalia"
CET = ZoneInfo("Europe/Rome")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "BOL": "Bologna",
    "PAL": "Palermo",
    "NAP": "Napoli",
    "FIO": "Fiorentina",
    "ROM": "AS Roma",
    "HEL": "Hellas Verona",
    "MIL": "AC Milan",
    "MON": "Monza",
    "ATA": "Atalanta",
    "UDI": "Udinese",
    "INT": "Inter",
}
CITY = {
    "BOL": "Stadio Dall'Ara, Bologna",
    "PAL": "Palermo",
    "NAP": "Stadio Maradona, Naples",
    "FIO": "Stadio Franchi, Florence",
    "ROM": "Stadio Olimpico, Rome",
    "HEL": "Hellas Verona",
    "MIL": "San Siro, Milan",
    "MON": "U-Power Stadium, Monza",
    "ATA": "Gewiss Stadium, Bergamo",
    "UDI": "Bluenergy Stadium, Udine",
    "INT": "San Siro, Milan",
}  # used as the event location
COLOUR = {
    "BOL": "❤️💙",
    "PAL": "🩷🖤",
    "NAP": "🩵🩵",
    "FIO": "💜🤍",
    "ROM": "❤️🧡",
    "HEL": "💛💙",
    "MIL": "❤️🖤",
    "MON": "❤️🤍",
    "ATA": "🖤💙",
    "UDI": "🖤🤍",
    "INT": "💙🖤",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# cup competition: no table (zeros kept only so shared helpers work)
AS_OF = "16 Dec 2026, after NAP 1-1 (4-5 pens) FIO"
TABLE = {
    "BOL": (1, 0, 0, 0, 0, 0, 0),
    "PAL": (2, 0, 0, 0, 0, 0, 0),
    "NAP": (3, 0, 0, 0, 0, 0, 0),
    "FIO": (4, 0, 0, 0, 0, 0, 0),
    "ROM": (5, 0, 0, 0, 0, 0, 0),
    "HEL": (6, 0, 0, 0, 0, 0, 0),
    "MIL": (7, 0, 0, 0, 0, 0, 0),
    "MON": (8, 0, 0, 0, 0, 0, 0),
    "ATA": (9, 0, 0, 0, 0, 0, 0),
    "UDI": (10, 0, 0, 0, 0, 0, 0),
    "INT": (11, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2026-12-15", "20:00", "BOL", "PAL", "R16"),
    ("2026-12-16", "20:00", "NAP", "FIO", "R16"),
    ("2027-01-12", "20:00", "ROM", "HEL", "R16"),
    ("2027-01-13", "20:00", "MIL", "MON", "R16"),
    ("2027-01-26", "20:00", "ATA", "UDI", "R16"),
    ("2027-02-03", None, "INT", "BOL", "QF"),  # date in the 3-10 Feb window not set yet
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
RESULTS[('2026-12-15', 'BOL', 'PAL')] = ('1-1 (2-1 pens)', {'BOL': (1, 0, 0, 0, 0, 0, 0), 'PAL': (2, 0, 0, 0, 0, 0, 0), 'NAP': (3, 0, 0, 0, 0, 0, 0), 'FIO': (4, 0, 0, 0, 0, 0, 0), 'ROM': (5, 0, 0, 0, 0, 0, 0), 'HEL': (6, 0, 0, 0, 0, 0, 0), 'MIL': (7, 0, 0, 0, 0, 0, 0), 'MON': (8, 0, 0, 0, 0, 0, 0), 'ATA': (9, 0, 0, 0, 0, 0, 0), 'UDI': (10, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'BOL', 'PAL')] = {'ht': '1-0', 'goals': [(35, 'BOL', 'Samuel Mbangula', 'Federico Bernardeschi'), (62, 'PAL', 'Alessandro Gabrielloni', 'Claudio Gomes')], 'cards': [(40, 'BOL', 'Roberto Piccoli', 'Yellow'), ('45+1', 'PAL', 'Pietro Ceccaroni', 'Yellow'), (81, 'BOL', 'Nicolò Cambiaghi', 'Yellow'), ('90+1', 'BOL', 'Matteo Darmian', 'Yellow')], 'subs': [(64, 'BOL', 'Jens Odgaard', 'Roberto Piccoli'), (64, 'BOL', 'Riccardo Orsolini', 'Federico Bernardeschi'), (66, 'PAL', 'Tommaso Augello', 'Andrea Bozzolan'), (66, 'PAL', 'Dominic Vavassori', 'Federico Barba'), (71, 'PAL', 'Filippo Ranocchia', 'Hernani'), (76, 'BOL', 'Oussama El Azzouzi', 'Nikola Moro'), (76, 'BOL', 'Nicolò Cambiaghi', 'Arthur Theate'), (81, 'PAL', 'Giangiacomo Magnani', 'Claudio Gomes'), (81, 'PAL', 'Joel Pohjanpalo', 'Alessandro Gabrielloni'), (84, 'BOL', 'Artem Dovbyk', 'Jens Odgaard')], 'stats': {'Possession %': (47, 53), 'Shots': (15, 15), 'On target': (5, 6), 'Corners': (1, 3), 'Fouls': (14, 13), 'Saves': (5, 5)}}
RESULTS[('2026-12-16', 'NAP', 'FIO')] = ('1-1 (4-5 pens)', {'BOL': (1, 0, 0, 0, 0, 0, 0), 'PAL': (2, 0, 0, 0, 0, 0, 0), 'NAP': (3, 0, 0, 0, 0, 0, 0), 'FIO': (4, 0, 0, 0, 0, 0, 0), 'ROM': (5, 0, 0, 0, 0, 0, 0), 'HEL': (6, 0, 0, 0, 0, 0, 0), 'MIL': (7, 0, 0, 0, 0, 0, 0), 'MON': (8, 0, 0, 0, 0, 0, 0), 'ATA': (9, 0, 0, 0, 0, 0, 0), 'UDI': (10, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'NAP', 'FIO')] = {'ht': '0-1', 'goals': [(24, 'FIO', 'Alieu Njie', 'Beto'), (72, 'NAP', 'Costantino Favasuli', '')], 'cards': [(38, 'FIO', 'Beto', 'Yellow'), ('90+6', 'NAP', 'Scott McTominay', 'Red'), ('90+6', 'FIO', 'Viery', 'Red')], 'subs': [(44, 'NAP', 'Matteo Politano', 'Giovane'), (45, 'NAP', 'Scott McTominay', 'Luca Marianucci'), (45, 'FIO', 'Joao Victor', 'Alieu Njie'), (45, 'NAP', 'Rasmus Højlund', 'Lorenzo Lucca'), (58, 'NAP', 'Costantino Favasuli', 'Leonardo Spinazzola'), (64, 'FIO', 'Cher Ndour', 'Arthur Atta'), (76, 'FIO', 'Christ Inao Oulaï', 'Nicolò Fagioli'), (76, 'FIO', 'Mateo Pellegrino', 'Beto'), (81, 'NAP', 'Billy Gilmour', 'Frank Anguissa'), ('90+3', 'FIO', 'Pedro Gonçalves', 'Álex Jiménez')], 'stats': {'Possession %': (60, 40), 'Shots': (22, 18), 'On target': (7, 6), 'Corners': (10, 4), 'Fouls': (5, 4), 'Saves': (5, 6)}}
H2H[frozenset({'ATA', 'UDI'})] = [('07 Mar 2026', 'ATA', 2, 2, 'UDI', 'Italian Serie A'), ('01 Nov 2025', 'UDI', 1, 0, 'ATA', 'Italian Serie A'), ('11 Jan 2025', 'UDI', 0, 0, 'ATA', 'Italian Serie A'), ('10 Nov 2024', 'ATA', 2, 1, 'UDI', 'Italian Serie A'), ('27 Jan 2024', 'ATA', 2, 0, 'UDI', 'Italian Serie A')]
H2H[frozenset({'MIL', 'MON'})] = [('24 May 2025', 'MIL', 2, 0, 'MON', 'Italian Serie A'), ('02 Nov 2024', 'MON', 0, 1, 'MIL', 'Italian Serie A'), ('18 Feb 2024', 'MON', 4, 2, 'MIL', 'Italian Serie A'), ('17 Dec 2023', 'MIL', 3, 0, 'MON', 'Italian Serie A'), ('18 Feb 2023', 'MON', 0, 1, 'MIL', 'Italian Serie A')]
H2H[frozenset({'ROM', 'HEL'})] = [('24 May 2026', 'HEL', 0, 2, 'ROM', 'Italian Serie A'), ('28 Sep 2025', 'ROM', 2, 0, 'HEL', 'Italian Serie A'), ('19 Apr 2025', 'ROM', 1, 0, 'HEL', 'Italian Serie A'), ('03 Nov 2024', 'HEL', 3, 2, 'ROM', 'Italian Serie A'), ('20 Jan 2024', 'ROM', 2, 1, 'HEL', 'Italian Serie A')]


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'INT', 'BOL'})] = [('17 Oct 2026', 'BOL', 1, 3, 'INT', 'Italian Serie A'), ('23 May 2026', 'BOL', 3, 3, 'INT', 'Italian Serie A'), ('04 Jan 2026', 'INT', 3, 1, 'BOL', 'Italian Serie A'), ('19 Dec 2025', 'BOL', 1, 1, 'INT', 'Italian Supercoppa'), ('20 Apr 2025', 'BOL', 1, 0, 'INT', 'Italian Serie A')]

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
        return "Kick-off time to be confirmed by Lega Serie A. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - CI ({md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-02-03", None, "🇮🇹 CI Quarter-finals (3–10 Feb · Milan/Monza v Cremonese, Roma/Verona v Juventus, Atalanta/Udinese v Fiorentina)"),
    ("2027-03-03", None, "🇮🇹 CI Semi-finals · 1st legs"),
    ("2027-04-21", None, "🇮🇹 CI Semi-finals · 2nd legs"),
    ("2027-05-19", None, "🇮🇹 CI FINAL · Stadio Olimpico, Rome"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Coppa Italia//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Rome",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Coppa Italia fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:coppaitalia-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
    for i, (d, ko, ttl) in enumerate(KNOCKOUT):
        if ko:
            st = datetime.strptime(f"{d} {ko}", "%Y-%m-%d %H:%M")
            when = [f"DTSTART:{st:%Y%m%dT%H%M%S}Z", f"DTEND:{st + timedelta(hours=2):%Y%m%dT%H%M%S}Z"]
        else:
            d0 = datetime.strptime(d, "%Y-%m-%d")
            when = [f"DTSTART;VALUE=DATE:{d0:%Y%m%d}", f"DTEND;VALUE=DATE:{d0 + timedelta(days=1):%Y%m%d}", "TRANSP:TRANSPARENT"]
        out += ["BEGIN:VEVENT", f"UID:coppaitalia-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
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


write("coppaitalia.ics", build_ics(ALL, "Coppa Italia (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Coppa Italia · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("🇮🇹 Coppa Italia calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🏆 CI ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Coppa Italia {SEASON} calendar</title>
{_share.head("coppaitalia")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0a3d91;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#6aa6ff;--pre:#262626}}}}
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
.tag.next{{background:#dde9fd;color:#0a3d91}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><span class="cur">🏆 Cups</span><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇮🇹 Coppa Italia {SEASON} calendar</h1>
<p class="sub">All times Italian time (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("coppaitalia")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Round dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the match report · later-round dates are in every club's calendar until the draws decide the ties. Round of 16 already played: Inter 1-0 Genoa (Inter through); Como v Cremonese and Juventus v Sassuolo results are added by the daily update.<br>Unofficial fan-made calendar, not affiliated with the organisers or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('CI ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('coppaitalia.ics', 'All Coppa Italia matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('coppaitalia_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('coppaitalia_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("coppaitalia")}
</body></html>"""
write("index.html", _share.finish(page, "coppaitalia"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote coppaitalia/coppaitalia.ics, {len(CLUBS)} team feeds, index.html")
