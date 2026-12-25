"""Major League Soccer auto-updating calendar.

Builds (in the repository root):
  mls.ics  all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (US Eastern Time)

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import share as _share
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mls")
SITE = "sultan-gaming.github.io/football-calendars/mls"
CET = ZoneInfo("America/New_York")
SEASON = "2027"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ATL": "Atlanta United",
    "CLT": "Charlotte FC",
    "CHI": "Chicago Fire",
    "CIN": "FC Cincinnati",
    "CLB": "Columbus Crew",
    "DC": "D.C. United",
    "MIA": "Inter Miami",
    "MTL": "CF Montréal",
    "NSH": "Nashville SC",
    "NE": "New England Revolution",
    "NYC": "New York City FC",
    "RBNY": "Red Bull New York",
    "ORL": "Orlando City",
    "PHI": "Philadelphia Union",
    "TOR": "Toronto FC",
    "ATX": "Austin FC",
    "COL": "Colorado Rapids",
    "DAL": "FC Dallas",
    "HOU": "Houston Dynamo",
    "LAG": "LA Galaxy",
    "LAFC": "LAFC",
    "MIN": "Minnesota United",
    "POR": "Portland Timbers",
    "RSL": "Real Salt Lake",
    "SD": "San Diego FC",
    "SJ": "San Jose Earthquakes",
    "SEA": "Seattle Sounders",
    "SKC": "Sporting Kansas City",
    "STL": "St. Louis City SC",
    "VAN": "Vancouver Whitecaps",
}
CITY = {
    "ATL": "Mercedes-Benz Stadium, Atlanta",
    "CLT": "Bank of America Stadium, Charlotte",
    "CHI": "Chicago",
    "CIN": "TQL Stadium, Cincinnati",
    "CLB": "ScottsMiracle-Gro Field, Columbus",
    "DC": "Audi Field, Washington, D.C.",
    "MIA": "Nu Stadium, Miami",
    "MTL": "Montreal",
    "NSH": "GEODIS Park, Nashville",
    "NE": "Gillette Stadium, Foxborough",
    "NYC": "New York City",
    "RBNY": "Sports Illustrated Stadium, Harrison",
    "ORL": "Inter&Co Stadium, Orlando",
    "PHI": "Subaru Park, Chester",
    "TOR": "BMO Field, Toronto",
    "ATX": "Q2 Stadium, Austin",
    "COL": "Dick's Sporting Goods Park, Commerce City",
    "DAL": "Toyota Stadium, Frisco",
    "HOU": "Shell Energy Stadium, Houston",
    "LAG": "Dignity Health Sports Park, Carson",
    "LAFC": "BMO Stadium, Los Angeles",
    "MIN": "Allianz Field, Saint Paul",
    "POR": "Providence Park, Portland",
    "RSL": "America First Field, Sandy",
    "SD": "Snapdragon Stadium, San Diego",
    "SJ": "PayPal Park, San Jose",
    "SEA": "Lumen Field, Seattle",
    "SKC": "Kansas City",
    "STL": "Energizer Park, St. Louis",
    "VAN": "BC Place, Vancouver",
}  # home ground (event location); only the city where the ground varies or was not confirmed
COLOUR = {
    "ATL": "❤️🖤",
    "CLT": "💙🖤",
    "CHI": "❤️💙",
    "CIN": "🧡💙",
    "CLB": "💛🖤",
    "DC": "🖤❤️",
    "MIA": "🩷🖤",
    "MTL": "💙🖤",
    "NSH": "💛💙",
    "NE": "💙❤️",
    "NYC": "🩵🧡",
    "RBNY": "🤍❤️",
    "ORL": "💜🤍",
    "PHI": "💙💛",
    "TOR": "❤️🤍",
    "ATX": "💚🖤",
    "COL": "❤️💙",
    "DAL": "❤️💙",
    "HOU": "🧡🖤",
    "LAG": "🤍💙",
    "LAFC": "🖤💛",
    "MIN": "🖤🩵",
    "POR": "💚💛",
    "RSL": "❤️💙",
    "SD": "🩵🤍",
    "SJ": "💙🖤",
    "SEA": "💚💙",
    "SKC": "🩵💙",
    "STL": "❤️💙",
    "VAN": "💙🤍",
}  # home shirts as heart emoji (closest colours)
EAST = ["ATL", "CLT", "CHI", "CIN", "CLB", "DC", "MIA", "MTL", "NSH", "NE", "NYC", "RBNY", "ORL", "PHI", "TOR"]
WEST = ["ATX", "COL", "DAL", "HOU", "LAG", "LAFC", "MIN", "POR", "RSL", "SD", "SJ", "SEA", "SKC", "STL", "VAN"]

# ---------------------------------------------------------------- standings
# code: (pos in its conference, P, W, D, L, GD, Pts)   official MLS conference tables
AS_OF = "the start of the season (first match 19 Feb 2027)"
TABLE = {
    "ATL": (1, 0, 0, 0, 0, 0, 0),
    "MTL": (2, 0, 0, 0, 0, 0, 0),
    "CLT": (3, 0, 0, 0, 0, 0, 0),
    "CHI": (4, 0, 0, 0, 0, 0, 0),
    "CLB": (5, 0, 0, 0, 0, 0, 0),
    "DC": (6, 0, 0, 0, 0, 0, 0),
    "CIN": (7, 0, 0, 0, 0, 0, 0),
    "MIA": (8, 0, 0, 0, 0, 0, 0),
    "NSH": (9, 0, 0, 0, 0, 0, 0),
    "NE": (10, 0, 0, 0, 0, 0, 0),
    "NYC": (11, 0, 0, 0, 0, 0, 0),
    "ORL": (12, 0, 0, 0, 0, 0, 0),
    "PHI": (13, 0, 0, 0, 0, 0, 0),
    "RBNY": (14, 0, 0, 0, 0, 0, 0),
    "TOR": (15, 0, 0, 0, 0, 0, 0),
    "ATX": (1, 0, 0, 0, 0, 0, 0),
    "COL": (2, 0, 0, 0, 0, 0, 0),
    "DAL": (3, 0, 0, 0, 0, 0, 0),
    "HOU": (4, 0, 0, 0, 0, 0, 0),
    "LAG": (5, 0, 0, 0, 0, 0, 0),
    "LAFC": (6, 0, 0, 0, 0, 0, 0),
    "MIN": (7, 0, 0, 0, 0, 0, 0),
    "POR": (8, 0, 0, 0, 0, 0, 0),
    "RSL": (9, 0, 0, 0, 0, 0, 0),
    "SD": (10, 0, 0, 0, 0, 0, 0),
    "SJ": (11, 0, 0, 0, 0, 0, 0),
    "SEA": (12, 0, 0, 0, 0, 0, 0),
    "SKC": (13, 0, 0, 0, 0, 0, 0),
    "STL": (14, 0, 0, 0, 0, 0, 0),
    "VAN": (15, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, "East" / "West" or the playoff round)
# Dates are UTC dates: an evening kick-off in North America is usually the next day in UTC.
# A None kick-off uses the local (US) date. Playoff ties: put the round name in the last field, e.g. "Playoffs R1".
FIX = [
    ("2027-02-20", "01:00", "MIA", "CIN", "East"),
    ("2027-02-20", "18:00", "PHI", "CHI", "East"),
    ("2027-02-20", "20:00", "NSH", "NYC", "East"),
    ("2027-02-20", "22:00", "POR", "SJ", "West"),
    ("2027-02-21", "00:00", "ATL", "TOR", "East"),
    ("2027-02-21", "00:00", "ORL", "NE", "East"),
    ("2027-02-21", "00:00", "VAN", "COL", "West"),
    ("2027-02-21", "01:00", "ATX", "DAL", "West"),
    ("2027-02-21", "01:00", "HOU", "SKC", "West"),
    ("2027-02-21", "03:00", "LAG", "STL", "West"),
    ("2027-02-21", "18:00", "DC", "RBNY", "East"),
    ("2027-02-21", "20:00", "CLT", "MTL", "East"),
    ("2027-02-21", "22:00", "SEA", "RSL", "West"),
    ("2027-02-22", "00:00", "LAFC", "SD", "West"),
    ("2027-02-27", "18:00", "CLB", "PHI", "East"),
    ("2027-02-27", "19:00", "NE", "DC", "East"),
    ("2027-02-27", "19:00", "RBNY", "NSH", "East"),
    ("2027-02-27", "20:00", "CHI", "ORL", "East"),
    ("2027-02-27", "20:00", "CIN", "NYC", "East"),
    ("2027-02-27", "20:00", "TOR", "MTL", "East"),
    ("2027-02-27", "21:00", "COL", "LAG", "West"),
    ("2027-02-27", "21:00", "SKC", "VAN", "West"),
    ("2027-02-27", "21:00", "STL", "ATX", "West"),
    ("2027-02-27", "23:00", "ATL", "MIA", "East"),
    ("2027-02-28", "01:00", "DAL", "POR", "West"),
    ("2027-02-28", "01:00", "SJ", "HOU", "West"),
    ("2027-02-28", "03:00", "SD", "RSL", "West"),
    ("2027-02-28", "20:00", "MIN", "SEA", "West"),
    ("2027-03-04", "00:00", "CLT", "CIN", "East"),
    ("2027-03-04", "00:00", "DC", "CHI", "East"),
    ("2027-03-04", "00:00", "NYC", "MIA", "East"),
    ("2027-03-04", "00:00", "ORL", "TOR", "East"),
    ("2027-03-04", "01:00", "ATX", "COL", "West"),
    ("2027-03-04", "01:00", "DAL", "LAG", "West"),
    ("2027-03-04", "01:00", "HOU", "VAN", "West"),
    ("2027-03-04", "01:00", "NSH", "NE", "East"),
    ("2027-03-04", "03:00", "POR", "STL", "West"),
    ("2027-03-06", "19:00", "NE", "CLT", "East"),
    ("2027-03-06", "20:00", "NYC", "PHI", "East"),
    ("2027-03-06", "20:00", "TOR", "CLB", "East"),
    ("2027-03-06", "21:00", "COL", "RSL", "West"),
    ("2027-03-06", "21:00", "CIN", "ORL", "East"),
    ("2027-03-06", "23:00", "MIA", "NSH", "East"),
    ("2027-03-07", "01:00", "ATX", "SEA", "West"),
    ("2027-03-07", "01:00", "SKC", "MIN", "West"),
    ("2027-03-07", "01:00", "STL", "HOU", "West"),
    ("2027-03-07", "03:00", "LAG", "SJ", "West"),
    ("2027-03-07", "03:00", "LAFC", "VAN", "West"),
    ("2027-03-07", "03:00", "SD", "DAL", "West"),
    ("2027-03-07", "19:00", "RBNY", "ATL", "East"),
    ("2027-03-07", None, "MTL", "DC", "East"),
    ("2027-03-11", "03:00", "SEA", "SD", "West"),
    ("2027-03-13", "18:00", "MIN", "LAFC", "West"),
    ("2027-03-13", "20:00", "CLT", "CHI", "East"),
    ("2027-03-13", "20:00", "HOU", "LAG", "West"),
    ("2027-03-13", "20:00", "ORL", "CLB", "East"),
    ("2027-03-13", "22:00", "PHI", "NE", "East"),
    ("2027-03-14", "00:00", "DC", "CIN", "East"),
    ("2027-03-14", "00:00", "MIA", "RBNY", "East"),
    ("2027-03-14", "00:00", "NYC", "TOR", "East"),
    ("2027-03-14", "00:00", "SEA", "SKC", "West"),
    ("2027-03-14", "01:00", "DAL", "COL", "West"),
    ("2027-03-14", "01:00", "NSH", "ATL", "East"),
    ("2027-03-14", "02:00", "VAN", "SD", "West"),
    ("2027-03-14", "03:00", "POR", "ATX", "West"),
    ("2027-03-14", "03:00", "SJ", "RSL", "West"),
    ("2027-03-17", "23:00", "CLB", "ATL", "East"),
    ("2027-03-17", "23:00", "PHI", "MTL", "East"),
    ("2027-03-18", "02:00", "LAFC", "SKC", "West"),
    ("2027-03-18", "02:00", "SJ", "MIN", "West"),
    ("2027-03-20", "17:00", "TOR", "PHI", "East"),
    ("2027-03-20", "19:00", "CHI", "MIA", "East"),
    ("2027-03-20", "21:00", "STL", "LAFC", "West"),
    ("2027-03-20", "23:00", "ATL", "CLT", "East"),
    ("2027-03-20", "23:00", "CLB", "DC", "East"),
    ("2027-03-20", "23:00", "CIN", "NSH", "East"),
    ("2027-03-20", "23:00", "RBNY", "ORL", "East"),
    ("2027-03-21", "00:00", "COL", "MIN", "West"),
    ("2027-03-21", "00:00", "SKC", "SJ", "West"),
    ("2027-03-21", "01:00", "RSL", "DAL", "West"),
    ("2027-03-21", "02:00", "LAG", "POR", "West"),
    ("2027-03-21", "02:00", "SD", "ATX", "West"),
    ("2027-03-21", "02:00", "VAN", "SEA", "West"),
    ("2027-03-21", "20:00", "NE", "MTL", "East"),
    ("2027-03-27", "19:00", "MIN", "SD", "West"),
    ("2027-03-27", "19:00", "SKC", "LAG", "West"),
    ("2027-03-27", "21:00", "NE", "MIA", "East"),
    ("2027-03-27", "23:00", "CLB", "MTL", "East"),
    ("2027-03-27", "23:00", "NYC", "DC", "East"),
    ("2027-03-27", "23:00", "ORL", "NSH", "East"),
    ("2027-03-27", "23:00", "PHI", "CLT", "East"),
    ("2027-03-27", "23:00", "RBNY", "CIN", "East"),
    ("2027-03-28", "00:00", "ATX", "LAFC", "West"),
    ("2027-03-28", "00:00", "CHI", "ATL", "East"),
    ("2027-03-28", "00:00", "COL", "SEA", "West"),
    ("2027-03-28", "00:00", "DAL", "VAN", "West"),
    ("2027-03-28", "01:00", "RSL", "STL", "West"),
    ("2027-03-28", "03:00", "POR", "HOU", "West"),
    ("2027-03-31", "23:00", "ATL", "NYC", "East"),
    ("2027-04-01", "00:00", "MIA", "DC", "East"),
    ("2027-04-01", "00:00", "NSH", "CLB", "East"),
    ("2027-04-01", "00:00", "STL", "VAN", "West"),
    ("2027-04-03", "19:00", "MTL", "ATL", "East"),
    ("2027-04-03", "21:00", "PHI", "CIN", "East"),
    ("2027-04-03", "23:00", "CLT", "RBNY", "East"),
    ("2027-04-03", "23:00", "DC", "ORL", "East"),
    ("2027-04-03", "23:00", "NYC", "CLB", "East"),
    ("2027-04-03", "23:00", "VAN", "RSL", "West"),
    ("2027-04-04", "00:00", "CHI", "NE", "East"),
    ("2027-04-04", "00:00", "HOU", "ATX", "West"),
    ("2027-04-04", "00:00", "NSH", "TOR", "East"),
    ("2027-04-04", "00:00", "SKC", "STL", "West"),
    ("2027-04-04", "02:00", "LAG", "MIN", "West"),
    ("2027-04-04", "02:00", "LAFC", "DAL", "West"),
    ("2027-04-04", "02:00", "SJ", "COL", "West"),
    ("2027-04-04", "02:00", "SEA", "POR", "West"),
    ("2027-04-07", "23:00", "CIN", "CHI", "East"),
    ("2027-04-07", "23:00", "ORL", "PHI", "East"),
    ("2027-04-07", "23:00", "RBNY", "MTL", "East"),
    ("2027-04-07", "23:00", "TOR", "CLT", "East"),
    ("2027-04-08", "00:00", "ATX", "SJ", "West"),
    ("2027-04-08", "00:00", "MIN", "POR", "West"),
    ("2027-04-08", "01:00", "COL", "HOU", "West"),
    ("2027-04-08", "01:00", "RSL", "LAG", "West"),
    ("2027-04-08", "01:00", "SD", "SKC", "West"),
    ("2027-04-08", "02:00", "SEA", "LAFC", "West"),
    ("2027-04-10", "19:00", "MTL", "NYC", "East"),
    ("2027-04-10", "19:00", "TOR", "RBNY", "East"),
    ("2027-04-10", "21:00", "MIN", "STL", "West"),
    ("2027-04-10", "23:00", "ATL", "ORL", "East"),
    ("2027-04-10", "23:00", "DC", "PHI", "East"),
    ("2027-04-10", "23:00", "CIN", "NE", "East"),
    ("2027-04-10", "23:00", "MIA", "CLT", "East"),
    ("2027-04-11", "00:00", "CHI", "CLB", "East"),
    ("2027-04-11", "00:00", "DAL", "SJ", "West"),
    ("2027-04-11", "00:00", "HOU", "SEA", "West"),
    ("2027-04-11", "01:00", "RSL", "SKC", "West"),
    ("2027-04-11", "02:00", "LAG", "LAFC", "West"),
    ("2027-04-11", "02:00", "VAN", "ATX", "West"),
    ("2027-04-11", None, "SD", "POR", "West"),
    ("2027-04-17", "19:00", "ATL", "CIN", "East"),
    ("2027-04-17", "19:00", "MTL", "CHI", "East"),
    ("2027-04-17", "21:00", "ORL", "MIA", "East"),
    ("2027-04-17", "23:00", "CLT", "NSH", "East"),
    ("2027-04-17", "23:00", "CLB", "RBNY", "East"),
    ("2027-04-17", "23:00", "DC", "TOR", "East"),
    ("2027-04-17", "23:00", "NE", "NYC", "East"),
    ("2027-04-18", "00:00", "ATX", "SKC", "West"),
    ("2027-04-18", "00:00", "SEA", "DAL", "West"),
    ("2027-04-18", "00:00", "STL", "COL", "West"),
    ("2027-04-18", "01:00", "RSL", "MIN", "West"),
    ("2027-04-18", "02:00", "POR", "VAN", "West"),
    ("2027-04-18", "02:00", "SJ", "SD", "West"),
    ("2027-04-19", "01:00", "LAFC", "HOU", "West"),
    ("2027-04-21", "23:00", "MTL", "NSH", "East"),
    ("2027-04-21", "23:00", "CLT", "DC", "East"),
    ("2027-04-21", "23:00", "CLB", "MIA", "East"),
    ("2027-04-21", "23:00", "CIN", "TOR", "East"),
    ("2027-04-21", "23:00", "NE", "ATL", "East"),
    ("2027-04-21", "23:00", "PHI", "RBNY", "East"),
    ("2027-04-22", "00:00", "CHI", "NYC", "East"),
    ("2027-04-22", "00:00", "HOU", "SD", "West"),
    ("2027-04-22", "00:00", "SKC", "DAL", "West"),
    ("2027-04-22", "00:00", "STL", "SJ", "West"),
    ("2027-04-22", "02:00", "LAG", "SEA", "West"),
    ("2027-04-22", "02:00", "LAFC", "RSL", "West"),
    ("2027-04-22", "02:00", "POR", "COL", "West"),
    ("2027-04-22", "02:00", "VAN", "MIN", "West"),
    ("2027-04-24", "19:00", "MTL", "ORL", "East"),
    ("2027-04-24", "19:00", "TOR", "NE", "East"),
    ("2027-04-24", "21:00", "CIN", "CLB", "East"),
    ("2027-04-24", "23:00", "MIA", "PHI", "East"),
    ("2027-04-24", "23:00", "NYC", "CLT", "East"),
    ("2027-04-24", "23:00", "RBNY", "CHI", "East"),
    ("2027-04-25", "00:00", "DAL", "HOU", "West"),
    ("2027-04-25", "00:00", "MIN", "ATX", "West"),
    ("2027-04-25", "00:00", "NSH", "DC", "East"),
    ("2027-04-25", "01:00", "COL", "SKC", "West"),
    ("2027-04-25", "01:00", "RSL", "POR", "West"),
    ("2027-04-25", "02:00", "SD", "STL", "West"),
    ("2027-04-25", "02:00", "SJ", "LAFC", "West"),
    ("2027-04-25", "02:00", "VAN", "LAG", "West"),
    ("2027-05-01", "19:00", "DC", "ATL", "East"),
    ("2027-05-01", "21:00", "CLB", "CLT", "East"),
    ("2027-05-01", "21:00", "SEA", "SJ", "West"),
    ("2027-05-01", "23:00", "ORL", "NYC", "East"),
    ("2027-05-01", "23:00", "PHI", "NSH", "East"),
    ("2027-05-01", "23:00", "RBNY", "NE", "East"),
    ("2027-05-02", "00:00", "ATX", "RSL", "West"),
    ("2027-05-02", "00:00", "CHI", "TOR", "East"),
    ("2027-05-02", "00:00", "DAL", "STL", "West"),
    ("2027-05-02", "00:00", "HOU", "MIN", "West"),
    ("2027-05-02", "00:00", "MIA", "MTL", "East"),
    ("2027-05-02", "00:00", "SKC", "POR", "West"),
    ("2027-05-02", "02:00", "LAFC", "COL", "West"),
    ("2027-05-02", "02:00", "SD", "LAG", "West"),
    ("2027-05-08", "21:00", "ATL", "PHI", "East"),
    ("2027-05-08", "21:00", "MTL", "CIN", "East"),
    ("2027-05-08", "21:00", "CLT", "ORL", "East"),
    ("2027-05-08", "21:00", "NSH", "CHI", "East"),
    ("2027-05-08", "21:00", "NE", "CLB", "East"),
    ("2027-05-08", "21:00", "NYC", "RBNY", "East"),
    ("2027-05-08", "21:00", "TOR", "MIA", "East"),
    ("2027-05-09", "00:00", "COL", "SD", "West"),
    ("2027-05-09", "00:00", "LAG", "ATX", "West"),
    ("2027-05-09", "00:00", "MIN", "DAL", "West"),
    ("2027-05-09", "00:00", "POR", "LAFC", "West"),
    ("2027-05-09", "00:00", "RSL", "HOU", "West"),
    ("2027-05-09", "00:00", "SJ", "VAN", "West"),
    ("2027-05-09", "00:00", "STL", "SEA", "West"),
]
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match
H2H[frozenset({"MIA", "CIN"})] = [("28 Oct 2026", "MIA", 2, 2, "CIN", "MLS"), ("13 May 2026", "CIN", 3, 5, "MIA", "MLS"), ("23 Nov 2025", "CIN", 0, 4, "MIA", "MLS Playoffs"), ("26 Jul 2025", "MIA", 0, 0, "CIN", "MLS"), ("16 Jul 2025", "CIN", 3, 0, "MIA", "MLS")]
H2H[frozenset({"PHI", "CHI"})] = [("14 Oct 2026", "CHI", 1, 3, "PHI", "MLS"), ("21 Mar 2026", "PHI", 1, 2, "CHI", "MLS"), ("01 Nov 2025", "CHI", 0, 3, "PHI", "MLS Playoffs"), ("26 Oct 2025", "PHI", 2, 2, "CHI", "MLS Playoffs, PHI won 4-2 on pens"), ("23 Aug 2025", "PHI", 4, 0, "CHI", "MLS")]
H2H[frozenset({"NSH", "NYC"})] = [("04 Sep 2026", "NYC", 0, 0, "NSH", "MLS"), ("23 May 2026", "NSH", 2, 1, "NYC", "MLS"), ("17 Aug 2025", "NYC", 2, 1, "NSH", "MLS"), ("31 May 2025", "NSH", 2, 2, "NYC", "MLS"), ("06 Oct 2024", "NYC", 3, 1, "NSH", "MLS")]
H2H[frozenset({"POR", "SJ"})] = [("26 Sep 2026", "SJ", 3, 1, "POR", "MLS"), ("23 May 2026", "POR", 1, 3, "SJ", "MLS"), ("13 Jun 2025", "POR", 1, 1, "SJ", "MLS"), ("20 May 2025", "SJ", 1, 0, "POR", "U.S. Open Cup, aet"), ("03 May 2025", "SJ", 4, 1, "POR", "MLS")]
H2H[frozenset({"ATL", "TOR"})] = [("01 Nov 2026", "ATL", 3, 1, "TOR", "MLS"), ("25 Apr 2026", "TOR", 1, 2, "ATL", "MLS"), ("24 Aug 2025", "ATL", 0, 0, "TOR", "MLS"), ("12 Jul 2025", "TOR", 1, 1, "ATL", "MLS"), ("29 Jun 2024", "ATL", 2, 1, "TOR", "MLS")]
H2H[frozenset({"ORL", "NE"})] = [("07 Nov 2026", "ORL", 1, 0, "NE", "MLS"), ("19 Sep 2026", "NE", 4, 2, "ORL", "MLS"), ("29 Apr 2026", "NE", 3, 4, "ORL", "U.S. Open Cup"), ("19 Jul 2025", "NE", 1, 2, "ORL", "MLS"), ("10 May 2025", "ORL", 3, 3, "NE", "MLS")]
H2H[frozenset({"VAN", "COL"})] = [("24 Oct 2026", "COL", 1, 0, "VAN", "MLS"), ("25 Apr 2026", "VAN", 3, 1, "COL", "MLS"), ("12 Jul 2025", "COL", 3, 0, "VAN", "MLS"), ("05 Apr 2025", "VAN", 2, 0, "COL", "MLS"), ("01 Jun 2024", "VAN", 2, 1, "COL", "MLS")]
H2H[frozenset({"ATX", "DAL"})] = [("19 Sep 2026", "DAL", 0, 0, "ATX", "MLS"), ("16 Aug 2026", "ATX", 1, 2, "DAL", "MLS"), ("13 Sep 2025", "DAL", 2, 0, "ATX", "MLS"), ("16 Aug 2025", "ATX", 1, 1, "DAL", "MLS"), ("17 Jul 2024", "DAL", 3, 1, "ATX", "MLS")]
H2H[frozenset({"HOU", "SKC"})] = [("26 Sep 2026", "HOU", 0, 2, "SKC", "MLS"), ("01 Aug 2026", "SKC", 0, 2, "HOU", "MLS"), ("18 Oct 2025", "SKC", 0, 0, "HOU", "MLS"), ("31 May 2025", "HOU", 1, 3, "SKC", "MLS"), ("11 May 2024", "SKC", 1, 2, "HOU", "MLS")]
H2H[frozenset({"LAG", "STL"})] = [("11 Oct 2026", "STL", 6, 2, "LAG", "MLS"), ("22 Jul 2026", "LAG", 1, 3, "STL", "MLS"), ("14 Jun 2025", "STL", 3, 3, "LAG", "MLS"), ("09 Mar 2025", "LAG", 0, 3, "STL", "MLS"), ("01 Sep 2024", "STL", 2, 1, "LAG", "MLS")]
H2H[frozenset({"DC", "RBNY"})] = [("14 Oct 2026", "DC", 2, 1, "RBNY", "MLS"), ("22 Apr 2026", "RBNY", 4, 4, "DC", "MLS"), ("24 May 2025", "DC", 0, 2, "RBNY", "MLS"), ("19 Apr 2025", "RBNY", 1, 2, "DC", "MLS"), ("29 Jun 2024", "RBNY", 2, 2, "DC", "MLS")]
H2H[frozenset({"CLT", "MTL"})] = [("28 Oct 2026", "CLT", 4, 0, "MTL", "MLS"), ("09 Sep 2026", "MTL", 1, 2, "CLT", "MLS"), ("27 Sep 2025", "CLT", 1, 4, "MTL", "MLS"), ("12 Apr 2025", "MTL", 0, 1, "CLT", "MLS"), ("05 Oct 2024", "CLT", 2, 0, "MTL", "MLS")]
H2H[frozenset({"SEA", "RSL"})] = [("19 Nov 2026", "SEA", 1, 1, "RSL", "MLS Playoffs, RSL won 4-2 on pens"), ("23 Sep 2026", "SEA", 2, 0, "RSL", "MLS"), ("28 Feb 2026", "RSL", 2, 1, "SEA", "MLS"), ("11 Oct 2025", "SEA", 1, 0, "RSL", "MLS"), ("01 Mar 2025", "RSL", 2, 0, "SEA", "MLS")]
H2H[frozenset({"LAFC", "SD"})] = [("15 Aug 2026", "LAFC", 0, 1, "SD", "MLS"), ("02 May 2026", "SD", 2, 2, "LAFC", "MLS"), ("31 Aug 2025", "LAFC", 1, 2, "SD", "MLS"), ("29 Mar 2025", "SD", 3, 2, "LAFC", "MLS")]
H2H[frozenset({"CLB", "PHI"})] = [("16 May 2026", "PHI", 1, 1, "CLB", "MLS"), ("25 Apr 2026", "CLB", 2, 0, "PHI", "MLS"), ("29 Jun 2025", "CLB", 1, 0, "PHI", "MLS"), ("10 May 2025", "PHI", 2, 2, "CLB", "MLS"), ("05 Oct 2024", "CLB", 3, 2, "PHI", "MLS")]
H2H[frozenset({"MIN", "SEA"})] = [("26 Sep 2026", "SEA", 3, 1, "MIN", "MLS"), ("22 Mar 2026", "MIN", 0, 0, "SEA", "MLS"), ("08 Nov 2025", "MIN", 3, 3, "SEA", "MLS Playoffs, MIN won 7-6 on pens"), ("03 Nov 2025", "SEA", 4, 2, "MIN", "MLS Playoffs"), ("27 Oct 2025", "MIN", 0, 0, "SEA", "MLS Playoffs, MIN won 3-2 on pens")]

TBC_RAW = ""   # not used: every match is in FIX (None = time TBC)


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


def conf(c):
    return "Eastern Conference" if c in EAST else "Western Conference"


def two_team(h, a, table=None, asof=None, h2h=False):
    lines = table_rows(table or TABLE, [h, a]) + ["", f"{conf(h)} as of {asof or AS_OF}."]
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
        out = report(key, score)
        for c in dict.fromkeys((conf(h), conf(a))):
            out += f"\n\n{c.upper()}\n" + "\n".join(table_rows(snap, [t for t in snap if conf(t) == c]))
        return out + f"\n\nTable after {h} {score} {a}."
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by the league. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - MLS ({md})"


# Playoff placeholders (UTC): (date, time or None, title, codes that can play in it, or None for all).
# Replace with real ties (FIX) once known. The league had not published the playoff dates by 25 Dec 2026.
KNOCKOUT = [
    ("2027-05-29", None, "🇺🇸 MLS Cup final (weekend of 29–31 May, day TBC)", None),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Major League Soccer//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:America/New_York",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "MLS fixtures with conference standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:mls-{SEASON}-{h}-{a}{'' if md in ('East', 'West') else '-po'}@claude", f"DTSTAMP:{STAMP}"]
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
        out += ["BEGIN:VEVENT", f"UID:mls-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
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


write("mls.ics", build_ics(ALL, "MLS (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"MLS · {CLUBS[c]}", team=c))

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
        notes = f'<details class="nxd"><summary>Table{" · head to head" if frozenset({h, a}) in H2H else ""}</summary><pre>{_h.escape(body)}</pre></details>'
    tm = (f"{t:%H:%M}<br><span>{t + timedelta(hours=2):%H:%M}</span>" if t else "TBC")
    cards.append(
        f'<div class="ev" data-t="{h} {a}" data-when="{date} {ko or '99:99'}" data-next="{" ".join(nx_for)}"><div class="t">{tm}</div>'
        f'<div class="b">{tag}<div class="n">{_h.escape(title(f))}</div>'
        f'<div class="v">📍 {_h.escape(CITY[h])}</div>{notes}</div></div>')

pick = "".join(
    f'<label class="ck"><input type="checkbox" value="{c}"><span>{COLOUR[c]} {_h.escape(CLUBS[c])}</span></label>'
    for c in sorted(CLUBS, key=lambda c: CLUBS[c]))
def conf_table(codes):
    rows = "".join(
        f"<tr><td>{TABLE[c][0]}</td><td>{COLOUR[c]} {c}</td>" + "".join(f"<td>{v}</td>" for v in TABLE[c][1:5])
        + f"<td>{TABLE[c][5]:+d}</td><td><b>{TABLE[c][6]}</b></td></tr>"
        for c in sorted(codes, key=lambda c: TABLE[c][0]))
    return ('<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th>'
            f'<th>Pts</th></tr>{rows}</table>\n<p class="sub" style="margin:8px 0 0">As of {AS_OF}. Top eight reach the playoffs.</p></div>')


updated = datetime.now(timezone.utc).astimezone(CET).strftime("%d %b %Y, %H:%M %Z")
SHARE_PAGE = f"https://{SITE}/"
SHARE_TEXT = ("⚽ MLS calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🇺🇸 ", ""))}</div>' for d, ko, t, _w in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MLS {SEASON} calendar</title>
{_share.head("mls")}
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
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><span class="cur">🇺🇸 MLS</span><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇺🇸 MLS {SEASON} calendar</h1>
<p class="sub">All times US Eastern Time (ET) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("mls")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Eastern Conference</h2>
{conf_table(EAST)}
<h2>Western Conference</h2>
{conf_table(WEST)}
<h2>MLS Cup</h2>
<div class="box">{KO_HTML}</div>
<footer>2027 is a short "Sprint Season": 14 matches per club, all inside its own conference, 19 Feb to 8 May. The top eight in each conference reach the playoffs; those matches are added when the league announces them. Finished matches show the before-match table, then the match report and the conference tables · "TBC" means the kick-off time hasn't been set yet.<br>Unofficial fan-made calendar, not affiliated with MLS or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('MLS ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('mls.ics', 'All MLS matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('mls_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('mls_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("mls")}
</body></html>"""
write("index.html", _share.finish(page, "mls"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote mls/mls.ics, {len(CLUBS)} team feeds, index.html")
