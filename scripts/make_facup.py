"""FA Cup auto-updating calendar.

Builds (in the repository root):
  facup.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "facup")
SITE = "sultan-gaming.github.io/football-calendars/facup"
CET = ZoneInfo("Europe/London")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "BRE": "Brentford",
    "HUL": "Hull City",
    "SUN": "Sunderland",
    "MID": "Middlesbrough",
    "IPS": "Ipswich Town",
    "BOU": "AFC Bournemouth",
    "NFO": "Nottingham Forest",
    "LIV": "Liverpool",
    "WRE": "Wrexham",
    "WAT": "Watford",
    "LEE": "Leeds United",
    "CRY": "Crystal Palace",
    "GRI": "Grimsby Town",
    "REA": "Reading",
    "SHE": "Sheffield United",
    "LIN": "Lincoln City",
    "WOL": "Wolverhampton Wanderers",
    "EVE": "Everton",
    "PRE": "Preston North End",
    "WES": "West Ham United",
    "AVL": "Aston Villa",
    "BRI": "Bristol City",
    "LUT": "Luton Town",
    "POR": "Portsmouth",
    "SOU": "Southampton",
    "MI1": "Millwall",
    "LEY": "Leyton Orient",
    "CH1": "Chesterfield",
    "SHR": "Shrewsbury Town",
    "BIR": "Birmingham City",
    "LEI": "Leicester City",
    "WIG": "Wigan Athletic",
    "BLA": "Blackburn Rovers",
    "NEW": "Newcastle United",
    "NOR": "Norwich City",
    "DER": "Derby County",
    "BA1": "Barnet",
    "YOR": "York City",
    "COV": "Coventry City",
    "BA2": "Barrow",
    "BL1": "Blackpool",
    "QUE": "Queens Park Rangers",
    "MAN": "Mansfield Town",
    "TOT": "Tottenham Hotspur",
    "EXE": "Exeter City",
    "MCI": "Manchester City",
    "NE1": "Newport County",
    "SWA": "Swansea City",
    "BRA": "Bradford City",
    "ARS": "Arsenal",
    "FUL": "Fulham",
    "BHA": "Brighton & Hove Albion",
    "MI2": "Milton Keynes Dons",
    "CAR": "Cardiff City",
    "CHA": "Charlton Athletic",
    "ROT": "Rotherham United",
    "CRE": "Crewe Alexandra",
    "GUI": "Notts County",
    "CHE": "Chelsea",
    "MUN": "Manchester United",
    "WE1": "West Bromwich Albion",
    "STO": "Stoke City",
    "BO1": "Bolton Wanderers",
    "BUR": "Burnley",
}
CITY = {
    "BRE": "Gtech Community Stadium, London",
    "HUL": "MKM Stadium, Hull",
    "SUN": "Stadium of Light, Sunderland",
    "MID": "Middlesbrough",
    "IPS": "Portman Road, Ipswich",
    "BOU": "Vitality Stadium, Bournemouth",
    "NFO": "City Ground, Nottingham",
    "LIV": "Anfield, Liverpool",
    "WRE": "Wrexham",
    "WAT": "Watford",
    "LEE": "Elland Road, Leeds",
    "CRY": "Selhurst Park, London",
    "GRI": "Grimsby Town",
    "REA": "Reading",
    "SHE": "Sheffield United",
    "LIN": "Lincoln City",
    "WOL": "Wolverhampton Wanderers",
    "EVE": "Hill Dickinson Stadium, Liverpool",
    "PRE": "Preston North End",
    "WES": "West Ham United",
    "AVL": "Villa Park, Birmingham",
    "BRI": "Bristol City",
    "LUT": "Luton Town",
    "POR": "Portsmouth",
    "SOU": "Southampton",
    "MI1": "Millwall",
    "LEY": "Leyton Orient",
    "CH1": "Chesterfield",
    "SHR": "Shrewsbury Town",
    "BIR": "Birmingham City",
    "LEI": "Leicester City",
    "WIG": "Wigan Athletic",
    "BLA": "Blackburn Rovers",
    "NEW": "St James' Park, Newcastle",
    "NOR": "Norwich City",
    "DER": "Derby County",
    "BA1": "Barnet",
    "YOR": "York City",
    "COV": "Coventry Building Society Arena, Coventry",
    "BA2": "Barrow",
    "BL1": "Blackpool",
    "QUE": "Queens Park Rangers",
    "MAN": "Mansfield Town",
    "TOT": "Tottenham Hotspur Stadium, London",
    "EXE": "Exeter City",
    "MCI": "Etihad Stadium, Manchester",
    "NE1": "Newport County",
    "SWA": "Swansea City",
    "BRA": "Bradford City",
    "ARS": "Emirates Stadium, London",
    "FUL": "Craven Cottage, London",
    "BHA": "Amex Stadium, Brighton",
    "MI2": "Milton Keynes Dons",
    "CAR": "Cardiff City",
    "CHA": "Charlton Athletic",
    "ROT": "Rotherham United",
    "CRE": "Crewe Alexandra",
    "GUI": "Notts County",
    "CHE": "Stamford Bridge, London",
    "MUN": "Old Trafford, Manchester",
    "WE1": "West Bromwich Albion",
    "STO": "Stoke City",
    "BO1": "Bolton Wanderers",
    "BUR": "Burnley",
}  # used as the event location
COLOUR = {
    "BRE": "🤍❤️",
    "HUL": "🧡🖤",
    "SUN": "❤️🤍",
    "MID": "❤️🤍",
    "IPS": "💙🤍",
    "BOU": "🖤❤️",
    "NFO": "❤️🤍",
    "LIV": "❤️❤️",
    "WRE": "❤️🤍",
    "WAT": "💛🖤",
    "LEE": "🤍🤍",
    "CRY": "❤️💙",
    "GRI": "🤍🤍",
    "REA": "💙🤍",
    "SHE": "❤️🤍",
    "LIN": "🤍🤍",
    "WOL": "🧡🖤",
    "EVE": "💙🤍",
    "PRE": "🤍💙",
    "WES": "❤️💙",
    "AVL": "❤️🩵",
    "BRI": "❤️🤍",
    "LUT": "🧡💙",
    "POR": "💙🤍",
    "SOU": "❤️🤍",
    "MI1": "💙🤍",
    "LEY": "🤍🤍",
    "CH1": "🤍🤍",
    "SHR": "🤍🤍",
    "BIR": "💙🤍",
    "LEI": "💙🤍",
    "WIG": "💙🤍",
    "BLA": "💙🤍",
    "NEW": "🖤🤍",
    "NOR": "💛💚",
    "DER": "🤍🖤",
    "BA1": "🤍🤍",
    "YOR": "🤍🤍",
    "COV": "🩵🩵",
    "BA2": "🤍🤍",
    "BL1": "🤍🤍",
    "QUE": "💙🤍",
    "MAN": "🤍🤍",
    "TOT": "🤍💙",
    "EXE": "🤍🤍",
    "MCI": "🩵🤍",
    "NE1": "🤍🤍",
    "SWA": "🤍🖤",
    "BRA": "🤍🤍",
    "ARS": "❤️🤍",
    "FUL": "🤍🖤",
    "BHA": "💙🤍",
    "MI2": "🤍🤍",
    "CAR": "💙💙",
    "CHA": "❤️🤍",
    "ROT": "🤍🤍",
    "CRE": "🤍🤍",
    "GUI": "🤍🤍",
    "CHE": "💙💙",
    "MUN": "❤️🖤",
    "WE1": "💙🤍",
    "STO": "❤️🤍",
    "BO1": "🤍💙",
    "BUR": "❤️💙",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# cup competition: no table (zeros kept only so shared helpers work)
AS_OF = "—"
TABLE = {
    "BRE": (1, 0, 0, 0, 0, 0, 0),
    "HUL": (2, 0, 0, 0, 0, 0, 0),
    "SUN": (3, 0, 0, 0, 0, 0, 0),
    "MID": (4, 0, 0, 0, 0, 0, 0),
    "IPS": (5, 0, 0, 0, 0, 0, 0),
    "BOU": (6, 0, 0, 0, 0, 0, 0),
    "NFO": (7, 0, 0, 0, 0, 0, 0),
    "LIV": (8, 0, 0, 0, 0, 0, 0),
    "WRE": (9, 0, 0, 0, 0, 0, 0),
    "WAT": (10, 0, 0, 0, 0, 0, 0),
    "LEE": (11, 0, 0, 0, 0, 0, 0),
    "CRY": (12, 0, 0, 0, 0, 0, 0),
    "GRI": (13, 0, 0, 0, 0, 0, 0),
    "REA": (14, 0, 0, 0, 0, 0, 0),
    "SHE": (15, 0, 0, 0, 0, 0, 0),
    "LIN": (16, 0, 0, 0, 0, 0, 0),
    "WOL": (17, 0, 0, 0, 0, 0, 0),
    "EVE": (18, 0, 0, 0, 0, 0, 0),
    "PRE": (19, 0, 0, 0, 0, 0, 0),
    "WES": (20, 0, 0, 0, 0, 0, 0),
    "AVL": (21, 0, 0, 0, 0, 0, 0),
    "BRI": (22, 0, 0, 0, 0, 0, 0),
    "LUT": (23, 0, 0, 0, 0, 0, 0),
    "POR": (24, 0, 0, 0, 0, 0, 0),
    "SOU": (25, 0, 0, 0, 0, 0, 0),
    "MI1": (26, 0, 0, 0, 0, 0, 0),
    "LEY": (27, 0, 0, 0, 0, 0, 0),
    "CH1": (28, 0, 0, 0, 0, 0, 0),
    "SHR": (29, 0, 0, 0, 0, 0, 0),
    "BIR": (30, 0, 0, 0, 0, 0, 0),
    "LEI": (31, 0, 0, 0, 0, 0, 0),
    "WIG": (32, 0, 0, 0, 0, 0, 0),
    "BLA": (33, 0, 0, 0, 0, 0, 0),
    "NEW": (34, 0, 0, 0, 0, 0, 0),
    "NOR": (35, 0, 0, 0, 0, 0, 0),
    "DER": (36, 0, 0, 0, 0, 0, 0),
    "BA1": (37, 0, 0, 0, 0, 0, 0),
    "YOR": (38, 0, 0, 0, 0, 0, 0),
    "COV": (39, 0, 0, 0, 0, 0, 0),
    "BA2": (40, 0, 0, 0, 0, 0, 0),
    "BL1": (41, 0, 0, 0, 0, 0, 0),
    "QUE": (42, 0, 0, 0, 0, 0, 0),
    "MAN": (43, 0, 0, 0, 0, 0, 0),
    "TOT": (44, 0, 0, 0, 0, 0, 0),
    "EXE": (45, 0, 0, 0, 0, 0, 0),
    "MCI": (46, 0, 0, 0, 0, 0, 0),
    "NE1": (47, 0, 0, 0, 0, 0, 0),
    "SWA": (48, 0, 0, 0, 0, 0, 0),
    "BRA": (49, 0, 0, 0, 0, 0, 0),
    "ARS": (50, 0, 0, 0, 0, 0, 0),
    "FUL": (51, 0, 0, 0, 0, 0, 0),
    "BHA": (52, 0, 0, 0, 0, 0, 0),
    "MI2": (53, 0, 0, 0, 0, 0, 0),
    "CAR": (54, 0, 0, 0, 0, 0, 0),
    "CHA": (55, 0, 0, 0, 0, 0, 0),
    "ROT": (56, 0, 0, 0, 0, 0, 0),
    "CRE": (57, 0, 0, 0, 0, 0, 0),
    "GUI": (58, 0, 0, 0, 0, 0, 0),
    "CHE": (59, 0, 0, 0, 0, 0, 0),
    "MUN": (60, 0, 0, 0, 0, 0, 0),
    "WE1": (61, 0, 0, 0, 0, 0, 0),
    "STO": (62, 0, 0, 0, 0, 0, 0),
    "BO1": (63, 0, 0, 0, 0, 0, 0),
    "BUR": (64, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2027-01-10", "14:30", "BRE", "HUL", "Round 3"),
    ("2027-01-09", "12:15", "SUN", "MID", "Round 3"),
    ("2027-01-09", "15:00", "IPS", "BOU", "Round 3"),
    ("2027-01-09", "17:15", "NFO", "LIV", "Round 3"),
    ("2027-01-09", "17:15", "WRE", "WAT", "Round 3"),
    ("2027-01-09", "17:45", "LEE", "CRY", "Round 3"),
    ("2027-01-10", "14:30", "GRI", "REA", "Round 3"),
    ("2027-01-09", "15:00", "SHE", "LIN", "Round 3"),
    ("2027-01-08", "19:30", "WOL", "EVE", "Round 3"),
    ("2027-01-10", "14:30", "PRE", "WES", "Round 3"),
    ("2027-01-09", "17:45", "AVL", "BRI", "Round 3"),
    ("2027-01-09", "15:00", "LUT", "POR", "Round 3"),
    ("2027-01-08", "19:30", "SOU", "MI1", "Round 3"),
    ("2027-01-09", "15:00", "LEY", "CH1", "Round 3"),
    ("2027-01-09", "12:15", "SHR", "BIR", "Round 3"),
    ("2027-01-08", "19:30", "LEI", "WIG", "Round 3"),
    ("2027-01-11", "19:30", "BLA", "NEW", "Round 3"),
    ("2027-01-10", "14:30", "NOR", "DER", "Round 3"),
    ("2027-01-09", "15:00", "BA1", "YOR", "Round 3"),
    ("2027-01-10", "12:00", "COV", "BA2", "Round 3"),
    ("2027-01-09", "15:00", "BL1", "QUE", "Round 3"),
    ("2027-01-10", "13:30", "MAN", "TOT", "Round 3"),
    ("2027-01-09", "20:00", "EXE", "MCI", "Round 3"),
    ("2027-01-09", "12:15", "NE1", "SWA", "Round 3"),
    ("2027-01-08", "19:45", "BRA", "ARS", "Round 3"),
    ("2027-01-09", "15:00", "FUL", "BHA", "Round 3"),
    ("2027-01-09", "15:00", "MI2", "CAR", "Round 3"),
    ("2027-01-09", "15:00", "CHA", "ROT", "Round 3"),
    ("2027-01-09", "15:00", "CRE", "GUI", "Round 3"),
    ("2027-01-10", "16:30", "CHE", "MUN", "Round 3"),
    ("2027-01-10", "14:30", "WE1", "STO", "Round 3"),
    ("2027-01-09", "12:15", "BO1", "BUR", "Round 3"),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'AVL', 'BRI'})] = [('24 Sep 2020', 'BRI', 0, 3, 'AVL', 'Carabao Cup')]
H2H[frozenset({'BA1', 'YOR'})] = [('27 Oct 2026', 'BA1', 3, 1, 'YOR', 'League Two'), ('18 Feb 2025', 'BA1', 3, 1, 'YOR', 'National League'), ('22 Oct 2024', 'YOR', 3, 1, 'BA1', 'National League'), ('24 Feb 2024', 'BA1', 2, 0, 'YOR', 'National League'), ('26 Sep 2023', 'YOR', 2, 4, 'BA1', 'National League')]
H2H[frozenset({'BL1', 'QUE'})] = [('14 Mar 2023', 'BL1', 6, 1, 'QUE', 'League Championship'), ('16 Aug 2022', 'QUE', 0, 1, 'BL1', 'League Championship'), ('23 Feb 2022', 'QUE', 2, 1, 'BL1', 'League Championship'), ('06 Nov 2021', 'BL1', 1, 1, 'QUE', 'League Championship')]
H2H[frozenset({'BLA', 'NEW'})] = [('27 Feb 2024', 'BLA', 1, 1, 'NEW', 'FA Cup'), ('15 Sep 2020', 'NEW', 1, 0, 'BLA', 'Carabao Cup')]
H2H[frozenset({'BO1', 'BUR'})] = [('27 Feb 2016', 'BO1', 1, 2, 'BUR', 'Championship'), ('17 Oct 2015', 'BUR', 2, 0, 'BO1', 'Championship'), ('11 Feb 2014', 'BO1', 0, 1, 'BUR', 'Championship'), ('03 Aug 2013', 'BUR', 1, 1, 'BO1', 'Championship'), ('09 Feb 2013', 'BO1', 2, 1, 'BUR', 'Championship')]
H2H[frozenset({'BRA', 'ARS'})] = [('11 Dec 2012', 'BRA', 1, 1, 'ARS', 'League Cup, BRA won 3-2 on pens')]
H2H[frozenset({'BRE', 'HUL'})] = [('25 Oct 2026', 'HUL', 1, 1, 'BRE', 'Premier League'), ('01 Feb 2020', 'HUL', 1, 5, 'BRE', 'League Championship'), ('17 Aug 2019', 'BRE', 1, 1, 'HUL', 'League Championship')]
H2H[frozenset({'CHA', 'ROT'})] = [('18 Jan 2025', 'ROT', 4, 2, 'CHA', 'League One'), ('07 Sep 2024', 'CHA', 1, 1, 'ROT', 'League One'), ('09 Apr 2022', 'ROT', 0, 1, 'CHA', 'League One'), ('02 Nov 2021', 'CHA', 1, 1, 'ROT', 'League One')]
H2H[frozenset({'CHE', 'MUN'})] = [('31 Oct 2026', 'CHE', 2, 0, 'MUN', 'Premier League'), ('18 Apr 2026', 'CHE', 0, 1, 'MUN', 'Premier League'), ('20 Sep 2025', 'MUN', 2, 1, 'CHE', 'Premier League'), ('16 May 2025', 'CHE', 1, 0, 'MUN', 'Premier League'), ('03 Nov 2024', 'MUN', 1, 1, 'CHE', 'Premier League')]
H2H[frozenset({'COV', 'BA2'})] = []
H2H[frozenset({'CRE', 'GUI'})] = [('24 Jan 2026', 'GUI', 1, 0, 'CRE', 'League Two'), ('27 Sep 2025', 'CRE', 2, 1, 'GUI', 'League Two'), ('22 Mar 2025', 'GUI', 0, 0, 'CRE', 'League Two'), ('16 Nov 2024', 'CRE', 2, 0, 'GUI', 'League Two'), ('24 Feb 2024', 'GUI', 1, 3, 'CRE', 'League Two')]
H2H[frozenset({'EXE', 'MCI'})] = [('10 Jan 2026', 'MCI', 10, 1, 'EXE', 'FA Cup')]
H2H[frozenset({'FUL', 'BHA'})] = [('24 Jan 2026', 'FUL', 2, 1, 'BHA', 'Premier League'), ('16 Aug 2025', 'BHA', 1, 1, 'FUL', 'Premier League'), ('08 Mar 2025', 'BHA', 2, 1, 'FUL', 'Premier League'), ('05 Dec 2024', 'FUL', 3, 1, 'BHA', 'Premier League'), ('02 Mar 2024', 'FUL', 3, 0, 'BHA', 'Premier League')]
H2H[frozenset({'GRI', 'REA'})] = []
H2H[frozenset({'IPS', 'BOU'})] = [('08 Nov 2026', 'IPS', 1, 2, 'BOU', 'Premier League'), ('02 Apr 2025', 'BOU', 1, 2, 'IPS', 'Premier League'), ('08 Dec 2024', 'IPS', 1, 2, 'BOU', 'Premier League')]
H2H[frozenset({'LEE', 'CRY'})] = [('20 Sep 2026', 'LEE', 0, 0, 'CRY', 'Premier League'), ('15 Mar 2026', 'CRY', 0, 0, 'LEE', 'Premier League'), ('20 Dec 2025', 'LEE', 4, 1, 'CRY', 'Premier League'), ('09 Apr 2023', 'LEE', 1, 5, 'CRY', 'Premier League'), ('09 Oct 2022', 'CRY', 2, 1, 'LEE', 'Premier League')]
H2H[frozenset({'LEI', 'WIG'})] = [('27 Oct 2026', 'LEI', 3, 0, 'WIG', 'League One'), ('04 Jan 2020', 'LEI', 2, 0, 'WIG', 'FA Cup')]
H2H[frozenset({'LEY', 'CH1'})] = [('03 Dec 2023', 'CH1', 1, 0, 'LEY', 'FA Cup')]
H2H[frozenset({'LUT', 'POR'})] = [('01 Mar 2025', 'LUT', 1, 0, 'POR', 'League Championship'), ('17 Aug 2024', 'POR', 0, 0, 'LUT', 'League Championship')]
H2H[frozenset({'MAN', 'TOT'})] = []
H2H[frozenset({'MI2', 'CAR'})] = [('06 Feb 2016', 'CAR', 0, 0, 'MI2', 'Championship'), ('26 Dec 2015', 'MI2', 2, 1, 'CAR', 'Championship'), ('25 Aug 2015', 'MI2', 2, 1, 'CAR', 'League Cup'), ('26 Aug 2008', 'CAR', 2, 1, 'MI2', 'League Cup')]
H2H[frozenset({'NE1', 'SWA'})] = [('05 Sep 2020', 'NE1', 2, 0, 'SWA', 'Carabao Cup')]
H2H[frozenset({'NFO', 'LIV'})] = [('29 Aug 2026', 'LIV', 2, 2, 'NFO', 'Premier League'), ('22 Feb 2026', 'NFO', 0, 1, 'LIV', 'Premier League'), ('22 Nov 2025', 'LIV', 0, 3, 'NFO', 'Premier League'), ('14 Jan 2025', 'NFO', 1, 1, 'LIV', 'Premier League'), ('14 Sep 2024', 'LIV', 0, 1, 'NFO', 'Premier League')]
H2H[frozenset({'NOR', 'DER'})] = [('03 Nov 2026', 'DER', 0, 4, 'NOR', 'League Championship'), ('21 Apr 2026', 'NOR', 2, 1, 'DER', 'League Championship'), ('21 Oct 2025', 'DER', 1, 0, 'NOR', 'League Championship'), ('08 Feb 2025', 'NOR', 1, 1, 'DER', 'League Championship'), ('28 Sep 2024', 'DER', 2, 3, 'NOR', 'League Championship')]
H2H[frozenset({'PRE', 'WES'})] = [('21 Nov 2026', 'WES', 1, 1, 'PRE', 'League Championship')]
H2H[frozenset({'SHE', 'LIN'})] = [('10 Oct 2026', 'SHE', 3, 0, 'LIN', 'League Championship'), ('30 Aug 2023', 'SHE', 0, 0, 'LIN', 'Carabao Cup')]
H2H[frozenset({'SHR', 'BIR'})] = [('29 Mar 2025', 'BIR', 4, 1, 'SHR', 'League One'), ('23 Nov 2024', 'SHR', 3, 2, 'BIR', 'League One'), ('08 Oct 2024', 'SHR', 0, 4, 'BIR', 'EFL Trophy')]
H2H[frozenset({'SOU', 'MI1'})] = [('29 Aug 2026', 'SOU', 5, 1, 'MI1', 'League Championship'), ('01 Jan 2026', 'SOU', 0, 0, 'MI1', 'League Championship'), ('29 Nov 2025', 'MI1', 3, 2, 'SOU', 'League Championship'), ('24 Feb 2024', 'SOU', 1, 2, 'MI1', 'League Championship'), ('04 Nov 2023', 'MI1', 0, 1, 'SOU', 'League Championship')]
H2H[frozenset({'SUN', 'MID'})] = [('03 Feb 2025', 'MID', 2, 3, 'SUN', 'League Championship'), ('21 Sep 2024', 'SUN', 1, 0, 'MID', 'League Championship'), ('04 Feb 2024', 'MID', 1, 1, 'SUN', 'League Championship'), ('07 Oct 2023', 'SUN', 0, 4, 'MID', 'League Championship'), ('22 Jan 2023', 'SUN', 2, 0, 'MID', 'League Championship')]
H2H[frozenset({'WE1', 'STO'})] = [('12 Dec 2026', 'STO', 1, 0, 'WE1', 'League Championship'), ('07 Feb 2026', 'WE1', 0, 0, 'STO', 'League Championship'), ('30 Aug 2025', 'STO', 0, 1, 'WE1', 'League Championship'), ('18 Jan 2025', 'WE1', 1, 1, 'STO', 'League Championship'), ('24 Aug 2024', 'STO', 1, 2, 'WE1', 'League Championship')]
H2H[frozenset({'WOL', 'EVE'})] = [('16 Sep 2026', 'EVE', 1, 0, 'WOL', 'Carabao Cup'), ('07 Jan 2026', 'EVE', 1, 1, 'WOL', 'Premier League'), ('23 Sep 2025', 'WOL', 2, 0, 'EVE', 'Carabao Cup'), ('30 Aug 2025', 'WOL', 2, 3, 'EVE', 'Premier League'), ('08 Mar 2025', 'WOL', 1, 1, 'EVE', 'Premier League')]
H2H[frozenset({'WRE', 'WAT'})] = [('22 Aug 2026', 'WRE', 1, 1, 'WAT', 'League Championship'), ('17 Mar 2026', 'WAT', 3, 1, 'WRE', 'League Championship'), ('13 Dec 2025', 'WRE', 2, 2, 'WAT', 'League Championship')]

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'BRE', 'HUL'})] = [('25 Oct 2026', 'HUL', 1, 1, 'BRE', 'Premier League'), ('01 Feb 2020', 'HUL', 1, 5, 'BRE', 'League Championship'), ('17 Aug 2019', 'BRE', 1, 1, 'HUL', 'League Championship'), ('23 Feb 2019', 'BRE', 5, 1, 'HUL', 'League Championship'), ('15 Dec 2018', 'HUL', 2, 0, 'BRE', 'League Championship')]
H2H[frozenset({'IPS', 'BOU'})] = [('08 Nov 2026', 'IPS', 1, 2, 'BOU', 'Premier League'), ('02 Apr 2025', 'BOU', 1, 2, 'IPS', 'Premier League'), ('08 Dec 2024', 'IPS', 1, 2, 'BOU', 'Premier League'), ('03 Apr 2015', 'IPS', 1, 1, 'BOU', 'League Championship'), ('22 Nov 2014', 'BOU', 2, 2, 'IPS', 'League Championship')]
H2H[frozenset({'GRI', 'REA'})] = [('26 Apr 2003', 'REA', 2, 1, 'GRI', 'League Championship'), ('05 Oct 2002', 'GRI', 0, 3, 'REA', 'League Championship')]
H2H[frozenset({'PRE', 'WES'})] = [('21 Nov 2026', 'WES', 1, 1, 'PRE', 'League Championship'), ('30 May 2005', 'WES', 1, 0, 'PRE', 'League Championship'), ('05 Mar 2005', 'WES', 1, 2, 'PRE', 'League Championship'), ('18 Dec 2004', 'PRE', 2, 1, 'WES', 'League Championship'), ('10 Jan 2004', 'WES', 1, 2, 'PRE', 'League Championship')]
H2H[frozenset({'AVL', 'BRI'})] = [('24 Sep 2020', 'BRI', 0, 3, 'AVL', 'Carabao Cup'), ('13 Apr 2019', 'AVL', 2, 1, 'BRI', 'League Championship'), ('28 Sep 2018', 'BRI', 1, 1, 'AVL', 'League Championship'), ('01 Jan 2018', 'AVL', 5, 0, 'BRI', 'League Championship'), ('25 Aug 2017', 'BRI', 1, 1, 'AVL', 'League Championship')]
H2H[frozenset({'LUT', 'POR'})] = [('01 Mar 2025', 'LUT', 1, 0, 'POR', 'League Championship'), ('17 Aug 2024', 'POR', 0, 0, 'LUT', 'League Championship'), ('29 Jan 2019', 'LUT', 3, 2, 'POR', 'League One'), ('04 Aug 2018', 'POR', 1, 0, 'LUT', 'League One'), ('04 Nov 2017', 'LUT', 1, 0, 'POR', 'FA Cup')]
H2H[frozenset({'LEY', 'CH1'})] = [('03 Dec 2023', 'CH1', 1, 0, 'LEY', 'FA Cup'), ('22 Dec 2018', 'LEY', 3, 1, 'CH1', 'National League'), ('01 Sep 2018', 'CH1', 0, 1, 'LEY', 'National League'), ('14 Feb 2015', 'CH1', 2, 3, 'LEY', 'League One'), ('09 Aug 2014', 'LEY', 1, 2, 'CH1', 'League One')]
H2H[frozenset({'SHR', 'BIR'})] = [('29 Mar 2025', 'BIR', 4, 1, 'SHR', 'League One'), ('23 Nov 2024', 'SHR', 3, 2, 'BIR', 'League One'), ('08 Oct 2024', 'SHR', 0, 4, 'BIR', 'EFL Trophy'), ('22 Aug 2006', 'BIR', 1, 0, 'SHR', 'Carabao Cup')]
H2H[frozenset({'LEI', 'WIG'})] = [('27 Oct 2026', 'LEI', 3, 0, 'WIG', 'League One'), ('04 Jan 2020', 'LEI', 2, 0, 'WIG', 'FA Cup'), ('01 Apr 2014', 'WIG', 2, 2, 'LEI', 'League Championship'), ('14 Sep 2013', 'LEI', 2, 0, 'WIG', 'League Championship'), ('16 Apr 2005', 'LEI', 0, 2, 'WIG', 'League Championship')]
H2H[frozenset({'BLA', 'NEW'})] = [('27 Feb 2024', 'BLA', 1, 1, 'NEW', 'FA Cup'), ('15 Sep 2020', 'NEW', 1, 0, 'BLA', 'Carabao Cup'), ('15 Jan 2019', 'BLA', 2, 4, 'NEW', 'FA Cup'), ('05 Jan 2019', 'NEW', 1, 1, 'BLA', 'FA Cup'), ('02 Jan 2017', 'BLA', 1, 0, 'NEW', 'League Championship')]
H2H[frozenset({'BL1', 'QUE'})] = [('14 Mar 2023', 'BL1', 6, 1, 'QUE', 'League Championship'), ('16 Aug 2022', 'QUE', 0, 1, 'BL1', 'League Championship'), ('23 Feb 2022', 'QUE', 2, 1, 'BL1', 'League Championship'), ('06 Nov 2021', 'BL1', 1, 1, 'QUE', 'League Championship'), ('25 Sep 2018', 'BL1', 2, 0, 'QUE', 'Carabao Cup')]
H2H[frozenset({'NE1', 'SWA'})] = [('05 Sep 2020', 'NE1', 2, 0, 'SWA', 'Carabao Cup'), ('11 Nov 2006', 'NE1', 1, 3, 'SWA', 'FA Cup')]
H2H[frozenset({'MI2', 'CAR'})] = [('06 Feb 2016', 'CAR', 0, 0, 'MI2', 'Championship'), ('26 Dec 2015', 'MI2', 2, 1, 'CAR', 'Championship'), ('25 Aug 2015', 'MI2', 2, 1, 'CAR', 'League Cup'), ('26 Aug 2008', 'CAR', 2, 1, 'MI2', 'League Cup'), ('21 Sep 2004', 'MI2', 1, 4, 'CAR', 'Carabao Cup')]
H2H[frozenset({'CHA', 'ROT'})] = [('18 Jan 2025', 'ROT', 4, 2, 'CHA', 'League One'), ('07 Sep 2024', 'CHA', 1, 1, 'ROT', 'League One'), ('09 Apr 2022', 'ROT', 0, 1, 'CHA', 'League One'), ('02 Nov 2021', 'CHA', 1, 1, 'ROT', 'League One'), ('02 Apr 2018', 'CHA', 3, 1, 'ROT', 'League One')]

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
        return "Kick-off time to be confirmed by the FA. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - FAC ({md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-02-13", None, "🏆 FAC Fourth round (weekend of 13 Feb · draw after round 3)"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//FA Cup//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/London",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "FA Cup fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:facup-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
        out += ["BEGIN:VEVENT", f"UID:facup-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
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


write("facup.ics", build_ics(ALL, "FA Cup (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"FA Cup · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("🏆 FA Cup calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🏆 FAC ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FA Cup {SEASON} calendar</title>
{_share.head("facup")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#7a0019;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#ff6b81;--pre:#262626}}}}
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
.tag.next{{background:#fde2e7;color:#7a0019}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><span class="cur">🏆 Cups</span><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🏆 FA Cup {SEASON} calendar</h1>
<p class="sub">All times UK time (GMT/BST) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("facup")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Round dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the match report · later-round dates are in every club's calendar until the draws decide the ties. Third-round ties are shown on Sat 9 Jan until the FA confirms each date (8–11 Jan).<br>Unofficial fan-made calendar, not affiliated with the organisers or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('FAC ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('facup.ics', 'All FA Cup matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('facup_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('facup_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("facup")}
</body></html>"""
write("index.html", _share.finish(page, "facup"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote facup/facup.ics, {len(CLUBS)} team feeds, index.html")
