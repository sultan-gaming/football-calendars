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
import share as _share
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
AS_OF = "20 Dec 2026, after S04 2-1 BMG"
TABLE = {
    "B04": (1, 14, 10, 1, 3, 16, 31),
    "SCF": (2, 14, 9, 3, 2, 15, 30),
    "BVB": (3, 14, 9, 3, 2, 10, 30),
    "FCB": (4, 14, 8, 5, 1, 21, 29),
    "RBL": (5, 14, 8, 1, 5, 15, 25),
    "FCA": (6, 14, 6, 3, 5, 7, 21),
    "SVE": (7, 14, 6, 2, 6, -1, 20),
    "SGE": (8, 14, 5, 5, 4, -6, 20),
    "TSG": (9, 14, 6, 1, 7, 0, 19),
    "SVW": (10, 14, 5, 4, 5, 0, 19),
    "KOE": (11, 14, 4, 5, 5, 2, 17),
    "M05": (12, 14, 5, 2, 7, -3, 17),
    "VFB": (13, 14, 5, 2, 7, -3, 17),
    "HSV": (14, 14, 5, 2, 7, -15, 17),
    "SCP": (15, 14, 3, 4, 7, -5, 13),
    "S04": (16, 14, 3, 4, 7, -11, 13),
    "FCU": (17, 14, 1, 4, 9, -25, 7),
    "BMG": (18, 14, 1, 3, 10, -17, 6),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2027-02-20", "14:30", "FCB", "FCA", 22),
    ("2027-02-20", "14:30", "VFB", "SCP", 22),
    ("2027-02-21", "18:30", "B04", "M05", 22),
    ("2027-02-20", "17:30", "SGE", "RBL", 22),
    ("2027-02-21", "14:30", "BMG", "KOE", 22),
    ("2027-02-21", "16:30", "HSV", "TSG", 22),
    ("2027-02-20", "14:30", "SVW", "BVB", 22),
    ("2027-02-19", "19:30", "S04", "SCF", 22),
    ("2027-02-20", "14:30", "SVE", "FCU", 22),
    ("2027-02-13", "14:30", "BVB", "VFB", 21),
    ("2027-02-13", "14:30", "RBL", "B04", 21),
    ("2027-02-13", "14:30", "TSG", "SCP", 21),
    ("2027-02-14", "16:30", "SCF", "SGE", 21),
    ("2027-02-14", "14:30", "FCA", "SVW", 21),
    ("2027-02-13", "14:30", "M05", "BMG", 21),
    ("2027-02-13", "14:30", "FCU", "FCB", 21),
    ("2027-02-13", "17:30", "KOE", "HSV", 21),
    ("2027-02-12", "19:30", "SVE", "S04", 21),
    ("2027-02-07", "14:30", "FCB", "SVE", 20),
    ("2027-02-06", "14:30", "VFB", "TSG", 20),
    ("2027-02-06", "14:30", "B04", "FCA", 20),
    ("2027-02-06", "14:30", "SGE", "M05", 20),
    ("2027-02-06", "14:30", "BMG", "SCF", 20),
    ("2027-02-06", "17:30", "HSV", "RBL", 20),
    ("2027-02-05", "19:30", "SVW", "KOE", 20),
    ("2027-02-06", "14:30", "S04", "FCU", 20),
    ("2027-02-07", "16:30", "SCP", "BVB", 20),
    ("2027-01-30", "17:30", "FCB", "S04", 19),
    ("2027-01-31", "16:30", "BVB", "TSG", 19),
    ("2027-01-30", "14:30", "RBL", "SVW", 19),
    ("2027-01-30", "14:30", "SCF", "SCP", 19),
    ("2027-01-29", "19:30", "FCA", "SGE", 19),
    ("2027-01-30", "14:30", "M05", "HSV", 19),
    ("2027-01-31", "14:30", "FCU", "B04", 19),
    ("2027-01-31", "18:30", "KOE", "VFB", 19),
    ("2027-01-30", "14:30", "SVE", "BMG", 19),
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
    ("2027-05-22", "13:30", "SVE", "SVW", 34),
    ("2027-05-22", "13:30", "S04", "B04", 34),
    ("2027-05-22", "13:30", "KOE", "SCP", 34),
    ("2027-05-22", "13:30", "FCU", "BMG", 34),
    ("2027-05-22", "13:30", "M05", "VFB", 34),
    ("2027-05-22", "13:30", "FCA", "HSV", 34),
    ("2027-05-22", "13:30", "SCF", "BVB", 34),
    ("2027-05-22", "13:30", "RBL", "TSG", 34),
    ("2027-05-22", "13:30", "FCB", "SGE", 34),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-13', 'M05', 'SCF')] = ('13 Dec 2026, before M05 vs SCF', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 12, 7, 5, 0, 21, 26), 'B04': (3, 12, 8, 1, 3, 10, 25), 'SCF': (4, 12, 7, 3, 2, 11, 24), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 12, 5, 4, 3, 5, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 12, 5, 1, 6, 0, 16), 'HSV': (13, 13, 5, 1, 7, -15, 16), 'SCP': (14, 13, 3, 4, 6, -4, 13), 'TSG': (15, 12, 4, 1, 7, -6, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-13', 'M05', 'SCF')] = ('1-4', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'SCF': (2, 13, 8, 3, 2, 14, 27), 'FCB': (3, 12, 7, 5, 0, 21, 26), 'B04': (4, 12, 8, 1, 3, 10, 25), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 12, 5, 4, 3, 5, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'HSV': (13, 13, 5, 1, 7, -15, 16), 'SCP': (14, 13, 3, 4, 6, -4, 13), 'TSG': (15, 12, 4, 1, 7, -6, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-13', 'M05', 'SCF')] = {'ht': '1-2', 'goals': [(1, 'M05', 'Ransford-Yeboah Königsdörffer', 'Stefan Posch'), (8, 'SCF', 'Igor Matanovic', 'Niklas Beste'), (35, 'SCF', 'Igor Matanovic', 'Lukas Kübler'), (79, 'SCF', 'Niklas Beste', ''), (86, 'SCF', 'Yuito Suzuki', 'Vincenzo Grifo')], 'cards': [(37, 'SCF', 'Philipp Lienhart', 'Yellow'), (39, 'M05', 'Nadiem Amiri', 'Yellow'), (42, 'M05', 'Silvan Widmer', 'Yellow'), (48, 'M05', 'Fabio Gruber', 'Yellow'), (77, 'M05', 'Anthony Caci', 'Yellow')], 'subs': [(60, 'M05', 'Sheraldo Becker', 'Ransford-Yeboah Königsdörffer'), (72, 'SCF', 'Keisuke Goto', 'Igor Matanovic'), (72, 'M05', 'Phillipp Mwene', 'Silvan Widmer'), (72, 'M05', 'Paul Nebel', 'Danny da Costa'), (81, 'M05', 'Lee Jae-Sung', 'Kaishu Sano'), (81, 'M05', 'Benedict Hollerbach', 'Phillip Tietz'), (81, 'SCF', 'Vincenzo Grifo', 'Lucas Höler'), (82, 'SCF', 'Max Rosenfelder', 'Lukas Kübler'), ('90+1', 'SCF', 'Rihito Yamamoto', 'Yuito Suzuki'), ('90+1', 'SCF', 'Cyriaque Irié', 'Niklas Beste')], 'stats': {'Possession %': (45, 55), 'Shots': (11, 13), 'On target': (6, 9), 'Corners': (6, 3), 'Fouls': (15, 3), 'Saves': (5, 5)}}
BEFORE[('2026-12-13', 'TSG', 'FCB')] = ('13 Dec 2026, before TSG vs FCB', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'SCF': (2, 13, 8, 3, 2, 14, 27), 'FCB': (3, 12, 7, 5, 0, 21, 26), 'B04': (4, 12, 8, 1, 3, 10, 25), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 12, 5, 4, 3, 5, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'HSV': (13, 13, 5, 1, 7, -15, 16), 'SCP': (14, 13, 3, 4, 6, -4, 13), 'TSG': (15, 12, 4, 1, 7, -6, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-13', 'TSG', 'FCB')] = ('3-1', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'SCF': (2, 13, 8, 3, 2, 14, 27), 'FCB': (3, 13, 7, 5, 1, 19, 26), 'B04': (4, 12, 8, 1, 3, 10, 25), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 12, 5, 4, 3, 5, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-13', 'TSG', 'FCB')] = {'ht': '1-1', 'goals': [(19, 'TSG', 'Adam Hlozek (pen)', ''), (29, 'FCB', 'Nathaniel Brown', 'Lennart Karl'), (65, 'TSG', 'Adam Hlozek', 'Wouter Burger'), (85, 'TSG', 'Fisnik Asllani', 'Tim Lemperle')], 'cards': [(55, 'TSG', 'Leon Avdullahu', 'Yellow'), (81, 'TSG', 'Tim Lemperle', 'Yellow'), ('90+3', 'TSG', 'Wouter Burger', 'Yellow')], 'subs': [(45, 'TSG', 'Wouter Burger', 'Alexander Prass'), (45, 'FCB', 'Alphonso Davies', 'Noah Codjo-Evora'), (64, 'TSG', 'Patrick Wimmer', 'Bambasé Conté'), (70, 'FCB', 'Sacha Boey', 'Josip Stanisic'), (71, 'FCB', 'Serge Gnabry', 'Hiroki Ito'), (78, 'TSG', 'Tim Lemperle', 'Adam Hlozek'), (84, 'FCB', 'Tim Binder', 'Lennart Karl'), (88, 'TSG', 'Natnael Abraha', 'Fisnik Asllani'), (88, 'TSG', 'Andrej Kramaric', 'Adam Daghim')], 'stats': {'Possession %': (38, 62), 'Shots': (19, 8), 'On target': (9, 2), 'Corners': (4, 3), 'Fouls': (9, 7), 'Saves': (1, 5)}, 'attendance': '30,150'}
BEFORE[('2026-12-13', 'SVW', 'B04')] = ('13 Dec 2026, before SVW vs B04', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'SCF': (2, 13, 8, 3, 2, 14, 27), 'FCB': (3, 13, 7, 5, 1, 19, 26), 'B04': (4, 12, 8, 1, 3, 10, 25), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 12, 5, 4, 3, 5, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-13', 'SVW', 'B04')] = ('0-3', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'B04': (2, 13, 9, 1, 3, 13, 28), 'SCF': (3, 13, 8, 3, 2, 14, 27), 'FCB': (4, 13, 7, 5, 1, 19, 26), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 13, 5, 4, 4, 2, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-13', 'SVW', 'B04')] = {'cards': [(24, 'B04', 'Aleix García', 'Yellow'), (44, 'SVW', 'Marco Friedl', 'Yellow'), (74, 'SVW', 'Marco Friedl', 'Red'), (78, 'SVW', 'Senne Lynen', 'Yellow'), (78, 'B04', 'Jarell Quansah', 'Yellow')], 'subs': [(31, 'SVW', 'Senne Lynen', 'Youri Regeer'), (60, 'SVW', 'Cedric Itten', 'Arthur'), (66, 'B04', 'Nathan Tella', 'Moussa Diaby'), (82, 'SVW', 'Oskar Wójcik', 'Chuki'), (82, 'SVW', 'Justin Njinmah', 'Marco Grüll'), (84, 'B04', 'Malik Tillman', 'Ibrahim Maza'), (84, 'B04', 'Guela Doué', 'Jarell Quansah'), (89, 'B04', 'Montrell Culbreath', 'Afonso Moreira')], 'stats': {'Possession %': (39, 61), 'Shots': (10, 18), 'On target': (3, 5), 'Corners': (3, 6), 'Fouls': (9, 8), 'Saves': (2, 3)}, 'attendance': '40,157'}
BEFORE[('2026-12-18', 'FCB', 'SVW')] = ('18 Dec 2026, before FCB vs SVW', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'B04': (2, 13, 9, 1, 3, 13, 28), 'SCF': (3, 13, 8, 3, 2, 14, 27), 'FCB': (4, 13, 7, 5, 1, 19, 26), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 13, 5, 4, 4, 2, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-18', 'FCB', 'SVW')] = ('2-0', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 14, 5, 4, 5, 0, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-18', 'FCB', 'SVW')] = {'ht': '1-0', 'goals': [(13, 'FCB', 'Luis Díaz', 'Alphonso Davies'), (66, 'FCB', 'Dayot Upamecano', 'Tom Bischof')], 'subs': [(68, 'SVW', 'Paul Bright Max Erevbenagie', 'Justin Njinmah'), (75, 'FCB', 'Noah Codjo-Evora', 'Serge Gnabry'), (81, 'FCB', 'Bara Sapoko Ndiaye', 'Lennart Karl'), (85, 'FCB', 'Hiroki Ito', 'Alphonso Davies'), (86, 'SVW', 'Chuki', 'Eren Dinkci'), (86, 'SVW', 'Felix Agu', 'Arthur')], 'stats': {'Possession %': (64, 36), 'Shots': (19, 7), 'On target': (9, 4), 'Corners': (8, 1), 'Fouls': (3, 4), 'Saves': (4, 7)}}
BEFORE[('2026-12-19', 'SVE', 'HSV')] = ('19 Dec 2026, before SVE vs HSV', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SGE': (6, 13, 5, 5, 3, -3, 20), 'SVW': (7, 14, 5, 4, 5, 0, 19), 'SVE': (8, 13, 6, 1, 6, -1, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'KOE': (11, 13, 4, 4, 5, 2, 16), 'M05': (12, 13, 5, 1, 7, -3, 16), 'TSG': (13, 13, 5, 1, 7, -4, 16), 'HSV': (14, 13, 5, 1, 7, -15, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-19', 'SVE', 'HSV')] = ('1-1', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SVE': (6, 14, 6, 2, 6, -1, 20), 'SGE': (7, 13, 5, 5, 3, -3, 20), 'SVW': (8, 14, 5, 4, 5, 0, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'HSV': (11, 14, 5, 2, 7, -15, 17), 'KOE': (12, 13, 4, 4, 5, 2, 16), 'M05': (13, 13, 5, 1, 7, -3, 16), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-19', 'SVE', 'HSV')] = {'ht': '0-0', 'goals': [(49, 'HSV', 'Albert Grønbaek', 'Zakaria El Ouahdi'), (52, 'SVE', 'Francis-Ikechukwu Onyeka', '')], 'cards': [(40, 'HSV', 'Alexander Røssing-Lelesiit', 'Yellow'), (58, 'HSV', 'David Møller Wolfe', 'Yellow'), (72, 'SVE', 'Maximilian Rohr', 'Yellow'), (87, 'HSV', 'Mario Vuskovic', 'Yellow'), ('90+2', 'HSV', 'Otto Stange', 'Yellow'), ('90+4', 'HSV', 'Zakaria El Ouahdi', 'Yellow'), ('90+5', 'SVE', 'Tim Boss', 'Yellow')], 'subs': [(64, 'SVE', 'Maurice Krattenmacher', 'Tom Zimmerschied'), (64, 'SVE', 'David Mokwa', 'Noel Futkeu'), (65, 'HSV', 'Terem Moffi', 'Patson Daka'), (65, 'HSV', 'Otto Stange', 'Martin Adeline'), (65, 'HSV', 'Fabio Vieira', 'Alexander Røssing-Lelesiit'), (74, 'HSV', 'Albert Sambi Lokonga', 'Albert Grønbaek'), (74, 'SVE', 'Raif Adam', 'Lasse Günther'), (88, 'HSV', 'Yussuf Poulsen', 'Mario Vuskovic'), (88, 'SVE', 'Noah Darvich', 'Lukas Petkov'), (88, 'SVE', 'Luca Schnellbacher', 'Francis-Ikechukwu Onyeka')], 'stats': {'Possession %': (63, 37), 'Shots': (19, 5), 'On target': (7, 3), 'Corners': (7, 5), 'Fouls': (7, 17), 'Saves': (2, 5)}}
BEFORE[('2026-12-19', 'M05', 'KOE')] = ('19 Dec 2026, before M05 vs KOE', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SVE': (6, 14, 6, 2, 6, -1, 20), 'SGE': (7, 13, 5, 5, 3, -3, 20), 'SVW': (8, 14, 5, 4, 5, 0, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'VFB': (10, 13, 5, 2, 6, -2, 17), 'HSV': (11, 14, 5, 2, 7, -15, 17), 'KOE': (12, 13, 4, 4, 5, 2, 16), 'M05': (13, 13, 5, 1, 7, -3, 16), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-19', 'M05', 'KOE')] = ('2-2', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SVE': (6, 14, 6, 2, 6, -1, 20), 'SGE': (7, 13, 5, 5, 3, -3, 20), 'SVW': (8, 14, 5, 4, 5, 0, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-19', 'M05', 'KOE')] = {'ht': '2-1', 'goals': [(4, 'M05', 'Phillip Tietz', 'Phillipp Mwene'), (11, 'M05', 'Stefan Posch', 'Eric Martel'), (21, 'KOE', 'Said El Mala', 'Jahmai Simpson-Pusey'), (65, 'KOE', 'Sebastian Sebulonsen', 'Linton Maina')], 'cards': [(37, 'M05', 'Fabio Gruber', 'Yellow'), (68, 'KOE', 'Sebastian Sebulonsen', 'Yellow'), (80, 'KOE', 'Jan Thielmann', 'Yellow')], 'subs': [(26, 'M05', 'Rael-Tshimbela Nakuzola', 'Silvan Widmer'), (59, 'KOE', 'Jan Thielmann', 'Tom Krauss'), (59, 'KOE', 'Linton Maina', 'Ragnar Ache'), (71, 'M05', 'Paul Nebel', 'Lee Jae-Sung'), (71, 'M05', 'Ransford-Yeboah Königsdörffer', 'Sheraldo Becker'), (78, 'KOE', 'Marius Bulter', 'Mikey Moore'), (84, 'KOE', 'Malek El Mala', 'Jan Thielmann'), (84, 'KOE', 'Gideon Mensah', 'Borna Sosa'), ('90+2', 'M05', 'Benedict Hollerbach', 'Phillip Tietz')], 'stats': {'Possession %': (49, 51), 'Shots': (19, 10), 'On target': (6, 4), 'Corners': (10, 4), 'Fouls': (11, 7), 'Saves': (2, 3)}}
BEFORE[('2026-12-19', 'FCA', 'SCP')] = ('19 Dec 2026, before FCA vs SCP', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'SVE': (6, 14, 6, 2, 6, -1, 20), 'SGE': (7, 13, 5, 5, 3, -3, 20), 'SVW': (8, 14, 5, 4, 5, 0, 19), 'FCA': (9, 13, 5, 3, 5, 6, 18), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 13, 3, 4, 6, -4, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-19', 'FCA', 'SCP')] = ('3-2', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 13, 5, 5, 3, -3, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-19', 'FCA', 'SCP')] = {'ht': '0-1', 'goals': [(20, 'SCP', 'Steffen Tigges', ''), (62, 'FCA', 'Michael Gregoritsch', 'Alexis Claude-Maurice'), (71, 'FCA', 'Jano Ter Horst (own goal)', ''), (75, 'FCA', 'Alexis Claude-Maurice', ''), (82, 'SCP', 'Marvin Pieringer', 'Rayan Philippe')], 'cards': [(51, 'SCP', 'Stefano Marino', 'Yellow'), (52, 'FCA', 'Han-Noah Massengo', 'Yellow'), (85, 'FCA', 'Hennes Behrens', 'Yellow'), (85, 'SCP', 'Stefano Marino', 'Red')], 'subs': [(40, 'SCP', 'Marvin Pieringer', 'Steffen Tigges'), (61, 'FCA', 'Robin Fellhauer', 'Han-Noah Massengo'), (62, 'SCP', 'Oliver Batista Meier', 'Deniz Zeitler'), (62, 'SCP', 'Gabriel Vidovic', 'Stefano Marino'), (78, 'FCA', 'Mert Kömür', 'Alexis Claude-Maurice'), (78, 'FCA', 'Seol Young-Woo', 'Marius Wolf'), (78, 'SCP', 'Rayan Philippe', 'Tom Baack'), (78, 'SCP', 'Laurin Ulrich', 'Jonah Sticker'), (86, 'FCA', 'Jeffrey Gouweleeuw', 'Yannik Keitel'), (86, 'FCA', 'Rodrigo Ribeiro', 'Michael Gregoritsch')], 'stats': {'Possession %': (48, 52), 'Shots': (17, 9), 'On target': (6, 7), 'Corners': (6, 0), 'Fouls': (4, 13), 'Saves': (5, 6)}}
BEFORE[('2026-12-19', 'B04', 'SGE')] = ('19 Dec 2026, before B04 vs SGE', {'BVB': (1, 13, 9, 3, 1, 12, 30), 'FCB': (2, 14, 8, 5, 1, 21, 29), 'B04': (3, 13, 9, 1, 3, 13, 28), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 13, 5, 5, 3, -3, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-19', 'B04', 'SGE')] = ('4-1', {'B04': (1, 14, 10, 1, 3, 16, 31), 'BVB': (2, 13, 9, 3, 1, 12, 30), 'FCB': (3, 14, 8, 5, 1, 21, 29), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-19', 'B04', 'SGE')] = {'ht': '1-0', 'goals': [(11, 'B04', 'Afonso Moreira', 'Moussa Diaby'), (83, 'B04', 'Patrik Schick (pen)', ''), (88, 'B04', 'Afonso Moreira', 'Malik Tillman'), (90, 'SGE', 'Malik Pimpong', 'Can Uzun'), ('90+2', 'B04', 'Nathan Tella', 'Ibrahim Maza')], 'cards': [('45+2', 'B04', 'Ezequiel Fernández', 'Yellow'), (56, 'SGE', 'Ritsu Doan', 'Yellow'), (63, 'SGE', 'Elias Baum', 'Red'), (81, 'SGE', 'Raphael Onyedika', 'Yellow')], 'subs': [(71, 'SGE', 'Keita Kosugi', 'Ritsu Doan'), (71, 'B04', 'Malik Tillman', 'Moussa Diaby'), (74, 'SGE', 'Ayoube Amaimouni', 'Farès Chaïbi'), (84, 'SGE', 'Younes Ebnoutalib', 'Jonathan Burkardt'), (84, 'SGE', 'Malik Pimpong', 'Noël Aséko'), (84, 'B04', 'Christian Kofane', 'Patrik Schick'), (89, 'B04', 'Nathan Tella', 'Afonso Moreira'), (89, 'B04', 'Guela Doué', 'Miguel Gutiérrez')], 'stats': {'Possession %': (50, 50), 'Shots': (15, 16), 'On target': (7, 3), 'Corners': (7, 5), 'Fouls': (5, 10), 'Saves': (2, 3)}}
BEFORE[('2026-12-19', 'RBL', 'BVB')] = ('19 Dec 2026, before RBL vs BVB', {'B04': (1, 14, 10, 1, 3, 16, 31), 'BVB': (2, 13, 9, 3, 1, 12, 30), 'FCB': (3, 14, 8, 5, 1, 21, 29), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 13, 7, 1, 5, 13, 22), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-19', 'RBL', 'BVB')] = ('2-0', {'B04': (1, 14, 10, 1, 3, 16, 31), 'BVB': (2, 14, 9, 3, 2, 10, 30), 'FCB': (3, 14, 8, 5, 1, 21, 29), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-19', 'RBL', 'BVB')] = {'ht': '1-0', 'goals': [(10, 'RBL', 'Christopher Nkunku', 'Antonio Nusa'), (81, 'RBL', 'Christopher Nkunku', 'Christoph Baumgartner')], 'cards': [(36, 'BVB', 'Waldemar Anton', 'Red'), (43, 'RBL', 'Ezechiel Banzuzi', 'Yellow'), (65, 'BVB', 'Julian Ryerson', 'Yellow'), (67, 'RBL', 'David Raum', 'Yellow'), (79, 'BVB', 'Julian Ryerson', 'Red')], 'subs': [(62, 'BVB', 'Mathis Albert', 'Serhou Guirassy'), (72, 'RBL', 'Rocco Reitz', 'Ezechiel Banzuzi'), (75, 'BVB', 'Konstantinos Karetsas', 'Carney Chukwuemeka'), (84, 'BVB', 'Jan-Luca Riedl', 'Fábio Silva'), (84, 'BVB', 'Daniel Svensson', 'Maximilian Beier'), (84, 'RBL', 'Tidiam Gomis', 'Antonio Nusa'), (85, 'RBL', 'Maxime Estève', 'Castello Lukeba'), (85, 'RBL', 'Rômulo', 'Christopher Nkunku')], 'stats': {'Possession %': (65, 35), 'Shots': (25, 7), 'On target': (8, 0), 'Corners': (7, 3), 'Fouls': (10, 13), 'Saves': (0, 6)}, 'attendance': '47,800'}
BEFORE[('2026-12-20', 'SCF', 'VFB')] = ('20 Dec 2026, before SCF vs VFB', {'B04': (1, 14, 10, 1, 3, 16, 31), 'BVB': (2, 14, 9, 3, 2, 10, 30), 'FCB': (3, 14, 8, 5, 1, 21, 29), 'SCF': (4, 13, 8, 3, 2, 14, 27), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'VFB': (11, 13, 5, 2, 6, -2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-20', 'SCF', 'VFB')] = ('2-1', {'B04': (1, 14, 10, 1, 3, 16, 31), 'SCF': (2, 14, 9, 3, 2, 15, 30), 'BVB': (3, 14, 9, 3, 2, 10, 30), 'FCB': (4, 14, 8, 5, 1, 21, 29), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'M05': (11, 14, 5, 2, 7, -3, 17), 'VFB': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-20', 'SCF', 'VFB')] = {'ht': '1-0', 'goals': [(16, 'SCF', 'Yuito Suzuki', 'Lukas Kübler'), (48, 'VFB', 'Maximilian Mittelstädt', 'Chris Führich'), ('90+4', 'SCF', 'Keisuke Goto', 'Yannick Engelhardt')], 'cards': [(36, 'VFB', 'Angelo Stiller', 'Yellow'), (89, 'VFB', 'Angelo Stiller', 'Red')], 'subs': [(65, 'SCF', 'Igor Matanovic', 'Lucas Höler'), (65, 'SCF', 'Max Rosenfelder', 'Niklas Beste'), (70, 'VFB', 'Deniz Undav', 'Ermedin Demirovic'), (70, 'VFB', 'Dan-Axel Zagadou', 'Luca Jaquez'), (70, 'VFB', 'Dzenan Pejcinovic', 'Tiago Tomás'), (80, 'SCF', 'Christian Günter', 'Lukas Kübler'), (86, 'SCF', 'Cyriaque Irié', 'Vincenzo Grifo'), (87, 'SCF', 'Keisuke Goto', 'Yuito Suzuki'), ('90+2', 'VFB', 'Grischa Prömel', 'Bilal El Khannouss'), ('90+2', 'VFB', 'Jamie Leweling', 'Chris Führich')], 'stats': {'Possession %': (48, 52), 'Shots': (20, 14), 'On target': (8, 5), 'Corners': (5, 9), 'Fouls': (6, 5), 'Saves': (4, 6)}, 'attendance': '34,700'}
BEFORE[('2026-12-20', 'FCU', 'TSG')] = ('20 Dec 2026, before FCU vs TSG', {'B04': (1, 14, 10, 1, 3, 16, 31), 'SCF': (2, 14, 9, 3, 2, 15, 30), 'BVB': (3, 14, 9, 3, 2, 10, 30), 'FCB': (4, 14, 8, 5, 1, 21, 29), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'SVW': (9, 14, 5, 4, 5, 0, 19), 'KOE': (10, 14, 4, 5, 5, 2, 17), 'M05': (11, 14, 5, 2, 7, -3, 17), 'VFB': (12, 14, 5, 2, 7, -3, 17), 'HSV': (13, 14, 5, 2, 7, -15, 17), 'TSG': (14, 13, 5, 1, 7, -4, 16), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 13, 1, 4, 8, -21, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-20', 'FCU', 'TSG')] = ('1-5', {'B04': (1, 14, 10, 1, 3, 16, 31), 'SCF': (2, 14, 9, 3, 2, 15, 30), 'BVB': (3, 14, 9, 3, 2, 10, 30), 'FCB': (4, 14, 8, 5, 1, 21, 29), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'TSG': (9, 14, 6, 1, 7, 0, 19), 'SVW': (10, 14, 5, 4, 5, 0, 19), 'KOE': (11, 14, 4, 5, 5, 2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'VFB': (13, 14, 5, 2, 7, -3, 17), 'HSV': (14, 14, 5, 2, 7, -15, 17), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 14, 1, 4, 9, -25, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
DETAILS[('2026-12-20', 'FCU', 'TSG')] = {'ht': '0-3', 'goals': [(6, 'TSG', 'Adam Daghim', ''), (14, 'TSG', 'Adam Hlozek', ''), (43, 'TSG', 'Adam Daghim', 'Fisnik Asllani'), (64, 'TSG', 'Vladimír Coufal', ''), (79, 'FCU', 'Leopold Querfeld', 'Livan Burcu'), (90, 'TSG', 'Valentin Lässig', 'Andrej Kramaric')], 'cards': [(47, 'TSG', 'Bambasé Conté', 'Yellow'), (52, 'FCU', 'Zeno Van Den Bosch', 'Yellow'), (63, 'FCU', 'András Schäfer', 'Yellow'), (69, 'FCU', 'Christopher Trimmel', 'Yellow'), (74, 'TSG', 'Koki Machida', 'Yellow')], 'subs': [(45, 'FCU', 'Oliver Burke', 'Emmanuel Latte Lath'), (45, 'FCU', 'Livan Burcu', 'Marvin Friedrich'), (45, 'FCU', 'András Schäfer', 'Aljoscha Kemlein'), (71, 'TSG', 'Tim Lemperle', 'Adam Hlozek'), (72, 'TSG', 'Andrej Kramaric', 'Fisnik Asllani'), (72, 'TSG', 'Natnael Abraha', 'Bambasé Conté'), (72, 'FCU', 'Janik Haberer', 'Christopher Trimmel'), (78, 'TSG', 'Valentin Lässig', 'Patrick Wimmer'), (79, 'FCU', 'Tim Skarke', 'Jeong Woo-Yeong'), (87, 'TSG', 'Alexander Prass', 'Vladimír Coufal')], 'stats': {'Possession %': (37, 63), 'Shots': (13, 19), 'On target': (4, 11), 'Corners': (5, 4), 'Fouls': (17, 6), 'Saves': (6, 2)}}
BEFORE[('2026-12-20', 'S04', 'BMG')] = ('20 Dec 2026, before S04 vs BMG', {'B04': (1, 14, 10, 1, 3, 16, 31), 'SCF': (2, 14, 9, 3, 2, 15, 30), 'BVB': (3, 14, 9, 3, 2, 10, 30), 'FCB': (4, 14, 8, 5, 1, 21, 29), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'TSG': (9, 14, 6, 1, 7, 0, 19), 'SVW': (10, 14, 5, 4, 5, 0, 19), 'KOE': (11, 14, 4, 5, 5, 2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'VFB': (13, 14, 5, 2, 7, -3, 17), 'HSV': (14, 14, 5, 2, 7, -15, 17), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 13, 2, 4, 7, -12, 10), 'FCU': (17, 14, 1, 4, 9, -25, 7), 'BMG': (18, 13, 1, 3, 9, -16, 6)})
RESULTS[('2026-12-20', 'S04', 'BMG')] = ('2-1', {'B04': (1, 14, 10, 1, 3, 16, 31), 'SCF': (2, 14, 9, 3, 2, 15, 30), 'BVB': (3, 14, 9, 3, 2, 10, 30), 'FCB': (4, 14, 8, 5, 1, 21, 29), 'RBL': (5, 14, 8, 1, 5, 15, 25), 'FCA': (6, 14, 6, 3, 5, 7, 21), 'SVE': (7, 14, 6, 2, 6, -1, 20), 'SGE': (8, 14, 5, 5, 4, -6, 20), 'TSG': (9, 14, 6, 1, 7, 0, 19), 'SVW': (10, 14, 5, 4, 5, 0, 19), 'KOE': (11, 14, 4, 5, 5, 2, 17), 'M05': (12, 14, 5, 2, 7, -3, 17), 'VFB': (13, 14, 5, 2, 7, -3, 17), 'HSV': (14, 14, 5, 2, 7, -15, 17), 'SCP': (15, 14, 3, 4, 7, -5, 13), 'S04': (16, 14, 3, 4, 7, -11, 13), 'FCU': (17, 14, 1, 4, 9, -25, 7), 'BMG': (18, 14, 1, 3, 10, -17, 6)})
DETAILS[('2026-12-20', 'S04', 'BMG')] = {'ht': '1-0', 'goals': [(30, 'S04', 'Hwang Hee-Chan', ''), (50, 'BMG', 'Tim Kleindienst', 'Robin Hack'), ('90+4', 'S04', 'Mert Can Ayhan', 'Adil Aouchiche')], 'cards': [(17, 'BMG', 'Florian Neuhaus', 'Yellow'), (33, 'S04', 'Adrian Gantenbein', 'Yellow'), (56, 'BMG', 'Zento Uno', 'Yellow'), ('90+2', 'S04', 'Mert Can Ayhan', 'Yellow')], 'subs': [(45, 'BMG', 'Jan Leszczynski', 'Kou Itakura'), (45, 'BMG', 'Robin Hack', 'Franck Honorat'), (45, 'BMG', 'Hugo Bolin', 'Florian Neuhaus'), (70, 'S04', 'Janik Bachmann', 'Satoshi Tanaka'), (70, 'S04', 'Junior Adamu', 'Moussa Sylla'), (70, 'S04', 'Timo Becker', 'Dejan Ljubicic'), (76, 'S04', 'Luca Vozar', 'Adrian Gantenbein'), (81, 'BMG', 'Isac Lidberg', 'Tim Kleindienst'), (82, 'S04', 'Adil Aouchiche', 'Hwang Hee-Chan'), ('90+3', 'BMG', 'David Herold', 'Jens Castrop')], 'stats': {'Possession %': (44, 56), 'Shots': (12, 22), 'On target': (4, 6), 'Corners': (6, 8), 'Fouls': (11, 13), 'Saves': (5, 2)}, 'attendance': '62,271'}
H2H[frozenset({'BMG', 'FCB'})] = [('06 Mar 2026', 'FCB', 4, 1, 'BMG', 'German Bundesliga'), ('25 Oct 2025', 'BMG', 0, 3, 'FCB', 'German Bundesliga'), ('10 May 2025', 'FCB', 2, 0, 'BMG', 'German Bundesliga'), ('11 Jan 2025', 'BMG', 0, 1, 'FCB', 'German Bundesliga'), ('03 Feb 2024', 'FCB', 3, 1, 'BMG', 'German Bundesliga')]
H2H[frozenset({'BVB', 'M05'})] = [('13 Feb 2026', 'BVB', 4, 0, 'M05', 'German Bundesliga'), ('27 Sep 2025', 'M05', 0, 2, 'BVB', 'German Bundesliga'), ('30 Mar 2025', 'BVB', 3, 1, 'M05', 'German Bundesliga'), ('09 Nov 2024', 'M05', 3, 1, 'BVB', 'German Bundesliga'), ('11 May 2024', 'M05', 3, 0, 'BVB', 'German Bundesliga')]
H2H[frozenset({'HSV', 'B04'})] = [('16 May 2026', 'B04', 1, 1, 'HSV', 'German Bundesliga'), ('04 Mar 2026', 'HSV', 0, 1, 'B04', 'German Bundesliga')]
H2H[frozenset({'KOE', 'SCF'})] = [('25 Jan 2026', 'SCF', 2, 1, 'KOE', 'German Bundesliga'), ('31 Aug 2025', 'KOE', 4, 1, 'SCF', 'German Bundesliga'), ('04 May 2024', 'KOE', 0, 0, 'SCF', 'German Bundesliga'), ('17 Dec 2023', 'SCF', 2, 0, 'KOE', 'German Bundesliga'), ('29 Apr 2023', 'KOE', 0, 1, 'SCF', 'German Bundesliga')]
H2H[frozenset({'SCP', 'RBL'})] = [('06 Jun 2020', 'RBL', 1, 1, 'SCP', 'German Bundesliga'), ('30 Nov 2019', 'SCP', 2, 3, 'RBL', 'German Bundesliga')]
H2H[frozenset({'SGE', 'S04'})] = [('20 May 2023', 'S04', 2, 2, 'SGE', 'German Bundesliga'), ('21 Jan 2023', 'SGE', 3, 0, 'S04', 'German Bundesliga'), ('15 May 2021', 'S04', 4, 3, 'SGE', 'German Bundesliga'), ('17 Jan 2021', 'SGE', 3, 1, 'S04', 'German Bundesliga'), ('17 Jun 2020', 'SGE', 2, 1, 'S04', 'German Bundesliga')]
H2H[frozenset({'SVW', 'FCU'})] = [('08 Mar 2026', 'FCU', 1, 4, 'SVW', 'German Bundesliga'), ('24 Oct 2025', 'SVW', 1, 0, 'FCU', 'German Bundesliga'), ('03 May 2025', 'FCU', 2, 2, 'SVW', 'German Bundesliga'), ('21 Dec 2024', 'SVW', 4, 1, 'FCU', 'German Bundesliga'), ('16 Mar 2024', 'FCU', 2, 1, 'SVW', 'German Bundesliga')]
H2H[frozenset({'TSG', 'SVE'})] = []
H2H[frozenset({'VFB', 'FCA'})] = [('22 Mar 2026', 'FCA', 2, 5, 'VFB', 'German Bundesliga'), ('09 Nov 2025', 'VFB', 3, 2, 'FCA', 'German Bundesliga'), ('11 May 2025', 'VFB', 4, 0, 'FCA', 'German Bundesliga'), ('04 Feb 2025', 'VFB', 1, 0, 'FCA', 'German Cup'), ('12 Jan 2025', 'FCA', 0, 1, 'VFB', 'German Bundesliga')]

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'HSV', 'B04'})] = [('16 May 2026', 'B04', 1, 1, 'HSV', 'German Bundesliga'), ('04 Mar 2026', 'HSV', 0, 1, 'B04', 'German Bundesliga'), ('17 Feb 2018', 'HSV', 1, 2, 'B04', 'German Bundesliga'), ('24 Sep 2017', 'B04', 3, 0, 'HSV', 'German Bundesliga'), ('03 Feb 2017', 'HSV', 1, 0, 'B04', 'German Bundesliga')]
H2H[frozenset({'SCP', 'RBL'})] = [('06 Jun 2020', 'RBL', 1, 1, 'SCP', 'German Bundesliga'), ('30 Nov 2019', 'SCP', 2, 3, 'RBL', 'German Bundesliga'), ('26 Feb 2016', 'SCP', 0, 1, 'RBL', 'German 2. Bundesliga'), ('11 Sep 2015', 'RBL', 2, 0, 'SCP', 'German 2. Bundesliga'), ('17 Aug 2014', 'RBL', 2, 1, 'SCP', 'DFB-Pokal')]

TBC_RAW = """
    
    
    
    
    
    
    
 2027-02-27|SCP|SVW|23 2027-02-27|KOE|SGE|23 2027-02-27|M05|S04|23 2027-02-27|FCA|SVE|23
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
{_share.head("bundesliga")}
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
{_share.bar("bundesliga")}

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
</script>
{_share.script("bundesliga")}
</body></html>"""
write("index.html", _share.finish(page, "bundesliga"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote bundesliga/bundesliga.ics, {len(CLUBS)} team feeds, index.html")
