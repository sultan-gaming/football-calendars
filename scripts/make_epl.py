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
import share as _share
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
AS_OF = "29 Dec 2026, after EVE 0-0 MCI (Matchweek 18 in progress)"
TABLE = {
    "ARS": (1, 17, 11, 5, 1, 14, 38),
    "MCI": (2, 18, 10, 5, 3, 12, 35),
    "BHA": (3, 18, 10, 4, 4, 25, 34),
    "LEE": (4, 18, 8, 6, 4, 13, 30),
    "LIV": (5, 17, 8, 6, 3, 7, 30),
    "AVL": (6, 17, 7, 7, 3, 8, 28),
    "BRE": (7, 17, 6, 8, 3, 12, 26),
    "CHE": (8, 17, 8, 2, 7, 3, 26),
    "NEW": (9, 17, 7, 4, 6, 3, 25),
    "HUL": (10, 18, 6, 7, 5, 1, 25),
    "TOT": (11, 18, 6, 6, 6, 1, 24),
    "BOU": (12, 17, 6, 5, 6, -1, 23),
    "EVE": (13, 18, 4, 7, 7, -7, 19),
    "NFO": (14, 17, 4, 6, 7, -6, 18),
    "SUN": (15, 17, 4, 5, 8, -9, 17),
    "COV": (16, 17, 5, 1, 11, -19, 16),
    "MUN": (17, 17, 3, 5, 9, -12, 14),
    "FUL": (18, 17, 2, 7, 8, -12, 13),
    "CRY": (19, 17, 3, 4, 10, -16, 13),
    "IPS": (20, 17, 3, 4, 10, -17, 13),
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
    ("2027-02-05", "20:00", "LEE", "BOU", 24),
    ("2027-02-06", "12:30", "IPS", "TOT", 24),
    ("2027-02-06", "15:00", "SUN", "AVL", 24),
    ("2027-02-06", "15:00", "NFO", "BRE", 24),
    ("2027-02-06", "15:00", "CRY", "COV", 24),
    ("2027-02-06", "15:00", "BHA", "HUL", 24),
    ("2027-02-06", "17:30", "MUN", "CHE", 24),
    ("2027-02-07", "14:00", "FUL", "MCI", 24),
    ("2027-02-07", "14:00", "EVE", "NEW", 24),
    ("2027-02-07", "16:30", "ARS", "LIV", 24),
    ("2027-02-09", "19:30", "HUL", "SUN", 25),
    ("2027-02-09", "19:30", "CRY", "BRE", 25),
    ("2027-02-09", "19:30", "AVL", "BOU", 25),
    ("2027-02-09", "20:15", "MUN", "BHA", 25),
    ("2027-02-10", "19:30", "NEW", "CHE", 25),
    ("2027-02-10", "19:30", "FUL", "NFO", 25),
    ("2027-02-10", "19:30", "EVE", "LEE", 25),
    ("2027-02-10", "19:30", "COV", "LIV", 25),
    ("2027-02-10", "20:15", "TOT", "MCI", 25),
    ("2027-02-11", "20:00", "IPS", "ARS", 25),
    ("2027-02-20", "12:30", "ARS", "FUL", 26),
    ("2027-02-20", "15:00", "SUN", "EVE", 26),
    ("2027-02-20", "15:00", "LEE", "AVL", 26),
    ("2027-02-20", "15:00", "CHE", "IPS", 26),
    ("2027-02-20", "15:00", "BRE", "COV", 26),
    ("2027-02-20", "15:00", "BOU", "CRY", 26),
    ("2027-02-20", "17:30", "MCI", "NEW", 26),
    ("2027-02-21", "14:00", "LIV", "HUL", 26),
    ("2027-02-21", "16:30", "NFO", "MUN", 26),
    ("2027-02-22", "20:00", "BHA", "TOT", 26),
    ("2027-02-26", "20:00", "FUL", "LEE", 27),
    ("2027-02-27", "12:30", "HUL", "MCI", 27),
    ("2027-02-27", "15:00", "NEW", "BRE", 27),
    ("2027-02-27", "15:00", "IPS", "BHA", 27),
    ("2027-02-27", "15:00", "EVE", "NFO", 27),
    ("2027-02-27", "15:00", "CRY", "SUN", 27),
    ("2027-02-27", "15:00", "COV", "BOU", 27),
    ("2027-02-27", "17:30", "TOT", "LIV", 27),
    ("2027-02-28", "14:00", "AVL", "CHE", 27),
    ("2027-02-28", "16:30", "MUN", "ARS", 27),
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


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-14', 'HUL', 'TOT')] = ('14 Dec 2026, before HUL vs TOT', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 15, 6, 7, 2, 15, 25), 'LEE': (6, 15, 6, 6, 3, 7, 24), 'CHE': (7, 15, 7, 2, 6, 3, 23), 'AVL': (8, 15, 5, 7, 3, 4, 22), 'NEW': (9, 15, 6, 4, 5, 1, 22), 'BOU': (10, 15, 6, 4, 5, 0, 22), 'HUL': (11, 14, 5, 6, 3, 5, 21), 'TOT': (12, 14, 5, 5, 4, 3, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'NFO': (14, 15, 3, 6, 6, -5, 15), 'COV': (15, 15, 5, 0, 10, -17, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-14', 'HUL', 'TOT')] = ('2-0', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 15, 6, 7, 2, 15, 25), 'HUL': (6, 15, 6, 6, 3, 7, 24), 'LEE': (7, 15, 6, 6, 3, 7, 24), 'CHE': (8, 15, 7, 2, 6, 3, 23), 'AVL': (9, 15, 5, 7, 3, 4, 22), 'NEW': (10, 15, 6, 4, 5, 1, 22), 'BOU': (11, 15, 6, 4, 5, 0, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'NFO': (14, 15, 3, 6, 6, -5, 15), 'COV': (15, 15, 5, 0, 10, -17, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-14', 'HUL', 'TOT')] = {'ht': '2-0', 'goals': [(10, 'HUL', 'Antonín Kinsky (own goal)', ''), (21, 'HUL', 'Oliver McBurnie (pen)', '')], 'cards': [(12, 'HUL', 'Matt Crooks', 'Yellow'), (21, 'HUL', 'Oliver McBurnie', 'Yellow'), (31, 'HUL', 'John Egan', 'Yellow'), (51, 'HUL', 'Ryan Giles', 'Yellow'), (54, 'TOT', 'Marcos Senesi', 'Yellow'), ('90+1', 'TOT', 'Rodrigo Bentancur', 'Yellow'), ('90+7', 'TOT', 'Pedro Porro', 'Yellow')], 'subs': [(45, 'TOT', 'Marcos Senesi', 'Tosin Adarabioyo'), (56, 'HUL', 'Ilyas Ansah', 'Oliver McBurnie'), (68, 'HUL', 'Mohamed Belloumi', 'Ryan Giles'), (69, 'HUL', 'Brooke Norton-Cuffy', 'Sorba Thomas'), (71, 'TOT', 'Destiny Udogie', 'Andy Robertson'), (72, 'TOT', 'Mathys Tel', 'Luca Williams-Barnett'), (78, 'HUL', 'Lucas Herrington', 'Lewie Coyle'), (78, 'HUL', 'Jens Hjerto Dahl', 'Matt Crooks'), (80, 'TOT', 'Dejan Kulusevski', 'Archie Gray'), (80, 'TOT', 'Omar Marmoush', 'James Maddison')], 'stats': {'Possession %': (20, 80), 'Shots': (11, 21), 'On target': (5, 6), 'Corners': (5, 12), 'Fouls': (14, 9), 'Saves': (5, 5)}, 'attendance': '24,466'}
BEFORE[('2026-12-19', 'BRE', 'NEW')] = ('19 Dec 2026, before BRE vs NEW', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 15, 6, 7, 2, 15, 25), 'HUL': (6, 15, 6, 6, 3, 7, 24), 'LEE': (7, 15, 6, 6, 3, 7, 24), 'CHE': (8, 15, 7, 2, 6, 3, 23), 'AVL': (9, 15, 5, 7, 3, 4, 22), 'NEW': (10, 15, 6, 4, 5, 1, 22), 'BOU': (11, 15, 6, 4, 5, 0, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'NFO': (14, 15, 3, 6, 6, -5, 15), 'COV': (15, 15, 5, 0, 10, -17, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-19', 'BRE', 'NEW')] = ('1-4', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 16, 6, 7, 3, 12, 25), 'NEW': (6, 16, 7, 4, 5, 4, 25), 'HUL': (7, 15, 6, 6, 3, 7, 24), 'LEE': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'AVL': (10, 15, 5, 7, 3, 4, 22), 'BOU': (11, 15, 6, 4, 5, 0, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'NFO': (14, 15, 3, 6, 6, -5, 15), 'COV': (15, 15, 5, 0, 10, -17, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-19', 'BRE', 'NEW')] = {'ht': '1-1', 'goals': [(4, 'BRE', 'Dango Ouattara', 'Igor Thiago'), (34, 'NEW', 'Harvey Barnes', 'Lewis Hall'), (47, 'NEW', 'Joelinton', 'Harvey Barnes'), (51, 'NEW', 'Harvey Barnes', 'Jacob Ramsey'), (57, 'NEW', 'Matias Fernandez-Pardo', 'Jacob Murphy')], 'cards': [(31, 'BRE', 'Caoimhín Kelleher', 'Red'), (42, 'NEW', 'Joelinton', 'Yellow'), (47, 'NEW', 'Jacob Ramsey', 'Yellow'), (62, 'NEW', 'Nico González', 'Yellow'), (85, 'NEW', 'Yoane Wissa', 'Yellow')], 'subs': [(33, 'BRE', 'Hákon Valdimarsson', 'Mikkel Damsgaard'), (59, 'NEW', 'Sven Botman', 'Dan Burn'), (59, 'NEW', 'Joe Willock', 'Joelinton'), (63, 'BRE', 'Kevin Schade', 'Dango Ouattara'), (63, 'BRE', 'Yehor Yarmoliuk', 'Mamadou Sangare'), (63, 'BRE', 'El Hadji Malick Diouf', 'Keane Lewis-Potter'), (76, 'NEW', 'Aladji Bamba', 'Nico González'), (77, 'NEW', 'Yoane Wissa', 'Matias Fernandez-Pardo'), (81, 'BRE', 'Mathias Jensen', 'Igor Thiago'), (83, 'NEW', 'Anthony Elanga', 'Jacob Murphy')], 'stats': {'Possession %': (43, 57), 'Shots': (16, 19), 'On target': (3, 10), 'Corners': (3, 8), 'Fouls': (8, 7), 'Saves': (6, 2)}, 'attendance': '17,187'}
BEFORE[('2026-12-19', 'BOU', 'COV')] = ('19 Dec 2026, before BOU vs COV', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 16, 6, 7, 3, 12, 25), 'NEW': (6, 16, 7, 4, 5, 4, 25), 'HUL': (7, 15, 6, 6, 3, 7, 24), 'LEE': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'AVL': (10, 15, 5, 7, 3, 4, 22), 'BOU': (11, 15, 6, 4, 5, 0, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'NFO': (14, 15, 3, 6, 6, -5, 15), 'COV': (15, 15, 5, 0, 10, -17, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-19', 'BOU', 'COV')] = ('1-1', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 16, 6, 7, 3, 12, 25), 'NEW': (6, 16, 7, 4, 5, 4, 25), 'HUL': (7, 15, 6, 6, 3, 7, 24), 'LEE': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-19', 'BOU', 'COV')] = {'ht': '1-0', 'goals': [('45+1', 'BOU', 'António Silva', 'James Hill'), (89, 'COV', 'Tatsuhiro Sakamoto', 'Gustavo Hamer')], 'cards': [(27, 'COV', 'Caleb Yirenkyi', 'Yellow'), ('90+1', 'BOU', 'Lewis Cook', 'Yellow')], 'subs': [(45, 'COV', 'Frank Onyeka', 'Caleb Yirenkyi'), (57, 'BOU', 'Lewis Cook', 'Alex Scott'), (64, 'COV', 'Sidiki Cherif', 'Jack Rudoni'), (64, 'COV', 'Tatsuhiro Sakamoto', 'Aurèle Amenda'), (65, 'BOU', 'Rayan', 'Evanilson'), (65, 'BOU', 'Junior Kroupi', 'Amine Adli'), (66, 'BOU', 'Bafodé Diakité', 'Adam Smith'), (81, 'COV', 'Yann Gboho', 'Victor Torp'), (81, 'BOU', 'David Brooks', 'Marcus Tavernier')], 'stats': {'Possession %': (71, 29), 'Shots': (22, 7), 'On target': (8, 3), 'Corners': (14, 3), 'Fouls': (8, 7), 'Saves': (2, 6)}, 'attendance': '12,124'}
BEFORE[('2026-12-19', 'LEE', 'FUL')] = ('19 Dec 2026, before LEE vs FUL', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LIV': (4, 15, 7, 5, 3, 6, 26), 'BRE': (5, 16, 6, 7, 3, 12, 25), 'NEW': (6, 16, 7, 4, 5, 4, 25), 'HUL': (7, 15, 6, 6, 3, 7, 24), 'LEE': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 15, 2, 7, 6, -5, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-19', 'LEE', 'FUL')] = ('3-0', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LEE': (4, 16, 7, 6, 3, 10, 27), 'LIV': (5, 15, 7, 5, 3, 6, 26), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-19', 'LEE', 'FUL')] = {'ht': '0-0', 'goals': [(78, 'LEE', 'Dominic Calvert-Lewin', ''), (86, 'LEE', 'Daniel James', 'Harry Wilson'), ('90+2', 'LEE', 'Dominic Calvert-Lewin', 'Daniel James')], 'cards': [(9, 'LEE', 'Nico Elvedi', 'Yellow'), (32, 'FUL', 'Antonee Robinson', 'Yellow'), ('45+3', 'FUL', 'Antonee Robinson', 'Red'), (61, 'FUL', 'Shea Charles', 'Yellow'), (70, 'LEE', 'Ethan Ampadu', 'Yellow'), (90, 'LEE', 'Sean Longstaff', 'Yellow')], 'subs': [(45, 'FUL', 'Gonzalo García', 'Tom Cairney'), (62, 'LEE', 'Melvin Bard', 'Gabriel Gudmundsson'), (62, 'LEE', 'Anton Stach', 'Ao Tanaka'), (62, 'LEE', 'Daniel James', 'James Justin'), (68, 'FUL', 'Manuel Ángel', 'Alex Iwobi'), (68, 'FUL', 'Joachim Andersen', 'Rodrigo Muniz'), (82, 'FUL', 'Macauley Zepa', 'Timothy Castagne'), (82, 'FUL', 'Kevin', 'David Affengruber'), (88, 'LEE', 'Lukas Nmecha', 'Harry Wilson'), ('90+4', 'LEE', 'Jean-Mattéo Bahoya', 'Dominic Calvert-Lewin')], 'stats': {'Possession %': (54, 46), 'Shots': (15, 5), 'On target': (7, 2), 'Corners': (5, 1), 'Fouls': (8, 11), 'Saves': (2, 4)}, 'attendance': '36,151'}
BEFORE[('2026-12-19', 'MCI', 'HUL')] = ('19 Dec 2026, before MCI vs HUL', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 15, 8, 4, 3, 10, 28), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LEE': (4, 16, 7, 6, 3, 10, 27), 'LIV': (5, 15, 7, 5, 3, 6, 26), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 15, 6, 6, 3, 7, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-19', 'MCI', 'HUL')] = ('2-1', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LEE': (4, 16, 7, 6, 3, 10, 27), 'LIV': (5, 15, 7, 5, 3, 6, 26), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-19', 'MCI', 'HUL')] = {'ht': '1-0', 'goals': [(42, 'MCI', 'Erling Haaland', 'Josko Gvardiol'), (76, 'MCI', 'Erling Haaland', 'Enzo Fernández'), (86, 'HUL', 'Ilyas Ansah', '')], 'cards': [(35, 'HUL', 'Sorba Thomas', 'Yellow'), (41, 'HUL', 'Brooke Norton-Cuffy', 'Yellow'), (55, 'HUL', 'Konstantinos Tzolakis', 'Yellow'), (65, 'MCI', 'Rúben Dias', 'Yellow'), (73, 'HUL', 'John Egan', 'Yellow')], 'subs': [(45, 'HUL', 'Lucas Herrington', 'Lewie Coyle'), (45, 'HUL', 'Ilyas Ansah', 'Sorba Thomas'), (74, 'HUL', 'Mohamed-Ali Cho', 'Matt Crooks'), (78, 'MCI', 'Antoine Semenyo', 'Iliman Ndiaye'), (78, 'MCI', "Nico O'Reilly", 'Enzo Fernández'), (83, 'HUL', 'Paddy McNair', 'Brooke Norton-Cuffy'), (83, 'HUL', 'Joe Gelhardt', 'John Egan'), (83, 'MCI', 'Ayyoub Bouaddi', 'Elliot Anderson'), (83, 'MCI', 'Matheus Nunes', 'Rúben Dias'), (83, 'MCI', 'Phil Foden', 'Rayan Cherki')], 'stats': {'Possession %': (78, 22), 'Shots': (25, 6), 'On target': (5, 4), 'Corners': (5, 4), 'Fouls': (11, 8), 'Saves': (3, 2)}}
BEFORE[('2026-12-19', 'LIV', 'TOT')] = ('19 Dec 2026, before LIV vs TOT', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 15, 8, 3, 4, 17, 27), 'LEE': (4, 16, 7, 6, 3, 10, 27), 'LIV': (5, 15, 7, 5, 3, 6, 26), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 15, 5, 5, 5, 1, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-19', 'LIV', 'TOT')] = ('2-1', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'LIV': (3, 16, 8, 5, 3, 7, 29), 'BHA': (4, 15, 8, 3, 4, 17, 27), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-19', 'LIV', 'TOT')] = {'ht': '1-0', 'goals': [(37, 'LIV', 'Cody Gakpo', 'Florian Wirtz'), (55, 'TOT', 'James Maddison', 'Mohammed Kudus'), (83, 'LIV', 'Cody Gakpo', 'Bradley Barcola')], 'cards': [(35, 'LIV', 'Milos Kerkez', 'Yellow'), (48, 'LIV', 'Jérémy Jacquet', 'Yellow'), (59, 'TOT', 'Mohammed Kudus', 'Yellow'), (61, 'TOT', 'Mateus Fernandes', 'Yellow'), (70, 'TOT', 'Mathys Tel', 'Yellow'), (76, 'LIV', 'Alisson Becker', 'Yellow'), (77, 'LIV', 'Ronald Araujo', 'Yellow')], 'subs': [(71, 'TOT', 'Omar Marmoush', 'Mathys Tel'), (71, 'TOT', 'Destiny Udogie', 'Andy Robertson'), (77, 'LIV', 'Víctor Muñoz', 'Alexander Isak'), (78, 'LIV', 'Jeremie Frimpong', 'Dominik Szoboszlai'), (88, 'LIV', 'Rio Ngumoha', 'Cody Gakpo'), (88, 'LIV', 'Joe Gomez', 'Bradley Barcola'), (89, 'TOT', 'Dejan Kulusevski', 'Dominic Solanke'), (89, 'TOT', 'Lucas Bergvall', 'Pedro Porro'), ('90+6', 'LIV', 'James McConnell', 'Florian Wirtz')], 'stats': {'Possession %': (47, 53), 'Shots': (21, 18), 'On target': (7, 7), 'Corners': (7, 5), 'Fouls': (13, 13), 'Saves': (6, 5)}}
BEFORE[('2026-12-20', 'BHA', 'IPS')] = ('20 Dec 2026, before BHA vs IPS', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'LIV': (3, 16, 8, 5, 3, 7, 29), 'BHA': (4, 15, 8, 3, 4, 17, 27), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 15, 3, 3, 9, -13, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-20', 'BHA', 'IPS')] = ('4-0', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 16, 3, 3, 10, -17, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-20', 'BHA', 'IPS')] = {'ht': '1-0', 'goals': [(36, 'BHA', 'Diego Gómez', ''), (59, 'BHA', 'Diego Gómez', 'Chema Andrés'), (68, 'BHA', 'Pascal Gross', 'Maxim De Cuyper'), (82, 'BHA', 'Yankuba Minteh', 'Maxim De Cuyper')], 'cards': [(7, 'IPS', 'Jacob Greaves', 'Yellow'), (49, 'BHA', 'Jack Hinshelwood', 'Yellow'), (86, 'IPS', 'Christian Walton', 'Yellow')], 'subs': [(20, 'IPS', 'Fatawu Issahaku', 'Leif Davis'), (62, 'IPS', 'Jack Clarke', 'Daizen Maeda'), (63, 'IPS', 'Chuba Akpom', 'Zian Flemming'), (74, 'BHA', 'Yasin Ayari', 'Jack Hinshelwood'), (80, 'IPS', 'Anis Mehmeti', 'Julio Enciso'), (80, 'IPS', 'Marcelino Núñez', 'Florentino'), (80, 'BHA', 'Yankuba Minteh', 'Diego Gómez'), (80, 'BHA', 'Georginio Rutter', 'Charalambos Kostoulas'), (87, 'BHA', 'Costinha', 'Ferdi Kadioglu'), (87, 'BHA', 'Ibrahim Osman', 'Maxim De Cuyper')], 'stats': {'Possession %': (66, 34), 'Shots': (26, 6), 'On target': (9, 4), 'Corners': (12, 1), 'Fouls': (4, 6), 'Saves': (4, 5)}, 'attendance': '31,660'}
BEFORE[('2026-12-20', 'NFO', 'EVE')] = ('20 Dec 2026, before NFO vs EVE', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'EVE': (13, 15, 4, 6, 5, -4, 18), 'COV': (14, 16, 5, 1, 10, -17, 16), 'NFO': (15, 15, 3, 6, 6, -5, 15), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 16, 3, 3, 10, -17, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-20', 'NFO', 'EVE')] = ('2-1', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 16, 3, 3, 10, -17, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
DETAILS[('2026-12-20', 'NFO', 'EVE')] = {'ht': '1-0', 'goals': [(42, 'NFO', 'Dan Ndoye', 'Nikola Milenkovic'), (60, 'NFO', 'Liam Delap', 'Ibrahim Sangaré'), (75, 'EVE', 'Harrison Armstrong', 'James Garner')], 'cards': [(35, 'EVE', 'James Garner', 'Yellow'), (36, 'EVE', 'Jordan Pickford', 'Yellow'), (63, 'EVE', 'Harrison Armstrong', 'Yellow'), (68, 'NFO', 'Ousmane Diomande', 'Yellow'), ('90+2', 'NFO', 'Callum Hudson-Odoi', 'Yellow')], 'subs': [(45, 'EVE', 'Jack Grealish', 'Tyler Dibling'), (45, 'EVE', 'Harrison Armstrong', 'Hayden Hackney'), (45, 'EVE', "Jake O'Brien", 'Merlin Röhl'), (68, 'NFO', 'Igor Jesus', 'Liam Delap'), (77, 'NFO', 'Callum Hudson-Odoi', 'Dan Ndoye'), (78, 'NFO', 'Ryan Yates', 'Xaver Schlager'), (84, 'EVE', 'Brennan Johnson', 'Vitaliy Mykolenko'), (84, 'NFO', 'Neco Williams', 'Luca Netz')], 'stats': {'Possession %': (47, 53), 'Shots': (18, 8), 'On target': (5, 3), 'Corners': (4, 3), 'Fouls': (15, 12), 'Saves': (2, 3)}, 'attendance': '30,800'}
BEFORE[('2026-12-20', 'SUN', 'CRY')] = ('20 Dec 2026, before SUN vs CRY', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'FUL': (16, 16, 2, 7, 7, -8, 13), 'SUN': (17, 15, 3, 4, 8, -11, 13), 'IPS': (18, 16, 3, 3, 10, -17, 12), 'MUN': (19, 15, 2, 5, 8, -13, 11), 'CRY': (20, 15, 3, 2, 10, -16, 11)})
RESULTS[('2026-12-20', 'SUN', 'CRY')] = ('2-2', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 15, 2, 5, 8, -13, 11)})
DETAILS[('2026-12-20', 'SUN', 'CRY')] = {'ht': '0-2', 'goals': [(18, 'CRY', 'Darío Osorio', 'Yéremy Pino'), ('45+3', 'CRY', 'Darío Osorio', 'Jefferson Lerma'), (54, 'SUN', 'Nordi Mukiele', 'Trai Hume'), ('90+5', 'SUN', 'Kevin Danso', 'Trai Hume')], 'cards': [(39, 'CRY', 'Darío Osorio', 'Yellow'), ('45+1', 'SUN', 'Jules Ahoka', 'Yellow'), (61, 'SUN', 'Nilson Angulo', 'Yellow'), (69, 'CRY', 'Daichi Kamada', 'Yellow')], 'subs': [(45, 'CRY', 'Dwight McNeil', 'Darío Osorio'), (63, 'SUN', 'Noah Sadiki', 'Tymur Tutierov'), (77, 'SUN', 'Jocelin Ta Bi', 'Habib Diarra'), (80, 'CRY', 'Evann Guessand', 'Yéremy Pino'), (80, 'CRY', 'Anan Khalaili', 'Ben Chilwell'), (90, 'SUN', 'Juan Angulo', 'Thomas Meunier'), ('90+3', 'CRY', 'Eddie Nketiah', 'Jean-Philippe Mateta')], 'stats': {'Possession %': (53, 47), 'Shots': (16, 7), 'On target': (5, 4), 'Corners': (7, 2), 'Fouls': (14, 14), 'Saves': (2, 3)}, 'attendance': '43,559'}
BEFORE[('2026-12-20', 'ARS', 'MUN')] = ('20 Dec 2026, before ARS vs MUN', {'ARS': (1, 15, 10, 4, 1, 13, 34), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 15, 2, 5, 8, -13, 11)})
RESULTS[('2026-12-20', 'ARS', 'MUN')] = ('3-2', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-20', 'ARS', 'MUN')] = {'ht': '2-1', 'goals': [(7, 'ARS', 'Christos Tzolis', 'Gabriel Magalhães'), (32, 'ARS', 'Piero Hincapié', 'Ben White'), ('45+4', 'MUN', 'Bruno Fernandes (pen)', ''), (49, 'ARS', 'Kai Havertz', 'Ben White'), (52, 'MUN', 'Bruno Fernandes', 'Marcus Rashford')], 'cards': [(35, 'MUN', 'Mason Mount', 'Yellow'), ('45+1', 'ARS', 'Christos Tzolis', 'Yellow'), ('45+2', 'ARS', 'Gabriel Magalhães', 'Yellow'), (64, 'MUN', 'Andrey Santos', 'Yellow'), (74, 'MUN', 'Marcus Rashford', 'Yellow'), (83, 'MUN', 'Noussair Mazraoui', 'Yellow')], 'subs': [(45, 'MUN', 'Patrick Dorgu', 'Mason Mount'), (66, 'MUN', 'Youri Tielemans', 'Andrey Santos'), (75, 'ARS', 'Jurriën Timber', 'Ben White'), (75, 'ARS', 'Eberechi Eze', 'Noni Madueke'), (78, 'MUN', 'Shea Lacey', 'Bryan Mbeumo'), (79, 'MUN', 'Matheus Cunha', 'Kobbie Mainoo'), (83, 'ARS', 'Martín Zubimendi', 'Bruno Guimarães'), (83, 'ARS', 'Mikel Merino', 'Martin Ødegaard'), (89, 'MUN', 'Joshua Zirkzee', 'Noussair Mazraoui')], 'stats': {'Possession %': (49, 51), 'Shots': (11, 16), 'On target': (6, 6), 'Corners': (4, 6), 'Fouls': (11, 12), 'Saves': (4, 3)}, 'attendance': '60,259'}
BEFORE[('2026-12-21', 'CHE', 'AVL')] = ('21 Dec 2026, before CHE vs AVL', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'NEW': (7, 16, 7, 4, 5, 4, 25), 'HUL': (8, 16, 6, 6, 4, 6, 24), 'CHE': (9, 15, 7, 2, 6, 3, 23), 'BOU': (10, 16, 6, 5, 5, 0, 23), 'AVL': (11, 15, 5, 7, 3, 4, 22), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-21', 'CHE', 'AVL')] = ('0-2', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'AVL': (7, 16, 6, 7, 3, 6, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-21', 'CHE', 'AVL')] = {'ht': '0-2', 'goals': [(9, 'AVL', 'Alysson', 'Johan Manzambi'), (37, 'AVL', 'Alysson', 'Johan Manzambi')], 'cards': [(21, 'AVL', 'John McGinn', 'Yellow'), (36, 'CHE', 'Levi Colwill', 'Yellow'), (36, 'AVL', 'Zion Suzuki', 'Yellow'), (42, 'AVL', 'João Gomes', 'Yellow'), (55, 'AVL', 'João Gomes', 'Red'), (68, 'AVL', 'Alysson', 'Yellow'), ('90+7', 'CHE', 'Valentín Barco', 'Yellow')], 'subs': [(62, 'CHE', 'Cole Palmer', 'Malo Gusto'), (62, 'CHE', 'João Pedro', 'Roméo Lavia'), (73, 'AVL', 'Ibrahim Mbaye', 'Alysson'), (78, 'AVL', 'Tyrone Mings', 'Matty Cash'), (78, 'AVL', 'Emiliano Buendía', 'Johan Manzambi'), (80, 'CHE', 'Valentín Barco', 'Pep Chavarría'), (88, 'AVL', 'Ross Barkley', 'John McGinn'), (88, 'AVL', 'Aaron Wan-Bissaka', 'Nicolas Jackson')], 'stats': {'Possession %': (68, 32), 'Shots': (19, 8), 'On target': (5, 3), 'Corners': (8, 0), 'Fouls': (12, 24), 'Saves': (1, 5)}, 'attendance': '39,669', 'referee': 'John Brooks'}
H2H[frozenset({'AVL', 'LEE'})] = [('21 Feb 2026', 'AVL', 1, 1, 'LEE', 'Premier League'), ('23 Nov 2025', 'LEE', 1, 2, 'AVL', 'Premier League'), ('13 Jan 2023', 'AVL', 2, 1, 'LEE', 'Premier League'), ('02 Oct 2022', 'LEE', 0, 0, 'AVL', 'Premier League'), ('10 Mar 2022', 'LEE', 0, 3, 'AVL', 'Premier League')]
H2H[frozenset({'CHE', 'AVL'})] = [('04 Mar 2026', 'AVL', 1, 4, 'CHE', 'Premier League'), ('27 Dec 2025', 'CHE', 1, 2, 'AVL', 'Premier League'), ('22 Feb 2025', 'AVL', 2, 1, 'CHE', 'Premier League'), ('01 Dec 2024', 'CHE', 3, 0, 'AVL', 'Premier League'), ('27 Apr 2024', 'AVL', 2, 2, 'CHE', 'Premier League')]
H2H[frozenset({'COV', 'CHE'})] = [('07 Mar 2009', 'COV', 0, 2, 'CHE', 'FA Cup'), ('09 Oct 2001', 'COV', 0, 2, 'CHE', 'League Cup'), ('03 Mar 2001', 'COV', 0, 0, 'CHE', 'Premier League'), ('21 Oct 2000', 'CHE', 6, 1, 'COV', 'Premier League'), ('12 Apr 2000', 'CHE', 2, 1, 'COV', 'Premier League')]
H2H[frozenset({'CRY', 'ARS'})] = [('24 May 2026', 'CRY', 1, 2, 'ARS', 'Premier League'), ('23 Dec 2025', 'ARS', 1, 1, 'CRY', 'Carabao Cup'), ('26 Oct 2025', 'ARS', 1, 0, 'CRY', 'Premier League'), ('23 Apr 2025', 'ARS', 2, 2, 'CRY', 'Premier League'), ('21 Dec 2024', 'CRY', 1, 5, 'ARS', 'Premier League')]
H2H[frozenset({'EVE', 'SUN'})] = [('17 May 2026', 'EVE', 1, 3, 'SUN', 'Premier League'), ('10 Jan 2026', 'EVE', 1, 1, 'SUN', 'FA Cup'), ('03 Nov 2025', 'SUN', 1, 1, 'EVE', 'Premier League'), ('20 Sep 2017', 'EVE', 3, 0, 'SUN', 'Carabao Cup'), ('25 Feb 2017', 'EVE', 2, 0, 'SUN', 'Premier League')]
H2H[frozenset({'FUL', 'BHA'})] = [('24 Jan 2026', 'FUL', 2, 1, 'BHA', 'Premier League'), ('16 Aug 2025', 'BHA', 1, 1, 'FUL', 'Premier League'), ('08 Mar 2025', 'BHA', 2, 1, 'FUL', 'Premier League'), ('05 Dec 2024', 'FUL', 3, 1, 'BHA', 'Premier League'), ('02 Mar 2024', 'FUL', 3, 0, 'BHA', 'Premier League')]
H2H[frozenset({'HUL', 'LIV'})] = [('04 Feb 2017', 'HUL', 2, 0, 'LIV', 'Premier League'), ('24 Sep 2016', 'LIV', 5, 1, 'HUL', 'Premier League'), ('28 Apr 2015', 'HUL', 1, 0, 'LIV', 'Premier League'), ('25 Oct 2014', 'LIV', 0, 0, 'HUL', 'Premier League'), ('01 Jan 2014', 'LIV', 2, 0, 'HUL', 'Premier League')]
H2H[frozenset({'IPS', 'BRE'})] = [('10 May 2025', 'IPS', 0, 1, 'BRE', 'Premier League'), ('26 Oct 2024', 'BRE', 4, 3, 'IPS', 'Premier League'), ('10 Apr 2019', 'BRE', 2, 0, 'IPS', 'Championship'), ('18 Sep 2018', 'IPS', 1, 1, 'BRE', 'Championship'), ('07 Apr 2018', 'BRE', 1, 0, 'IPS', 'Championship')]
H2H[frozenset({'MUN', 'NFO'})] = [('17 May 2026', 'MUN', 3, 2, 'NFO', 'Premier League'), ('01 Nov 2025', 'NFO', 2, 2, 'MUN', 'Premier League'), ('01 Apr 2025', 'NFO', 1, 0, 'MUN', 'Premier League'), ('07 Dec 2024', 'MUN', 2, 3, 'NFO', 'Premier League'), ('28 Feb 2024', 'NFO', 0, 1, 'MUN', 'FA Cup')]
H2H[frozenset({'NEW', 'MCI'})] = [('07 Mar 2026', 'NEW', 1, 3, 'MCI', 'FA Cup'), ('21 Feb 2026', 'MCI', 2, 1, 'NEW', 'Premier League'), ('04 Feb 2026', 'MCI', 3, 1, 'NEW', 'Carabao Cup'), ('13 Jan 2026', 'NEW', 0, 2, 'MCI', 'Carabao Cup'), ('22 Nov 2025', 'NEW', 2, 1, 'MCI', 'Premier League')]
H2H[frozenset({'TOT', 'BOU'})] = [('07 Jan 2026', 'BOU', 3, 2, 'TOT', 'Premier League'), ('30 Aug 2025', 'TOT', 0, 1, 'BOU', 'Premier League'), ('09 Mar 2025', 'TOT', 2, 2, 'BOU', 'Premier League'), ('05 Dec 2024', 'BOU', 1, 0, 'TOT', 'Premier League'), ('31 Dec 2023', 'TOT', 3, 1, 'BOU', 'Premier League')]

# ---- update 2026-12-26 (Matchweek 17, Boxing Day)
BEFORE[('2026-12-26', 'AVL', 'LEE')] = ('26 Dec 2026, before AVL vs LEE', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'LEE': (5, 16, 7, 6, 3, 10, 27), 'BRE': (6, 16, 6, 7, 3, 12, 25), 'AVL': (7, 16, 6, 7, 3, 6, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'AVL', 'LEE')] = ('2-0', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'AVL', 'LEE')] = {'ht': '2-0', 'goals': [(16, 'AVL', 'Nicolas Jackson', 'Johan Manzambi'), (28, 'AVL', 'Ilia Gruev (own goal)', '')], 'cards': [(23, 'LEE', 'Melvin Bard', 'Yellow'), (31, 'AVL', 'Matty Cash', 'Yellow'), (59, 'AVL', 'Boubacar Kamara', 'Yellow'), (75, 'AVL', 'Ross Barkley', 'Yellow'), (78, 'LEE', 'Noah Okafor', 'Yellow')], 'subs': [(62, 'LEE', 'Noah Okafor', 'Ilia Gruev'), (62, 'LEE', 'Daniel James', 'Melvin Bard'), (66, 'AVL', 'Aaron Wan-Bissaka', 'Matty Cash'), (66, 'AVL', 'Ibrahim Mbaye', 'Emiliano Buendía'), (74, 'LEE', 'Lukas Nmecha', 'Harry Wilson'), (77, 'AVL', 'Brian Madjo', 'Nicolas Jackson'), ('90+2', 'AVL', 'Matteo Ruggeri', 'Ian Maatsen'), ('90+2', 'AVL', 'George Hemmings', 'John McGinn')], 'stats': {'Possession %': (59, 41), 'Shots': (19, 9), 'On target': (6, 4), 'Corners': (5, 5), 'Fouls': (9, 13), 'Saves': (4, 5)}, 'attendance': '36,701', 'referee': 'Rob Jones'}
BEFORE[('2026-12-26', 'EVE', 'SUN')] = ('26 Dec 2026, before EVE vs SUN', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 16, 4, 6, 6, -5, 18), 'COV': (15, 16, 5, 1, 10, -17, 16), 'SUN': (16, 16, 3, 5, 8, -11, 14), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'EVE', 'SUN')] = ('0-2', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'EVE', 'SUN')] = {'ht': '0-1', 'goals': [(41, 'SUN', 'Nilson Angulo', "Luke O'Nien"), (70, 'SUN', 'Noah Sadiki', 'Tymur Tutierov')], 'cards': [(31, 'EVE', 'Jack Grealish', 'Yellow'), (37, 'SUN', 'Nilson Angulo', 'Yellow'), (58, 'SUN', 'Trai Hume', 'Yellow'), (62, 'EVE', "Jake O'Brien", 'Yellow'), ('90+1', 'EVE', 'James Tarkowski', 'Yellow')], 'subs': [(45, 'EVE', "Jake O'Brien", 'Merlin Röhl'), (45, 'EVE', 'Tyrique George', 'Tyler Dibling'), (71, 'SUN', 'Wilson Isidor', 'Tymur Tutierov'), (76, 'EVE', 'Charly Alcaraz', 'Hayden Hackney'), (82, 'SUN', 'Danny Ballard', 'Habib Diarra')], 'stats': {'Possession %': (63, 37), 'Shots': (18, 11), 'On target': (2, 5), 'Corners': (11, 4), 'Fouls': (10, 8), 'Saves': (3, 2)}, 'referee': 'Tony Harrington'}
BEFORE[('2026-12-26', 'FUL', 'BHA')] = ('26 Dec 2026, before FUL vs BHA', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 16, 9, 4, 3, 11, 31), 'BHA': (3, 16, 9, 3, 4, 21, 30), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 16, 2, 7, 7, -8, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'FUL', 'BHA')] = ('0-4', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'FUL', 'BHA')] = {'ht': '0-1', 'goals': [(6, 'BHA', 'Jack Hinshelwood', ''), (50, 'BHA', 'Jack Hinshelwood', 'Maxim De Cuyper'), (57, 'BHA', 'Charalambos Kostoulas', 'Olivier Boscagli'), (90, 'BHA', 'Yasin Ayari', '')], 'cards': [(33, 'BHA', 'Diego Gómez', 'Yellow'), (35, 'FUL', 'Rodrigo Muniz', 'Yellow'), (70, 'BHA', 'Chema Andrés', 'Yellow'), (83, 'BHA', 'Mats Wieffer', 'Yellow'), (85, 'FUL', 'Gonzalo García', 'Yellow'), ('90+3', 'FUL', 'Calvin Bassey', 'Yellow')], 'subs': [(45, 'FUL', 'Tom Cairney', 'Manuel Ángel'), (45, 'FUL', 'César Palacios', 'Harrison Reed'), (62, 'FUL', 'Gonzalo García', 'Macauley Zepa'), (63, 'BHA', 'Jaouen Hadjam', 'Olivier Boscagli'), (71, 'BHA', 'Yasin Ayari', 'Charalambos Kostoulas'), (71, 'BHA', 'Costinha', 'Diego Gómez'), (77, 'FUL', 'Hugo Larsson', 'Alex Iwobi'), (81, 'BHA', 'Yankuba Minteh', 'Maxim De Cuyper'), (81, 'BHA', 'Mats Wieffer', 'Chema Andrés')], 'stats': {'Possession %': (50, 50), 'Shots': (4, 21), 'On target': (3, 8), 'Corners': (4, 11), 'Fouls': (7, 18), 'Saves': (4, 3)}, 'referee': 'Tom Kirk'}
BEFORE[('2026-12-26', 'IPS', 'BRE')] = ('26 Dec 2026, before IPS vs BRE', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 16, 6, 7, 3, 12, 25), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'CRY': (18, 16, 3, 3, 10, -16, 12), 'IPS': (19, 16, 3, 3, 10, -17, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'IPS', 'BRE')] = ('0-0', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'IPS', 'BRE')] = {'ht': '0-0', 'goals': [], 'cards': [(3, 'IPS', 'Leif Davis', 'Yellow')], 'subs': [(59, 'BRE', 'Mamadou Sangare', 'Yehor Yarmoliuk'), (59, 'BRE', 'Kevin Schade', 'Dango Ouattara'), (66, 'IPS', 'Daizen Maeda', 'Fatawu Issahaku'), (67, 'IPS', 'Julio Enciso', 'Florentino'), (67, 'IPS', 'Chuba Akpom', 'Zian Flemming'), (72, 'BRE', 'Mathias Jensen', 'Mikkel Damsgaard'), (72, 'BRE', 'El Hadji Malick Diouf', 'Keane Lewis-Potter'), (78, 'IPS', 'Jaden Philogene', 'Jack Clarke'), (87, 'IPS', 'Jacob Greaves', 'Leif Davis'), (89, 'BRE', 'Gustavo Nunes', 'Jaidon Anthony')], 'stats': {'Possession %': (41, 59), 'Shots': (11, 13), 'On target': (1, 1), 'Corners': (2, 3), 'Fouls': (10, 14), 'Saves': (1, 1)}, 'attendance': '28,362'}
BEFORE[('2026-12-26', 'TOT', 'BOU')] = ('26 Dec 2026, before TOT vs BOU', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'BOU': (11, 16, 6, 5, 5, 0, 23), 'TOT': (12, 16, 5, 5, 6, 0, 20), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'TOT', 'BOU')] = ('1-0', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'TOT', 'BOU')] = {'ht': '1-0', 'goals': [(12, 'TOT', 'James Maddison', '')], 'cards': [(35, 'TOT', 'Sandro Tonali', 'Yellow'), (61, 'BOU', 'Adrien Truffert', 'Yellow'), (77, 'BOU', 'Amine Adli', 'Yellow'), (83, 'TOT', 'Pedro Porro', 'Yellow')], 'subs': [(62, 'BOU', 'Amine Adli', 'Justin Kluivert'), (63, 'BOU', 'Evanilson', 'Junior Kroupi'), (74, 'TOT', 'Mathys Tel', 'Luca Williams-Barnett'), (74, 'TOT', 'Lucas Bergvall', 'James Maddison'), (81, 'BOU', 'Ryan Christie', 'Alex Scott'), (81, 'BOU', 'Julio Soler', 'Adrien Truffert'), (81, 'TOT', 'Dejan Kulusevski', 'Mohammed Kudus'), (86, 'BOU', 'Álvaro Rodríguez', 'Adam Smith'), ('90+3', 'TOT', 'Conor Gallagher', 'Sandro Tonali'), ('90+3', 'TOT', 'Archie Gray', 'Pedro Porro')], 'stats': {'Possession %': (49, 51), 'Shots': (14, 11), 'On target': (4, 3), 'Corners': (5, 4), 'Fouls': (18, 12), 'Saves': (3, 3)}, 'referee': 'Sam Barrott'}
BEFORE[('2026-12-26', 'HUL', 'LIV')] = ('26 Dec 2026, before HUL vs LIV', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 16, 8, 5, 3, 7, 29), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'NEW': (8, 16, 7, 4, 5, 4, 25), 'HUL': (9, 16, 6, 6, 4, 6, 24), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'HUL', 'LIV')] = ('1-1', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'HUL': (8, 17, 6, 7, 4, 6, 25), 'NEW': (9, 16, 7, 4, 5, 4, 25), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'HUL', 'LIV')] = {'ht': '0-1', 'goals': [('45+1', 'LIV', 'Alexis Mac Allister', 'Dominik Szoboszlai'), (60, 'HUL', 'John Egan', 'Sorba Thomas')], 'cards': [(38, 'HUL', 'Brooke Norton-Cuffy', 'Yellow'), (77, 'HUL', 'Regan Slater', 'Yellow'), (82, 'LIV', 'Milos Kerkez', 'Yellow'), ('90+2', 'HUL', 'Lucas Gourna-Douath', 'Yellow')], 'subs': [(54, 'HUL', 'Paddy McNair', 'Nobel Mendy'), (71, 'LIV', 'Florian Wirtz', 'Jeremie Frimpong'), (72, 'HUL', 'Jens Hjerto Dahl', 'Matt Crooks'), (72, 'HUL', 'Mohamed-Ali Cho', 'Ilyas Ansah'), (82, 'LIV', 'Federico Chiesa', 'Rio Ngumoha'), (83, 'LIV', 'Kostas Tsimikas', 'Milos Kerkez'), (87, 'HUL', 'Christos Mouzakitis', 'Regan Slater'), (87, 'HUL', 'Joe Gelhardt', 'Mohamed Belloumi'), (89, 'LIV', 'Lewis Koumas', 'Víctor Muñoz')], 'stats': {'Possession %': (32, 68), 'Shots': (11, 21), 'On target': (3, 7), 'Corners': (2, 8), 'Fouls': (8, 10), 'Saves': (6, 2)}, 'attendance': '24,470', 'referee': 'Darren England'}
BEFORE[('2026-12-26', 'NEW', 'MCI')] = ('26 Dec 2026, before NEW vs MCI', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'BHA': (2, 17, 10, 3, 4, 25, 33), 'MCI': (3, 16, 9, 4, 3, 11, 31), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'HUL': (8, 17, 6, 7, 4, 6, 25), 'NEW': (9, 16, 7, 4, 5, 4, 25), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-26', 'NEW', 'MCI')] = ('1-2', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'HUL': (8, 17, 6, 7, 4, 6, 25), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-26', 'NEW', 'MCI')] = {'ht': '1-2', 'goals': [(17, 'MCI', 'Erling Haaland', 'Josko Gvardiol'), (41, 'NEW', 'Jacob Murphy', ''), (44, 'MCI', 'Jérémy Doku', 'Erling Haaland')], 'cards': [('90+8', 'MCI', 'Rayan Cherki', 'Yellow')], 'subs': [(63, 'MCI', 'Iliman Ndiaye', 'Antoine Semenyo'), (64, 'MCI', "Nico O'Reilly", 'Enzo Fernández'), (72, 'NEW', 'Fabian Schär', 'Malick Thiaw'), (73, 'NEW', 'Anthony Elanga', 'Jacob Murphy'), (73, 'NEW', 'Amar Dedic', 'Nico González'), (73, 'NEW', 'Joe Willock', 'Joelinton'), (81, 'MCI', 'Rayan Cherki', 'Jérémy Doku'), (85, 'NEW', 'William Osula', 'Harvey Barnes')], 'stats': {'Possession %': (50, 50), 'Shots': (12, 12), 'On target': (5, 6), 'Corners': (6, 4), 'Fouls': (14, 15), 'Saves': (3, 4)}, 'attendance': '52,473', 'referee': 'Stuart Attwell'}
H2H[frozenset({'HUL', 'LEE'})] = [('04 Jan 2025', 'HUL', 3, 3, 'LEE', 'Championship'), ('31 Aug 2024', 'LEE', 2, 0, 'HUL', 'Championship'), ('01 Apr 2024', 'LEE', 3, 1, 'HUL', 'Championship'), ('20 Sep 2023', 'HUL', 0, 0, 'LEE', 'Championship'), ('16 Sep 2020', 'LEE', 1, 1, 'HUL', 'Carabao Cup')]
H2H[frozenset({'TOT', 'BHA'})] = [('18 Apr 2026', 'TOT', 2, 2, 'BHA', 'Premier League'), ('20 Sep 2025', 'BHA', 2, 2, 'TOT', 'Premier League'), ('25 May 2025', 'TOT', 1, 4, 'BHA', 'Premier League'), ('06 Oct 2024', 'BHA', 3, 2, 'TOT', 'Premier League'), ('10 Feb 2024', 'TOT', 2, 1, 'BHA', 'Premier League')]
H2H[frozenset({'EVE', 'MCI'})] = [('04 May 2026', 'EVE', 3, 3, 'MCI', 'Premier League'), ('18 Oct 2025', 'MCI', 2, 0, 'EVE', 'Premier League'), ('19 Apr 2025', 'EVE', 0, 2, 'MCI', 'Premier League'), ('26 Dec 2024', 'MCI', 1, 1, 'EVE', 'Premier League'), ('10 Feb 2024', 'MCI', 2, 0, 'EVE', 'Premier League')]
H2H[frozenset({'COV', 'BRE'})] = [('20 Feb 2021', 'COV', 2, 0, 'BRE', 'Championship'), ('17 Oct 2020', 'BRE', 2, 0, 'COV', 'Championship'), ('22 Mar 2014', 'BRE', 3, 1, 'COV', 'League One'), ('29 Sep 2013', 'COV', 0, 2, 'BRE', 'League One'), ('06 Apr 2013', 'COV', 1, 1, 'BRE', 'League One')]
H2H[frozenset({'CRY', 'BOU'})] = [('03 May 2026', 'BOU', 3, 0, 'CRY', 'Premier League'), ('18 Oct 2025', 'CRY', 3, 3, 'BOU', 'Premier League'), ('19 Apr 2025', 'CRY', 0, 0, 'BOU', 'Premier League'), ('26 Dec 2024', 'BOU', 0, 0, 'CRY', 'Premier League'), ('02 Apr 2024', 'BOU', 1, 0, 'CRY', 'Premier League')]
H2H[frozenset({'FUL', 'ARS'})] = [('02 May 2026', 'ARS', 3, 0, 'FUL', 'Premier League'), ('18 Oct 2025', 'FUL', 0, 1, 'ARS', 'Premier League'), ('01 Apr 2025', 'ARS', 2, 1, 'FUL', 'Premier League'), ('08 Dec 2024', 'FUL', 1, 1, 'ARS', 'Premier League'), ('31 Dec 2023', 'FUL', 2, 1, 'ARS', 'Premier League')]
H2H[frozenset({'MUN', 'SUN'})] = [('09 May 2026', 'SUN', 0, 0, 'MUN', 'Premier League'), ('04 Oct 2025', 'MUN', 2, 0, 'SUN', 'Premier League'), ('09 Apr 2017', 'SUN', 0, 3, 'MUN', 'Premier League'), ('26 Dec 2016', 'MUN', 3, 1, 'SUN', 'Premier League'), ('13 Feb 2016', 'SUN', 2, 1, 'MUN', 'Premier League')]
H2H[frozenset({'NEW', 'NFO'})] = [('10 May 2026', 'NFO', 1, 1, 'NEW', 'Premier League'), ('05 Oct 2025', 'NEW', 2, 0, 'NFO', 'Premier League'), ('23 Feb 2025', 'NEW', 4, 3, 'NFO', 'Premier League'), ('10 Nov 2024', 'NFO', 1, 3, 'NEW', 'Premier League'), ('28 Aug 2024', 'NFO', 1, 1, 'NEW', 'Carabao Cup')]
H2H[frozenset({'AVL', 'LIV'})] = [('15 May 2026', 'AVL', 4, 2, 'LIV', 'Premier League'), ('01 Nov 2025', 'LIV', 2, 0, 'AVL', 'Premier League'), ('19 Feb 2025', 'AVL', 2, 2, 'LIV', 'Premier League'), ('09 Nov 2024', 'LIV', 2, 0, 'AVL', 'Premier League'), ('13 May 2024', 'AVL', 3, 3, 'LIV', 'Premier League')]
H2H[frozenset({'IPS', 'CHE'})] = [('13 Apr 2025', 'CHE', 2, 2, 'IPS', 'Premier League'), ('30 Dec 2024', 'IPS', 2, 0, 'CHE', 'Premier League'), ('09 Jan 2011', 'CHE', 7, 0, 'IPS', 'FA Cup'), ('24 Jan 2009', 'CHE', 3, 1, 'IPS', 'FA Cup'), ('01 Apr 2002', 'IPS', 0, 0, 'CHE', 'Premier League')]

# ---- update 2026-12-27 (Matchweek 17, last 3 matches)
BEFORE[('2026-12-27', 'COV', 'CHE')] = ('27 Dec 2026, before COV vs CHE', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'HUL': (8, 17, 6, 7, 4, 6, 25), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'CHE': (10, 16, 7, 2, 7, 1, 23), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 16, 5, 1, 10, -17, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-27', 'COV', 'CHE')] = ('1-3', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
DETAILS[('2026-12-27', 'COV', 'CHE')] = {'ht': '0-1', 'goals': [(7, 'CHE', 'João Pedro', 'Malo Gusto'), (56, 'CHE', 'João Pedro', 'Cole Palmer'), (62, 'CHE', 'João Pedro', 'Morgan Rogers'), (76, 'COV', 'Ephron Mason-Clark', 'Brandon Thomas-Asante')], 'cards': [(50, 'CHE', 'Malo Gusto', 'Yellow'), (81, 'CHE', 'Maxence Lacroix', 'Yellow'), (82, 'COV', 'Gustavo Hamer', 'Yellow'), ('90+1', 'CHE', 'Romeo Lavia', 'Yellow'), ('90+7', 'COV', 'Caleb Yirenkyi', 'Yellow')], 'subs': [(57, 'COV', 'Brandon Thomas-Asante', 'Sidiki Cherif'), (66, 'CHE', 'Danny Welbeck', 'João Pedro'), (74, 'COV', 'Caleb Yirenkyi', 'Victor Torp'), (74, 'COV', 'Jay Da Silva', 'Aurèle Amenda'), (75, 'COV', 'Ephron Mason-Clark', 'Yann Gboho'), (75, 'CHE', 'Wesley Fofana', 'Malo Gusto'), (75, 'CHE', 'Romeo Lavia', 'Moisés Caicedo'), ('90+3', 'CHE', 'Valentín Barco', 'Jordan Henderson'), ('90+3', 'CHE', 'Geovany Quenda', 'Cole Palmer')], 'stats': {'Possession %': (28, 72), 'Shots': (11, 13), 'On target': (4, 4), 'Corners': (5, 1), 'Fouls': (15, 11), 'Saves': (1, 4)}, 'attendance': '31,729', 'referee': 'Farai Hallam'}
BEFORE[('2026-12-27', 'MUN', 'NFO')] = ('27 Dec 2026, before MUN vs NFO', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 16, 4, 6, 6, -4, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'FUL': (17, 17, 2, 7, 8, -12, 13), 'IPS': (18, 17, 3, 4, 10, -17, 13), 'CRY': (19, 16, 3, 3, 10, -16, 12), 'MUN': (20, 16, 2, 5, 9, -14, 11)})
RESULTS[('2026-12-27', 'MUN', 'NFO')] = ('2-0', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'IPS': (19, 17, 3, 4, 10, -17, 13), 'CRY': (20, 16, 3, 3, 10, -16, 12)})
DETAILS[('2026-12-27', 'MUN', 'NFO')] = {'ht': '0-0', 'goals': [(47, 'MUN', 'Youri Tielemans', ''), (51, 'MUN', 'Marcus Rashford', 'Bruno Fernandes')], 'cards': [(28, 'MUN', 'Bruno Fernandes', 'Yellow'), (49, 'NFO', 'Liam Delap', 'Yellow'), (54, 'MUN', 'Harry Maguire', 'Yellow'), (54, 'NFO', 'Ousmane Diomande', 'Yellow')], 'subs': [(45, 'NFO', 'Neco Williams', 'Daniel Muñoz'), (65, 'NFO', 'Igor Jesus', 'Dan Ndoye'), (66, 'NFO', 'James McAtee', 'Xaver Schlager'), (66, 'NFO', 'Nikola Milenkovic', 'Jair Cunha'), (69, 'MUN', 'Diogo Dalot', 'Patrick Dorgu'), (78, 'MUN', 'Ayden Heaven', 'Noussair Mazraoui'), (79, 'MUN', 'Andrey Santos', 'Bryan Mbeumo'), (88, 'MUN', 'Shea Lacey', 'Marcus Rashford'), (88, 'MUN', 'Joshua Zirkzee', 'Youri Tielemans')], 'stats': {'Possession %': (55, 45), 'Shots': (16, 13), 'On target': (3, 4), 'Corners': (7, 2), 'Fouls': (9, 14), 'Saves': (3, 2)}, 'attendance': '74,118', 'referee': 'Andy Madley'}
BEFORE[('2026-12-27', 'CRY', 'ARS')] = ('27 Dec 2026, before CRY vs ARS', {'ARS': (1, 16, 11, 4, 1, 14, 37), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'IPS': (19, 17, 3, 4, 10, -17, 13), 'CRY': (20, 16, 3, 3, 10, -16, 12)})
RESULTS[('2026-12-27', 'CRY', 'ARS')] = ('1-1', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
DETAILS[('2026-12-27', 'CRY', 'ARS')] = {'ht': '0-0', 'goals': [(71, 'ARS', 'Kai Havertz', 'Martin Ødegaard'), (80, 'CRY', 'Axel Disasi', 'Daichi Kamada')], 'cards': [(9, 'CRY', 'Chris Richards', 'Yellow'), (48, 'CRY', 'Darío Osorio', 'Yellow'), (48, 'ARS', 'Ben White', 'Yellow'), (50, 'ARS', 'Riccardo Calafiori', 'Yellow'), (54, 'ARS', 'Max Dowman', 'Yellow')], 'subs': [(56, 'ARS', 'Jurriën Timber', 'Ben White'), (56, 'ARS', 'Piero Hincapié', 'Riccardo Calafiori'), (57, 'ARS', 'Noni Madueke', 'Max Dowman'), (67, 'CRY', 'Jørgen Strand Larsen', 'Eddie Nketiah'), (70, 'ARS', 'Eberechi Eze', 'Christos Tzolis'), (86, 'ARS', 'Viktor Gyökeres', 'Kai Havertz'), (87, 'CRY', 'Zavier Gozo', 'Darío Osorio'), (87, 'CRY', 'Jefferson Lerma', 'Jaydee Canvot'), ('90+3', 'CRY', 'Evann Guessand', 'Yéremy Pino')], 'stats': {'Possession %': (34, 66), 'Shots': (6, 9), 'On target': (1, 7), 'Corners': (1, 9), 'Fouls': (14, 13), 'Saves': (6, 0)}, 'referee': 'Paul Tierney'}

# ---- update 2026-12-29 (Matchweek 18, first 3 matches)
BEFORE[('2026-12-29', 'HUL', 'LEE')] = ('29 Dec 2026, before HUL vs LEE', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LIV': (4, 17, 8, 6, 3, 7, 30), 'AVL': (5, 17, 7, 7, 3, 8, 28), 'LEE': (6, 17, 7, 6, 4, 8, 27), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'HUL': (9, 17, 6, 7, 4, 6, 25), 'NEW': (10, 17, 7, 4, 6, 3, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
RESULTS[('2026-12-29', 'HUL', 'LEE')] = ('0-5', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LEE': (4, 18, 8, 6, 4, 13, 30), 'LIV': (5, 17, 8, 6, 3, 7, 30), 'AVL': (6, 17, 7, 7, 3, 8, 28), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'HUL': (10, 18, 6, 7, 5, 1, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
DETAILS[('2026-12-29', 'HUL', 'LEE')] = {'ht': '0-3', 'goals': [(5, 'LEE', 'Dominic Calvert-Lewin (pen)', ''), (37, 'LEE', 'James Justin', ''), (40, 'LEE', 'Nico Elvedi', 'Sean Longstaff'), (80, 'LEE', 'Anton Stach', 'Sean Longstaff'), (87, 'LEE', 'Anton Stach', 'Harry Wilson')], 'cards': [(25, 'HUL', 'Sorba Thomas', 'Yellow'), (50, 'HUL', 'Semi Ajayi', 'Yellow'), (73, 'HUL', 'Matt Crooks', 'Yellow')], 'subs': [(45, 'HUL', 'Charlie Hughes', 'Sorba Thomas'), (45, 'HUL', 'Mohamed-Ali Cho', 'Ilyas Ansah'), (58, 'HUL', 'Jens Hjerto Dahl', 'Mohamed Belloumi'), (61, 'LEE', 'Harry Wilson', 'Noah Okafor'), (61, 'LEE', 'Anton Stach', 'Ao Tanaka'), (67, 'LEE', 'Gabriel Gudmundsson', 'James Justin'), (67, 'LEE', 'Lukas Nmecha', 'Dominic Calvert-Lewin'), (69, 'HUL', 'Lucas Herrington', 'John Egan'), (76, 'HUL', 'Christos Mouzakitis', 'Joe Gelhardt'), (79, 'LEE', 'Jaka Bijol', 'Nico Elvedi')], 'stats': {'Possession %': (29, 71), 'Shots': (2, 15), 'On target': (2, 6), 'Corners': (2, 7), 'Fouls': (13, 4), 'Saves': (1, 2)}, 'attendance': '24,468', 'referee': 'Thomas Bramall'}
BEFORE[('2026-12-29', 'TOT', 'BHA')] = ('29 Dec 2026, before TOT vs BHA', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'MCI': (2, 17, 10, 4, 3, 12, 34), 'BHA': (3, 17, 10, 3, 4, 25, 33), 'LEE': (4, 18, 8, 6, 4, 13, 30), 'LIV': (5, 17, 8, 6, 3, 7, 30), 'AVL': (6, 17, 7, 7, 3, 8, 28), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'HUL': (10, 18, 6, 7, 5, 1, 25), 'TOT': (11, 17, 6, 5, 6, 1, 23), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
RESULTS[('2026-12-29', 'TOT', 'BHA')] = ('1-1', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'BHA': (2, 18, 10, 4, 4, 25, 34), 'MCI': (3, 17, 10, 4, 3, 12, 34), 'LEE': (4, 18, 8, 6, 4, 13, 30), 'LIV': (5, 17, 8, 6, 3, 7, 30), 'AVL': (6, 17, 7, 7, 3, 8, 28), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'HUL': (10, 18, 6, 7, 5, 1, 25), 'TOT': (11, 18, 6, 6, 6, 1, 24), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
DETAILS[('2026-12-29', 'TOT', 'BHA')] = {'ht': '1-1', 'goals': [(4, 'TOT', 'Omar Marmoush', 'Mathys Tel'), (33, 'BHA', 'Charalambos Kostoulas', 'Pascal Gross')], 'cards': [(21, 'TOT', 'Conor Gallagher', 'Yellow'), (38, 'TOT', 'Omar Marmoush', 'Yellow'), (38, 'BHA', 'Ferdi Kadioglu', 'Yellow'), (40, 'BHA', 'Charalambos Kostoulas', 'Yellow'), (52, 'BHA', 'Diego Gómez', 'Yellow'), (80, 'TOT', 'James Maddison', 'Yellow'), (87, 'TOT', 'Pedro Porro', 'Yellow'), ('90+2', 'BHA', 'Mats Wieffer', 'Yellow')], 'subs': [(45, 'TOT', 'Rodrigo Bentancur', 'Conor Gallagher'), (67, 'BHA', 'Yasin Ayari', 'Jack Hinshelwood'), (68, 'BHA', 'Mats Wieffer', 'Maxim De Cuyper'), (72, 'TOT', 'Dominic Solanke', 'Omar Marmoush'), (73, 'TOT', 'James Maddison', 'Lucas Bergvall'), (73, 'TOT', 'Luca Williams-Barnett', 'Mathys Tel'), (77, 'BHA', 'Costinha', 'Ferdi Kadioglu'), (77, 'BHA', 'Yankuba Minteh', 'Diego Gómez'), (79, 'TOT', 'Marcos Senesi', 'Andy Robertson'), (82, 'BHA', 'Georginio Rutter', 'Charalambos Kostoulas')], 'stats': {'Possession %': (54, 46), 'Shots': (11, 15), 'On target': (3, 5), 'Corners': (3, 4), 'Fouls': (8, 17), 'Saves': (4, 2)}, 'attendance': '61,489', 'referee': 'Jarred Gillett'}
BEFORE[('2026-12-29', 'EVE', 'MCI')] = ('29 Dec 2026, before EVE vs MCI', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'BHA': (2, 18, 10, 4, 4, 25, 34), 'MCI': (3, 17, 10, 4, 3, 12, 34), 'LEE': (4, 18, 8, 6, 4, 13, 30), 'LIV': (5, 17, 8, 6, 3, 7, 30), 'AVL': (6, 17, 7, 7, 3, 8, 28), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'HUL': (10, 18, 6, 7, 5, 1, 25), 'TOT': (11, 18, 6, 6, 6, 1, 24), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'NFO': (13, 17, 4, 6, 7, -6, 18), 'EVE': (14, 17, 4, 6, 7, -7, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
RESULTS[('2026-12-29', 'EVE', 'MCI')] = ('0-0', {'ARS': (1, 17, 11, 5, 1, 14, 38), 'MCI': (2, 18, 10, 5, 3, 12, 35), 'BHA': (3, 18, 10, 4, 4, 25, 34), 'LEE': (4, 18, 8, 6, 4, 13, 30), 'LIV': (5, 17, 8, 6, 3, 7, 30), 'AVL': (6, 17, 7, 7, 3, 8, 28), 'BRE': (7, 17, 6, 8, 3, 12, 26), 'CHE': (8, 17, 8, 2, 7, 3, 26), 'NEW': (9, 17, 7, 4, 6, 3, 25), 'HUL': (10, 18, 6, 7, 5, 1, 25), 'TOT': (11, 18, 6, 6, 6, 1, 24), 'BOU': (12, 17, 6, 5, 6, -1, 23), 'EVE': (13, 18, 4, 7, 7, -7, 19), 'NFO': (14, 17, 4, 6, 7, -6, 18), 'SUN': (15, 17, 4, 5, 8, -9, 17), 'COV': (16, 17, 5, 1, 11, -19, 16), 'MUN': (17, 17, 3, 5, 9, -12, 14), 'FUL': (18, 17, 2, 7, 8, -12, 13), 'CRY': (19, 17, 3, 4, 10, -16, 13), 'IPS': (20, 17, 3, 4, 10, -17, 13)})
DETAILS[('2026-12-29', 'EVE', 'MCI')] = {'ht': '0-0', 'goals': [], 'cards': [(23, 'MCI', 'Jérémy Doku', 'Yellow'), (84, 'MCI', 'Enzo Fernández', 'Yellow')], 'subs': [(64, 'MCI', 'Iliman Ndiaye', 'Jérémy Doku'), (64, 'MCI', 'Enzo Fernández', 'Rayan Cherki'), (64, 'MCI', 'Abdukodir Khusanov', 'Matheus Nunes'), (79, 'EVE', 'Hayden Hackney', 'Harrison Armstrong'), (79, 'EVE', 'Thierno Barry', 'Brennan Johnson'), (85, 'EVE', 'Merlin Röhl', 'Charly Alcaraz')], 'stats': {'Possession %': (42, 58), 'Shots': (11, 9), 'On target': (3, 1), 'Corners': (4, 4), 'Fouls': (11, 9), 'Saves': (2, 3)}, 'referee': 'Chris Kavanagh'}
H2H[frozenset({'LEE', 'EVE'})] = [('26 Jan 2026', 'EVE', 1, 1, 'LEE', 'Premier League'), ('18 Aug 2025', 'LEE', 1, 0, 'EVE', 'Premier League'), ('18 Feb 2023', 'EVE', 1, 0, 'LEE', 'Premier League'), ('30 Aug 2022', 'LEE', 1, 1, 'EVE', 'Premier League'), ('12 Feb 2022', 'EVE', 3, 0, 'LEE', 'Premier League')]
H2H[frozenset({'BHA', 'MUN'})] = [('16 Sep 2026', 'MUN', 2, 3, 'BHA', 'Carabao Cup'), ('24 May 2026', 'BHA', 0, 3, 'MUN', 'Premier League'), ('11 Jan 2026', 'MUN', 1, 2, 'BHA', 'FA Cup'), ('25 Oct 2025', 'MUN', 4, 2, 'BHA', 'Premier League'), ('19 Jan 2025', 'MUN', 1, 3, 'BHA', 'Premier League')]
H2H[frozenset({'ARS', 'IPS'})] = [('15 Sep 2026', 'IPS', 2, 4, 'ARS', 'Carabao Cup'), ('20 Apr 2025', 'IPS', 0, 4, 'ARS', 'Premier League'), ('27 Dec 2024', 'ARS', 1, 0, 'IPS', 'Premier League'), ('25 Jan 2011', 'ARS', 3, 0, 'IPS', 'League Cup'), ('12 Jan 2011', 'IPS', 1, 0, 'ARS', 'League Cup')]
H2H[frozenset({'BRE', 'CRY'})] = [('17 May 2026', 'BRE', 2, 2, 'CRY', 'Premier League'), ('01 Nov 2025', 'CRY', 2, 0, 'BRE', 'Premier League'), ('26 Jan 2025', 'CRY', 1, 2, 'BRE', 'Premier League'), ('18 Aug 2024', 'BRE', 2, 1, 'CRY', 'Premier League'), ('30 Dec 2023', 'CRY', 3, 1, 'BRE', 'Premier League')]
H2H[frozenset({'LIV', 'COV'})] = [('28 Apr 2001', 'COV', 0, 2, 'LIV', 'Premier League'), ('12 Nov 2000', 'LIV', 4, 1, 'COV', 'Premier League'), ('01 Apr 2000', 'COV', 0, 3, 'LIV', 'Premier League'), ('18 Dec 1999', 'LIV', 2, 0, 'COV', 'Premier League'), ('30 Jan 1999', 'COV', 2, 1, 'LIV', 'Premier League')]
H2H[frozenset({'NFO', 'FUL'})] = [('15 Mar 2026', 'NFO', 0, 0, 'FUL', 'Premier League'), ('22 Dec 2025', 'FUL', 1, 0, 'NFO', 'Premier League'), ('15 Feb 2025', 'FUL', 2, 1, 'NFO', 'Premier League'), ('28 Sep 2024', 'NFO', 0, 1, 'FUL', 'Premier League'), ('02 Apr 2024', 'NFO', 3, 1, 'FUL', 'Premier League')]
H2H[frozenset({'SUN', 'HUL'})] = [('08 Sep 2026', 'SUN', 1, 0, 'HUL', 'Carabao Cup'), ('22 Feb 2025', 'SUN', 0, 1, 'HUL', 'Championship'), ('20 Oct 2024', 'HUL', 0, 1, 'SUN', 'Championship'), ('19 Jan 2024', 'SUN', 0, 1, 'HUL', 'Championship'), ('26 Dec 2023', 'HUL', 0, 1, 'SUN', 'Championship')]
H2H[frozenset({'BOU', 'AVL'})] = [('28 Oct 2026', 'BOU', 3, 0, 'AVL', 'Carabao Cup'), ('07 Feb 2026', 'BOU', 1, 1, 'AVL', 'Premier League'), ('09 Nov 2025', 'AVL', 4, 0, 'BOU', 'Premier League'), ('10 May 2025', 'BOU', 0, 1, 'AVL', 'Premier League'), ('26 Oct 2024', 'AVL', 1, 1, 'BOU', 'Premier League')]
H2H[frozenset({'CHE', 'NEW'})] = [('14 Mar 2026', 'CHE', 0, 1, 'NEW', 'Premier League'), ('20 Dec 2025', 'NEW', 2, 2, 'CHE', 'Premier League'), ('11 May 2025', 'NEW', 2, 0, 'CHE', 'Premier League'), ('30 Oct 2024', 'NEW', 2, 0, 'CHE', 'Carabao Cup'), ('27 Oct 2024', 'CHE', 2, 1, 'NEW', 'Premier League')]
H2H[frozenset({'MCI', 'TOT'})] = [('01 Feb 2026', 'TOT', 2, 2, 'MCI', 'Premier League'), ('23 Aug 2025', 'MCI', 0, 2, 'TOT', 'Premier League'), ('26 Feb 2025', 'TOT', 0, 1, 'MCI', 'Premier League'), ('23 Nov 2024', 'MCI', 0, 4, 'TOT', 'Premier League'), ('30 Oct 2024', 'TOT', 2, 1, 'MCI', 'Carabao Cup')]

TBC_RAW = """
    
    
    
    
    
    
    
    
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
{_share.head("epl")}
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
{_share.bar("epl")}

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
</script>
{_share.script("epl")}
</body></html>"""
write("index.html", _share.finish(page, "epl"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote epl.ics, {len(CLUBS)} team feeds, index.html")
