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
import share as _share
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
AS_OF = "20 Dec 2026, after ATA 2-2 NAP"
TABLE = {
    "LAZ": (1, 16, 13, 3, 0, 25, 42),
    "INT": (2, 16, 11, 4, 1, 23, 37),
    "MIL": (3, 16, 10, 5, 1, 16, 35),
    "ROM": (4, 16, 10, 3, 3, 24, 33),
    "COM": (5, 16, 10, 3, 3, 12, 33),
    "JUV": (6, 16, 8, 3, 5, 10, 27),
    "FRO": (7, 16, 8, 3, 5, 5, 27),
    "BOL": (8, 16, 7, 4, 5, 4, 25),
    "ATA": (9, 16, 6, 5, 5, 1, 23),
    "NAP": (10, 16, 5, 6, 5, 4, 21),
    "TOR": (11, 16, 5, 4, 7, -3, 19),
    "MON": (12, 16, 6, 1, 9, -5, 19),
    "CAG": (13, 16, 5, 2, 9, -11, 17),
    "GEN": (14, 16, 5, 2, 9, -12, 17),
    "SAS": (15, 16, 4, 3, 9, -12, 15),
    "LEC": (16, 16, 4, 1, 11, -18, 13),
    "FIO": (17, 16, 3, 3, 10, -13, 12),
    "UDI": (18, 16, 3, 3, 10, -15, 12),
    "VEN": (19, 16, 3, 2, 11, -17, 11),
    "PAR": (20, 16, 3, 2, 11, -18, 11),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2027-01-23", "19:45", "ROM", "UDI", 21),
    ("2027-01-25", "19:45", "MON", "LAZ", 21),
    ("2027-01-23", "14:00", "LEC", "TOR", 21),
    ("2027-01-24", "19:45", "JUV", "CAG", 21),
    ("2027-01-23", "17:00", "INT", "VEN", 21),
    ("2027-01-24", "11:30", "GEN", "PAR", 21),
    ("2027-01-24", "17:00", "FRO", "MIL", 21),
    ("2027-01-23", "14:00", "FIO", "SAS", 21),
    ("2027-01-24", "14:00", "COM", "NAP", 21),
    ("2027-01-22", "19:45", "BOL", "ATA", 21),
    ("2027-01-18", "19:45", "VEN", "FRO", 20),
    ("2027-01-17", "14:00", "SAS", "MON", 20),
    ("2027-01-15", "17:30", "PAR", "INT", 20),
    ("2027-01-16", "19:45", "NAP", "FIO", 20),
    ("2027-01-17", "17:00", "MIL", "TOR", 20),
    ("2027-01-17", "11:30", "LEC", "UDI", 20),
    ("2027-01-16", "17:00", "LAZ", "BOL", 20),
    ("2027-01-17", "19:45", "JUV", "GEN", 20),
    ("2027-01-16", "14:00", "CAG", "COM", 20),
    ("2027-01-15", "19:45", "ATA", "ROM", 20),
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


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-13', 'LAZ', 'ROM')] = ('13 Dec 2026, before LAZ vs ROM', {'LAZ': (1, 14, 11, 3, 0, 20, 36), 'ROM': (2, 14, 10, 3, 1, 28, 33), 'INT': (3, 14, 10, 3, 1, 19, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 14, 4, 3, 7, -4, 15), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 14, 3, 3, 8, -10, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'UDI': (19, 15, 2, 3, 10, -17, 9), 'PAR': (20, 14, 2, 2, 10, -16, 8)})
RESULTS[('2026-12-13', 'LAZ', 'ROM')] = ('2-1', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'ROM': (2, 15, 10, 3, 2, 27, 33), 'INT': (3, 14, 10, 3, 1, 19, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 14, 4, 3, 7, -4, 15), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 14, 3, 3, 8, -10, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'UDI': (19, 15, 2, 3, 10, -17, 9), 'PAR': (20, 14, 2, 2, 10, -16, 8)})
DETAILS[('2026-12-13', 'LAZ', 'ROM')] = {'ht': '1-1', 'goals': [(4, 'LAZ', 'Tijjani Noslin', 'Gustav Isaksen'), (31, 'ROM', 'Donyell Malen', 'Bryan Cristante'), (73, 'LAZ', 'Mattia Zaccagni (pen)', '')], 'cards': [(39, 'ROM', 'Paulo Dybala', 'Yellow'), (42, 'LAZ', 'Diogo Leite', 'Yellow'), ('45+6', 'ROM', 'Leonardo Balerdi', 'Yellow'), (46, 'ROM', 'Evan Ndicka', 'Yellow'), (71, 'ROM', 'Mile Svilar', 'Yellow'), (80, 'ROM', 'Mario Hermoso', 'Yellow'), (84, 'LAZ', 'Oliver Provstgaard', 'Yellow'), (90, 'LAZ', 'Nicolò Rovella', 'Yellow'), ('90+4', 'ROM', 'Santiago Castro', 'Yellow'), ('90+4', 'LAZ', 'Luca Pellegrini', 'Yellow')], 'subs': [(45, 'ROM', 'Daniele Ghilardi', 'Nahuel Molina'), (45, 'LAZ', 'Danilho Doekhi', 'Diogo Leite'), (68, 'LAZ', 'Matteo Cancellieri', 'Gustav Isaksen'), (68, 'LAZ', 'Nicolò Rovella', 'Kenneth Taylor'), (78, 'LAZ', 'Luca Pellegrini', 'Nuno Tavares'), (78, 'LAZ', 'Albert Gudmundsson', 'Mattia Zaccagni'), (78, 'ROM', 'Niccolò Pisilli', 'Emanuele Lulli'), (78, 'ROM', 'Marten de Roon', 'Manu Koné'), (82, 'ROM', 'Rodrigo Mora', 'Mario Hermoso'), (86, 'ROM', 'Santiago Castro', 'Paulo Dybala')], 'stats': {'Possession %': (46, 54), 'Shots': (6, 18), 'On target': (2, 2), 'Corners': (2, 13), 'Fouls': (14, 19), 'Saves': (1, 0)}}
BEFORE[('2026-12-13', 'INT', 'TOR')] = ('13 Dec 2026, before INT vs TOR', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'ROM': (2, 15, 10, 3, 2, 27, 33), 'INT': (3, 14, 10, 3, 1, 19, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 14, 4, 3, 7, -4, 15), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 14, 3, 3, 8, -10, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'UDI': (19, 15, 2, 3, 10, -17, 9), 'PAR': (20, 14, 2, 2, 10, -16, 8)})
RESULTS[('2026-12-13', 'INT', 'TOR')] = ('3-3', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'ROM': (3, 15, 10, 3, 2, 27, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 14, 3, 3, 8, -10, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'UDI': (19, 15, 2, 3, 10, -17, 9), 'PAR': (20, 14, 2, 2, 10, -16, 8)})
DETAILS[('2026-12-13', 'INT', 'TOR')] = {'ht': '1-2', 'goals': [(8, 'TOR', 'Ché Adams', 'Rolando Mandragora'), (14, 'INT', 'Nicolò Barella', 'Lautaro Martínez'), (29, 'TOR', 'Rolando Mandragora', 'Gvidas Gineitis'), (50, 'INT', 'Lautaro Martínez', ''), (60, 'TOR', 'Giovanni Simeone', 'Gvidas Gineitis'), (89, 'INT', 'Lautaro Martínez', 'Nicolò Barella')], 'cards': [(62, 'TOR', 'Pietro Comuzzo', 'Yellow'), (84, 'TOR', 'Pietro Comuzzo', 'Red'), ('90+2', 'INT', 'Djed Spence', 'Yellow')], 'subs': [(45, 'INT', 'Djed Spence', 'Andy Diouf'), (58, 'TOR', 'Giovanni Simeone', 'Ché Adams'), (59, 'TOR', 'Pietro Pellegri', 'Duván Zapata'), (69, 'INT', 'Henrikh Mkhitaryan', 'Petar Sucic'), (69, 'INT', 'Curtis Jones', 'Aleksandar Stankovic'), (75, 'TOR', 'Kian Fitz-Jim', 'Daniel Bragança'), (78, 'INT', 'Ange-Yoan Bonny', 'Benjamin Pavard'), (87, 'TOR', 'Niccolò Fortini', 'Kian Fitz-Jim'), (87, 'TOR', 'Eray Cömert', 'Pietro Pellegri')], 'stats': {'Possession %': (67, 33), 'Shots': (24, 12), 'On target': (7, 5), 'Corners': (9, 6), 'Fouls': (10, 12), 'Saves': (2, 4)}}
BEFORE[('2026-12-13', 'PAR', 'FIO')] = ('13 Dec 2026, before PAR vs FIO', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'ROM': (3, 15, 10, 3, 2, 27, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 14, 3, 3, 8, -10, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'UDI': (19, 15, 2, 3, 10, -17, 9), 'PAR': (20, 14, 2, 2, 10, -16, 8)})
RESULTS[('2026-12-13', 'PAR', 'FIO')] = ('1-0', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'ROM': (3, 15, 10, 3, 2, 27, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-13', 'PAR', 'FIO')] = {'ht': '1-0', 'goals': [(38, 'PAR', 'Nesta Elphege', 'Emanuele Valeri')], 'cards': [(11, 'FIO', 'Álex Jiménez', 'Yellow'), (43, 'FIO', 'Joao Victor', 'Yellow'), (44, 'PAR', 'Pontus Almqvist', 'Yellow'), (67, 'PAR', 'Abdoulaye Ndiaye', 'Yellow'), (81, 'PAR', 'Adrián Bernabé', 'Yellow'), (87, 'PAR', 'José Romero', 'Yellow'), ('90+1', 'PAR', 'Emanuele Valeri', 'Yellow')], 'subs': [(45, 'FIO', 'Alieu Njie', 'Arthur Atta'), (58, 'PAR', 'José Romero', 'Matija Frigan'), (65, 'FIO', 'Dodô', 'Joao Victor'), (65, 'FIO', 'Wilfried Gnonto', 'Cher Ndour'), (69, 'PAR', 'Benjamin Cremaschi', 'Pontus Almqvist'), (69, 'PAR', 'Christian Ordoñez', 'Mandela Keita'), (83, 'PAR', 'Vincent Sierro', 'Hans Nicolussi Caviglia'), (83, 'PAR', 'Sascha Britschgi', 'Adrián Bernabé'), (84, 'FIO', 'Beto', 'Franco Mastantuono')], 'stats': {'Possession %': (44, 56), 'Shots': (13, 21), 'On target': (2, 3), 'Corners': (4, 3), 'Fouls': (19, 17), 'Saves': (3, 1)}, 'attendance': '14,229'}
BEFORE[('2026-12-13', 'NAP', 'MIL')] = ('13 Dec 2026, before NAP vs MIL', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'ROM': (3, 15, 10, 3, 2, 27, 33), 'MIL': (4, 14, 10, 3, 1, 16, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 14, 5, 4, 5, 4, 19), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-13', 'NAP', 'MIL')] = ('1-1', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 15, 5, 5, 5, 4, 20), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-13', 'NAP', 'MIL')] = {'ht': '0-0', 'goals': [(46, 'MIL', 'Christian Pulisic', ''), (52, 'NAP', 'Scott McTominay', 'Kevin De Bruyne')], 'cards': [(73, 'NAP', 'Mathías Olivera', 'Yellow'), ('90+2', 'MIL', 'Luka Modric', 'Yellow'), ('90+4', 'MIL', 'Gonçalo Ramos', 'Yellow')], 'subs': [(21, 'NAP', 'Benoît Badiashile', 'Sam Beukema'), (45, 'NAP', 'Matteo Politano', 'Giovane'), (61, 'NAP', 'Frank Anguissa', 'Kevin De Bruyne'), (66, 'MIL', 'Alphadjo Cissè', 'Omari Hutchinson'), (66, 'MIL', 'Davide Bartesaghi', 'Fikayo Tomori'), (72, 'NAP', 'Alisson Santos', 'Noa Lang'), (72, 'NAP', 'Stanislav Lobotka', 'Billy Gilmour'), (80, 'MIL', 'Sankhoun Diawara', 'Mario Gila'), (80, 'MIL', 'Ardon Jashari', 'Yunus Musah')], 'stats': {'Possession %': (52, 48), 'Shots': (13, 13), 'On target': (8, 7), 'Corners': (3, 5), 'Fouls': (8, 6), 'Saves': (6, 7)}, 'attendance': '45,000'}
BEFORE[('2026-12-14', 'ATA', 'GEN')] = ('14 Dec 2026, before ATA vs GEN', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'NAP': (9, 15, 5, 5, 5, 4, 20), 'ATA': (10, 14, 5, 4, 5, -2, 19), 'GEN': (11, 14, 5, 2, 7, -7, 17), 'CAG': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-14', 'ATA', 'GEN')] = ('3-0', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-14', 'ATA', 'GEN')] = {'ht': '1-0', 'goals': [(28, 'ATA', 'Eljif Elmas', ''), (56, 'ATA', 'Nikola Krstovic', ''), ('90+1', 'ATA', 'Gianluca Scamacca', 'Jon Rowe')], 'cards': [(31, 'GEN', 'Mario Mitaj', 'Yellow'), ('45+1', 'ATA', 'Giorgio Scalvini', 'Yellow')], 'subs': [(60, 'GEN', 'Stephan El Shaarawy', 'Mikael Ellertsson'), (66, 'ATA', 'Éderson', 'Charles De Ketelaere'), (72, 'GEN', 'Tommaso Baldanzi', 'Djibril Sow'), (72, 'GEN', 'Lorenzo Venturino', 'Kingsley Ehizibue'), (75, 'ATA', 'Jon Rowe', 'Eljif Elmas'), (75, 'ATA', 'Sead Kolasinac', 'Davide Zappacosta'), (75, 'ATA', 'Lazar Samardzic', 'Franck Kessié'), (84, 'GEN', 'Vitinha', 'Junior Messias'), (84, 'GEN', 'Ethan Meichtry', 'Morten Frendrup'), (87, 'ATA', 'Gianluca Scamacca', 'Nikola Krstovic')], 'stats': {'Possession %': (49, 51), 'Shots': (20, 12), 'On target': (8, 3), 'Corners': (5, 3), 'Fouls': (10, 11), 'Saves': (3, 4)}}
BEFORE[('2026-12-14', 'JUV', 'MON')] = ('14 Dec 2026, before JUV vs MON', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 14, 7, 3, 4, 8, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 14, 4, 1, 9, -7, 13), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-14', 'JUV', 'MON')] = ('1-2', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-14', 'JUV', 'MON')] = {'ht': '1-0', 'goals': [(35, 'JUV', 'Nick Woltemade', 'Weston McKennie'), (77, 'MON', 'Idrissa Touré', 'Andrea Carboni'), (87, 'MON', 'Federico Gatti (own goal)', '')], 'cards': [(5, 'JUV', 'Kerim Alajbegovic', 'Yellow'), (15, 'MON', 'Jan Ziólkowski', 'Yellow'), (40, 'MON', 'Jay Robinson', 'Yellow')], 'subs': [(63, 'MON', 'Patrick Cutrone', 'Jay Robinson'), (64, 'MON', 'Exequiel Zeballos', 'Dany Mota'), (65, 'JUV', 'Nico González', 'Francisco Conceição'), (65, 'JUV', 'Federico Gatti', 'Pierre Kalulu'), (75, 'JUV', 'Jérémie Boga', 'Kerim Alajbegovic'), (84, 'MON', 'Ebenezer Akinsanmiro', 'Leonardo Colombo'), (84, 'MON', 'Saba Goglichidze', 'Eddy Kouadio'), (86, 'JUV', 'Jeff Ekhator', 'Zeki Çelik'), (86, 'JUV', 'Kenan Yildiz', 'Andrea Cambiaso'), (89, 'MON', 'Manga Foe Ondoa', 'Gustavo Varela')], 'stats': {'Possession %': (55, 45), 'Shots': (13, 5), 'On target': (3, 2), 'Corners': (3, 2), 'Fouls': (7, 9), 'Saves': (1, 2)}}
BEFORE[('2026-12-18', 'FRO', 'LAZ')] = ('18 Dec 2026, before FRO vs LAZ', {'LAZ': (1, 15, 12, 3, 0, 21, 39), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 15, 8, 3, 4, 9, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-18', 'FRO', 'LAZ')] = ('2-6', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-18', 'FRO', 'LAZ')] = {'ht': '0-2', 'goals': [(29, 'LAZ', 'Fisayo Dele-Bashiru', 'Gustav Isaksen'), (44, 'LAZ', 'Gustav Isaksen', 'Fisayo Dele-Bashiru'), (46, 'LAZ', 'Nicolò Rovella', ''), (55, 'LAZ', 'Nicolò Rovella', 'Nuno Tavares'), (63, 'LAZ', 'Mattia Zaccagni', 'Davide Frattesi'), (64, 'LAZ', 'Davide Frattesi', ''), (82, 'FRO', 'Antonio Raimondo (pen)', ''), (86, 'FRO', 'Romano Schmid', 'Alessio Zerbin')], 'cards': [(8, 'FRO', 'Tomas Bobcek', 'Yellow'), (10, 'LAZ', 'Mattia Zaccagni', 'Yellow'), (37, 'LAZ', 'Romano Floriani', 'Yellow'), (58, 'LAZ', 'Manuel Lazzari', 'Yellow'), (58, 'FRO', 'Giorgio Cittadini', 'Yellow')], 'subs': [(48, 'LAZ', 'Davide Frattesi', 'Fisayo Dele-Bashiru'), (48, 'LAZ', 'Manuel Lazzari', 'Romano Floriani'), (56, 'FRO', 'Antonio Raimondo', 'Giorgi Kvernadze'), (56, 'FRO', 'Alessio Zerbin', 'Gabriele Bracaglia'), (65, 'LAZ', 'Andrea Pinamonti', 'Mattia Zaccagni'), (65, 'LAZ', 'Matteo Cancellieri', 'Gustav Isaksen'), (67, 'FRO', 'Enzo Tchato', 'Farès Ghedjemis'), (67, 'FRO', 'Anouar El Azzouzi', 'Giacomo Calo'), (76, 'FRO', 'Aleksa Terzic', 'Tomas Bobcek'), (76, 'LAZ', 'Albert Gudmundsson', 'Tijjani Noslin')], 'stats': {'Possession %': (49, 51), 'Shots': (21, 17), 'On target': (8, 10), 'Corners': (5, 4), 'Fouls': (13, 10), 'Saves': (3, 6)}}
BEFORE[('2026-12-18', 'LEC', 'INT')] = ('18 Dec 2026, before LEC vs INT', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 15, 10, 4, 1, 19, 34), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 15, 4, 1, 10, -14, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-18', 'LEC', 'INT')] = ('1-5', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 16, 4, 1, 11, -18, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-18', 'LEC', 'INT')] = {'ht': '0-3', 'goals': [(15, 'INT', 'Pio Esposito', 'Lautaro Martínez'), (17, 'INT', 'Nicolò Barella', 'Federico Dimarco'), (43, 'INT', 'Nicolò Barella', 'Lautaro Martínez'), (55, 'LEC', 'Willem Geubbels', 'Konan N’Dri'), (64, 'INT', 'Marcus Thuram', 'Pio Esposito'), (83, 'INT', 'Ange-Yoan Bonny', 'Federico Dimarco')], 'subs': [(45, 'LEC', 'Konan N’Dri', 'Amar Ahmed'), (45, 'LEC', 'Tiago Gabriel', 'Ali Dembélé'), (61, 'INT', 'Curtis Jones', 'Henrikh Mkhitaryan'), (62, 'INT', 'Marcus Thuram', 'Lautaro Martínez'), (66, 'LEC', 'Olaf Gorter', 'Lassana Coulibaly'), (76, 'INT', 'Ange-Yoan Bonny', 'Pio Esposito'), (76, 'INT', 'Alessandro Bastoni', 'Yann Bisseck'), (76, 'LEC', 'Joel Monteiro', 'Youssef Maleh'), (85, 'INT', 'Leonardo Bovio', 'Djed Spence')], 'stats': {'Possession %': (32, 68), 'Shots': (18, 8), 'On target': (8, 7), 'Corners': (8, 1), 'Fouls': (14, 8), 'Saves': (2, 7)}}
BEFORE[('2026-12-19', 'SAS', 'PAR')] = ('19 Dec 2026, before SAS vs PAR', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'LEC': (15, 16, 4, 1, 11, -18, 13), 'FIO': (16, 15, 3, 3, 9, -11, 12), 'SAS': (17, 15, 3, 3, 9, -15, 12), 'PAR': (18, 15, 3, 2, 10, -15, 11), 'VEN': (19, 15, 3, 2, 10, -16, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-19', 'SAS', 'PAR')] = ('4-1', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-19', 'SAS', 'PAR')] = {'ht': '0-1', 'goals': [(40, 'PAR', 'Emanuele Valeri', 'Enrico Del Prato'), (68, 'SAS', 'Sebastiano Esposito (pen)', ''), (89, 'SAS', 'Kristian Thorstvedt', 'Jay Idzes'), ('90+1', 'SAS', 'Emanuele Valeri (own goal)', ''), ('90+6', 'SAS', 'Benjamín Domínguez', 'Kieron Bowie')], 'cards': [(29, 'PAR', 'Pontus Almqvist', 'Yellow'), (51, 'SAS', 'Domenico Berardi', 'Yellow'), (54, 'PAR', 'Mandela Keita', 'Yellow'), (59, 'PAR', 'Nesta Elphege', 'Yellow'), (72, 'PAR', 'Adrián Bernabé', 'Yellow'), (76, 'PAR', 'Christian Ordoñez', 'Yellow'), (79, 'SAS', 'Benjamín Domínguez', 'Yellow'), (81, 'PAR', 'Vincent Sierro', 'Yellow')], 'subs': [(31, 'PAR', 'Ousmane Diallo', 'Pontus Almqvist'), (59, 'PAR', 'Vincent Sierro', 'Hans Nicolussi Caviglia'), (59, 'PAR', 'Christian Ordoñez', 'Adrián Bernabé'), (60, 'PAR', 'El Bilal Toure', 'Simone Lontani'), (61, 'SAS', 'Cristian Volpato', 'Domenico Berardi'), (77, 'SAS', 'Josh Doig', 'Rafael Obrador'), (77, 'SAS', 'Benjamín Domínguez', 'Armand Laurienté'), (84, 'SAS', 'Kieron Bowie', 'Sebastiano Esposito'), (85, 'SAS', 'Darryl Bakola', 'Nemanja Matic'), ('90+2', 'PAR', 'José Romero', 'Mandela Keita')], 'stats': {'Possession %': (58, 42), 'Shots': (24, 9), 'On target': (8, 2), 'Corners': (10, 3), 'Fouls': (12, 14), 'Saves': (1, 5)}, 'attendance': '11,760'}
BEFORE[('2026-12-19', 'MIL', 'COM')] = ('19 Dec 2026, before MIL vs COM', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 15, 10, 4, 1, 16, 34), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 15, 10, 2, 3, 12, 32), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-19', 'MIL', 'COM')] = ('1-1', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-19', 'MIL', 'COM')] = {'ht': '1-0', 'goals': [(40, 'MIL', 'Christian Pulisic', 'Fikayo Tomori'), (62, 'COM', 'Nico Paz', '')], 'subs': [(27, 'MIL', 'Fikayo Tomori', 'Mario Gila'), (60, 'COM', 'Yan Couto', 'Maxence Caqueret'), (60, 'COM', 'Luis Milla', 'Marc-Oliver Kempf'), (66, 'MIL', 'Ardon Jashari', 'Davide Bartesaghi'), (78, 'COM', 'Ivan Smolcic', 'Assane Diao'), (85, 'MIL', 'Sankhoun Diawara', 'Strahinja Pavlovic'), (85, 'MIL', 'Omari Hutchinson', 'Alphadjo Cissè'), (85, 'MIL', 'Francesco Camarda', 'Gonçalo Ramos'), (86, 'COM', 'Samuele Ricci', 'Máximo Perrone'), (86, 'COM', 'Kaiki', 'Álex Valle')], 'stats': {'Possession %': (51, 49), 'Shots': (17, 13), 'On target': (4, 3), 'Corners': (7, 5), 'Fouls': (16, 11), 'Saves': (2, 3)}}
BEFORE[('2026-12-19', 'ROM', 'JUV')] = ('19 Dec 2026, before ROM vs JUV', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 15, 10, 3, 2, 27, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'FRO': (6, 16, 8, 3, 5, 5, 27), 'JUV': (7, 15, 7, 3, 5, 7, 24), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-19', 'ROM', 'JUV')] = ('0-3', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-19', 'ROM', 'JUV')] = {'ht': '0-2', 'goals': [(18, 'JUV', 'Randal Kolo Muani', 'Jhon Lucumí'), (42, 'JUV', 'Nick Woltemade (pen)', ''), (79, 'JUV', 'Francisco Conceição', '')], 'cards': [(39, 'ROM', 'Matìas Soulè', 'Yellow'), (44, 'ROM', 'Marten de Roon', 'Yellow'), (63, 'ROM', 'Evan Ndicka', 'Yellow'), (67, 'JUV', 'Teun Koopmeiners', 'Yellow')], 'subs': [(45, 'ROM', 'Niccolò Pisilli', 'Devyne Rensch'), (45, 'ROM', 'Manu Koné', 'Marten de Roon'), (66, 'JUV', 'Francisco Conceição', 'Nico González'), (67, 'ROM', 'Daniele Ghilardi', 'Emanuele Lulli'), (76, 'ROM', 'Rodrigo Mora', 'Paulo Dybala'), (80, 'ROM', 'Santiago Castro', 'Donyell Malen'), (80, 'JUV', 'Pape Matar Sarr', 'Weston McKennie'), (80, 'JUV', 'Federico Gatti', 'Andrea Cambiaso'), (88, 'JUV', 'Lloyd Kelly', 'Jhon Lucumí'), (88, 'JUV', 'Kerim Alajbegovic', 'Randal Kolo Muani')], 'stats': {'Possession %': (65, 35), 'Shots': (13, 16), 'On target': (5, 10), 'Corners': (8, 3), 'Fouls': (9, 12), 'Saves': (7, 6)}, 'attendance': '65,559'}
BEFORE[('2026-12-20', 'FIO', 'BOL')] = ('20 Dec 2026, before FIO vs BOL', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 15, 6, 4, 5, 2, 22), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 15, 3, 3, 9, -11, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-20', 'FIO', 'BOL')] = ('1-3', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-20', 'FIO', 'BOL')] = {'ht': '1-0', 'goals': [(12, 'FIO', 'Mateo Pellegrino', 'Álex Jiménez'), (51, 'BOL', 'Matteo Darmian', 'Roberto Piccoli'), (66, 'BOL', 'Roberto Piccoli (pen)', ''), (87, 'BOL', 'Jens Odgaard', 'Samuel Mbangula')], 'cards': [(19, 'FIO', 'Radu Dragusin', 'Yellow'), (34, 'BOL', 'Oussama El Azzouzi', 'Yellow'), (37, 'FIO', 'Viery', 'Yellow'), (41, 'BOL', 'Nadir Zortea', 'Yellow'), (45, 'FIO', 'Christ Inao Oulaï', 'Yellow'), (54, 'FIO', 'Christ Inao Oulaï', 'Red'), (59, 'BOL', 'Matteo Darmian', 'Yellow'), (79, 'BOL', 'Juan Miranda', 'Yellow')], 'subs': [(13, 'FIO', 'Joao Victor', 'Pedro Gonçalves'), (45, 'BOL', 'Roberto Piccoli', 'Oussama El Azzouzi'), (45, 'BOL', 'Mikel Amondarain', 'Nadir Zortea'), (60, 'FIO', 'Beto', 'Mateo Pellegrino'), (60, 'FIO', 'Cher Ndour', 'Wilfried Gnonto'), (62, 'BOL', 'Torbjørn Heggem', 'Matteo Darmian'), (73, 'FIO', 'Nicolò Fagioli', 'Álex Jiménez'), (74, 'FIO', 'Franco Mastantuono', 'Joao Victor'), (81, 'BOL', 'Federico Bernardeschi', 'Nikola Moro'), (88, 'BOL', 'Eivind Helland', 'Samuel Mbangula')], 'stats': {'Possession %': (48, 52), 'Shots': (13, 12), 'On target': (7, 7), 'Corners': (5, 5), 'Fouls': (13, 13), 'Saves': (4, 7)}}
BEFORE[('2026-12-20', 'TOR', 'CAG')] = ('20 Dec 2026, before TOR vs CAG', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'CAG': (11, 15, 5, 2, 8, -10, 17), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'TOR': (13, 15, 4, 4, 7, -4, 16), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-20', 'TOR', 'CAG')] = ('1-0', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'CAG': (13, 16, 5, 2, 9, -11, 17), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-20', 'TOR', 'CAG')] = {'ht': '1-0', 'goals': [(31, 'TOR', 'Rolando Mandragora (pen)', '')], 'cards': [(11, 'TOR', 'Nathan Patterson', 'Yellow'), (30, 'CAG', 'Yerry Mina', 'Yellow'), (83, 'TOR', 'Cesare Casadei', 'Yellow'), (88, 'TOR', 'Zakaria Aboukhlal', 'Yellow'), ('90+1', 'TOR', 'Lucas Perri', 'Yellow')], 'subs': [(43, 'CAG', 'Alessandro Romano', 'Yerry Mina'), (45, 'CAG', 'Alieu Fadera', 'Yukinari Sugawara'), (51, 'TOR', 'Eray Cömert', 'Adrian Ismajli'), (63, 'TOR', 'Alessio Cacciamani', 'Nathan Patterson'), (63, 'TOR', 'Zakaria Aboukhlal', 'Gaetano Oristanio'), (66, 'CAG', 'Yanis Massolin', 'Harry Winks'), (76, 'TOR', 'Pietro Pellegri', 'Ché Adams'), (77, 'TOR', 'Nikola Vlasic', 'Daniel Bragança'), (79, 'CAG', 'Jacopo Fazzini', 'Michel Adopo'), (79, 'CAG', 'Alessandro Sugamele', "M'Bala Nzola")], 'stats': {'Possession %': (52, 48), 'Shots': (13, 12), 'On target': (5, 5), 'Corners': (6, 6), 'Fouls': (14, 11), 'Saves': (5, 4)}, 'attendance': '21,602'}
BEFORE[('2026-12-20', 'VEN', 'MON')] = ('20 Dec 2026, before VEN vs MON', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'GEN': (12, 15, 5, 2, 8, -10, 17), 'CAG': (13, 16, 5, 2, 9, -11, 17), 'MON': (14, 15, 5, 1, 9, -6, 16), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 15, 3, 2, 10, -16, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-20', 'VEN', 'MON')] = ('1-2', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'MON': (12, 16, 6, 1, 9, -5, 19), 'GEN': (13, 15, 5, 2, 8, -10, 17), 'CAG': (14, 16, 5, 2, 9, -11, 17), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 16, 3, 2, 11, -17, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
DETAILS[('2026-12-20', 'VEN', 'MON')] = {'ht': '1-1', 'goals': [(21, 'VEN', 'Akor Adams', 'Gianluca Busio'), (28, 'MON', 'Ebenezer Akinsanmiro', 'Matteo Pessina'), (63, 'MON', 'Gustavo Varela', '')], 'cards': [(27, 'VEN', 'Antoine Hainaut', 'Yellow'), (35, 'MON', 'Leonardo Colombo', 'Yellow'), (45, 'VEN', 'Akor Adams', 'Yellow'), (63, 'MON', 'Gustavo Varela', 'Yellow'), (63, 'VEN', 'Filip Stankovic', 'Yellow'), (81, 'VEN', 'Juan Jesus', 'Yellow')], 'subs': [(52, 'VEN', 'Andrea Adorante', 'Toni Fernández'), (53, 'MON', 'Dany Mota', 'Ebenezer Akinsanmiro'), (74, 'MON', 'Exequiel Zeballos', 'Jay Robinson'), (74, 'MON', 'Manga Foe Ondoa', 'Leonardo Colombo'), (74, 'VEN', 'Pasquale Mazzocchi', 'Antoine Hainaut'), (74, 'VEN', 'Thorir Johann Helgason', 'Matteo Dagasso'), (82, 'VEN', 'Thierry Correia', 'Matías Moreno'), (82, 'VEN', 'Albion Rrahmani', 'Gianluca Busio'), (85, 'MON', 'Adam Bakoune', 'Gustavo Varela'), (85, 'MON', 'Saba Goglichidze', 'Andrea Carboni')], 'stats': {'Possession %': (53, 47), 'Shots': (6, 17), 'On target': (3, 4), 'Corners': (2, 3), 'Fouls': (4, 7), 'Saves': (2, 2)}, 'attendance': '10,400'}
BEFORE[('2026-12-20', 'GEN', 'UDI')] = ('20 Dec 2026, before GEN vs UDI', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'MON': (12, 16, 6, 1, 9, -5, 19), 'GEN': (13, 15, 5, 2, 8, -10, 17), 'CAG': (14, 16, 5, 2, 9, -11, 17), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'VEN': (18, 16, 3, 2, 11, -17, 11), 'PAR': (19, 16, 3, 2, 11, -18, 11), 'UDI': (20, 15, 2, 3, 10, -17, 9)})
RESULTS[('2026-12-20', 'GEN', 'UDI')] = ('0-2', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'MON': (12, 16, 6, 1, 9, -5, 19), 'CAG': (13, 16, 5, 2, 9, -11, 17), 'GEN': (14, 16, 5, 2, 9, -12, 17), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'UDI': (18, 16, 3, 3, 10, -15, 12), 'VEN': (19, 16, 3, 2, 11, -17, 11), 'PAR': (20, 16, 3, 2, 11, -18, 11)})
DETAILS[('2026-12-20', 'GEN', 'UDI')] = {'ht': '0-0', 'goals': [(68, 'UDI', 'Oier Zarraga', 'Jurgen Ekkelenkamp'), (77, 'UDI', 'Idrissa Gueye', 'Hassane Kamara')], 'cards': [(83, 'UDI', 'Oier Zarraga', 'Yellow'), ('90+4', 'UDI', 'Enzo Ebosse', 'Yellow'), ('90+4', 'GEN', 'Vitinha', 'Yellow')], 'subs': [(59, 'GEN', 'Tommaso Baldanzi', 'Junior Messias'), (61, 'UDI', 'Oier Zarraga', 'Sandi Lovric'), (73, 'GEN', 'Stephan El Shaarawy', 'Mikael Ellertsson'), (73, 'GEN', 'Lorenzo Venturino', 'Djibril Sow'), (76, 'UDI', 'Idrissa Gueye', 'Bayo Youssouf'), (81, 'GEN', 'Vitinha', 'Hamed Traoré'), (81, 'GEN', 'Samuel Wiafe', 'Morten Frendrup'), (85, 'UDI', 'David Alaba', 'Hassane Kamara'), (85, 'UDI', 'Enzo Ebosse', 'Nicolò Zaniolo')], 'stats': {'Possession %': (57, 43), 'Shots': (9, 13), 'On target': (2, 8), 'Corners': (3, 4), 'Fouls': (15, 12), 'Saves': (6, 2)}}
BEFORE[('2026-12-20', 'ATA', 'NAP')] = ('20 Dec 2026, before ATA vs NAP', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 15, 6, 4, 5, 1, 22), 'NAP': (10, 15, 5, 5, 5, 4, 20), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'MON': (12, 16, 6, 1, 9, -5, 19), 'CAG': (13, 16, 5, 2, 9, -11, 17), 'GEN': (14, 16, 5, 2, 9, -12, 17), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'UDI': (18, 16, 3, 3, 10, -15, 12), 'VEN': (19, 16, 3, 2, 11, -17, 11), 'PAR': (20, 16, 3, 2, 11, -18, 11)})
RESULTS[('2026-12-20', 'ATA', 'NAP')] = ('2-2', {'LAZ': (1, 16, 13, 3, 0, 25, 42), 'INT': (2, 16, 11, 4, 1, 23, 37), 'MIL': (3, 16, 10, 5, 1, 16, 35), 'ROM': (4, 16, 10, 3, 3, 24, 33), 'COM': (5, 16, 10, 3, 3, 12, 33), 'JUV': (6, 16, 8, 3, 5, 10, 27), 'FRO': (7, 16, 8, 3, 5, 5, 27), 'BOL': (8, 16, 7, 4, 5, 4, 25), 'ATA': (9, 16, 6, 5, 5, 1, 23), 'NAP': (10, 16, 5, 6, 5, 4, 21), 'TOR': (11, 16, 5, 4, 7, -3, 19), 'MON': (12, 16, 6, 1, 9, -5, 19), 'CAG': (13, 16, 5, 2, 9, -11, 17), 'GEN': (14, 16, 5, 2, 9, -12, 17), 'SAS': (15, 16, 4, 3, 9, -12, 15), 'LEC': (16, 16, 4, 1, 11, -18, 13), 'FIO': (17, 16, 3, 3, 10, -13, 12), 'UDI': (18, 16, 3, 3, 10, -15, 12), 'VEN': (19, 16, 3, 2, 11, -17, 11), 'PAR': (20, 16, 3, 2, 11, -18, 11)})
DETAILS[('2026-12-20', 'ATA', 'NAP')] = {'ht': '1-2', 'goals': [(15, 'NAP', 'Rasmus Højlund', 'Matteo Politano'), (40, 'ATA', 'Franck Kessié (pen)', ''), ('45+1', 'NAP', 'Scott McTominay', 'Giovanni Di Lorenzo'), (65, 'ATA', 'Nikola Krstovic', 'Nicola Zalewski')], 'cards': [(55, 'ATA', 'Franck Kessié', 'Yellow')], 'subs': [(45, 'NAP', 'Leonardo Spinazzola', 'Giovanni Di Lorenzo'), (59, 'ATA', 'Jon Rowe', 'Eljif Elmas'), (59, 'ATA', 'Éderson', 'Franck Kessié'), (67, 'NAP', 'Stanislav Lobotka', 'Billy Gilmour'), (67, 'NAP', 'Alisson Santos', 'Matteo Politano'), (71, 'NAP', 'Frank Anguissa', 'Noa Lang'), (72, 'ATA', 'Gianluca Gaetano', 'Nicola Zalewski'), (79, 'ATA', 'Sead Kolasinac', 'Charles De Ketelaere'), (79, 'ATA', 'Gianluca Scamacca', 'Nikola Krstovic'), (87, 'NAP', 'David Neres', 'Rasmus Højlund')], 'stats': {'Possession %': (54, 46), 'Shots': (11, 18), 'On target': (4, 5), 'Corners': (1, 7), 'Fouls': (7, 9), 'Saves': (4, 2)}}
H2H[frozenset({'BOL', 'JUV'})] = [('19 Apr 2026', 'JUV', 2, 0, 'BOL', 'Italian Serie A'), ('14 Dec 2025', 'BOL', 0, 1, 'JUV', 'Italian Serie A'), ('04 May 2025', 'BOL', 1, 1, 'JUV', 'Italian Serie A'), ('07 Dec 2024', 'JUV', 2, 2, 'BOL', 'Italian Serie A'), ('20 May 2024', 'BOL', 3, 3, 'JUV', 'Italian Serie A')]
H2H[frozenset({'CAG', 'GEN'})] = [('12 Jan 2026', 'GEN', 3, 0, 'CAG', 'Italian Serie A'), ('22 Nov 2025', 'CAG', 3, 3, 'GEN', 'Italian Serie A'), ('07 Mar 2025', 'CAG', 1, 1, 'GEN', 'Italian Serie A'), ('24 Nov 2024', 'GEN', 2, 2, 'CAG', 'Italian Serie A'), ('29 Apr 2024', 'GEN', 3, 0, 'CAG', 'Italian Serie A')]
H2H[frozenset({'COM', 'LEC'})] = [('28 Feb 2026', 'COM', 3, 1, 'LEC', 'Italian Serie A'), ('27 Dec 2025', 'LEC', 0, 3, 'COM', 'Italian Serie A'), ('19 Apr 2025', 'LEC', 0, 3, 'COM', 'Italian Serie A'), ('30 Dec 2024', 'COM', 2, 0, 'LEC', 'Italian Serie A'), ('13 Aug 2023', 'LEC', 1, 0, 'COM', 'Coppa Italia')]
H2H[frozenset({'FIO', 'LAZ'})] = [('13 Apr 2026', 'FIO', 1, 0, 'LAZ', 'Italian Serie A'), ('07 Jan 2026', 'LAZ', 2, 2, 'FIO', 'Italian Serie A'), ('26 Jan 2025', 'LAZ', 1, 2, 'FIO', 'Italian Serie A'), ('22 Sep 2024', 'FIO', 2, 1, 'LAZ', 'Italian Serie A'), ('26 Feb 2024', 'FIO', 2, 1, 'LAZ', 'Italian Serie A')]
H2H[frozenset({'INT', 'SAS'})] = [('08 Feb 2026', 'SAS', 0, 5, 'INT', 'Italian Serie A'), ('21 Sep 2025', 'INT', 2, 1, 'SAS', 'Italian Serie A'), ('04 May 2024', 'SAS', 1, 0, 'INT', 'Italian Serie A'), ('27 Sep 2023', 'INT', 1, 2, 'SAS', 'Italian Serie A'), ('13 May 2023', 'INT', 4, 2, 'SAS', 'Italian Serie A')]
H2H[frozenset({'MON', 'MIL'})] = [('24 May 2025', 'MIL', 2, 0, 'MON', 'Italian Serie A'), ('02 Nov 2024', 'MON', 0, 1, 'MIL', 'Italian Serie A'), ('18 Feb 2024', 'MON', 4, 2, 'MIL', 'Italian Serie A'), ('17 Dec 2023', 'MIL', 3, 0, 'MON', 'Italian Serie A'), ('18 Feb 2023', 'MON', 0, 1, 'MIL', 'Italian Serie A')]
H2H[frozenset({'PAR', 'NAP'})] = [('12 Apr 2026', 'PAR', 1, 1, 'NAP', 'Italian Serie A'), ('14 Jan 2026', 'NAP', 0, 0, 'PAR', 'Italian Serie A'), ('18 May 2025', 'PAR', 0, 0, 'NAP', 'Italian Serie A'), ('31 Aug 2024', 'NAP', 2, 1, 'PAR', 'Italian Serie A'), ('31 Jan 2021', 'NAP', 2, 0, 'PAR', 'Italian Serie A')]
H2H[frozenset({'ROM', 'FRO'})] = [('18 Feb 2024', 'FRO', 0, 3, 'ROM', 'Italian Serie A'), ('01 Oct 2023', 'ROM', 2, 0, 'FRO', 'Italian Serie A')]
H2H[frozenset({'TOR', 'VEN'})] = [('02 May 2025', 'TOR', 1, 1, 'VEN', 'Italian Serie A'), ('30 Aug 2024', 'VEN', 0, 1, 'TOR', 'Italian Serie A'), ('12 Feb 2022', 'TOR', 1, 2, 'VEN', 'Italian Serie A'), ('27 Sep 2021', 'VEN', 1, 1, 'TOR', 'Italian Serie A')]
H2H[frozenset({'UDI', 'ATA'})] = [('07 Mar 2026', 'ATA', 2, 2, 'UDI', 'Italian Serie A'), ('01 Nov 2025', 'UDI', 1, 0, 'ATA', 'Italian Serie A'), ('11 Jan 2025', 'UDI', 0, 0, 'ATA', 'Italian Serie A'), ('10 Nov 2024', 'ATA', 2, 1, 'UDI', 'Italian Serie A'), ('27 Jan 2024', 'ATA', 2, 0, 'UDI', 'Italian Serie A')]

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'ROM', 'FRO'})] = [('18 Feb 2024', 'FRO', 0, 3, 'ROM', 'Italian Serie A'), ('01 Oct 2023', 'ROM', 2, 0, 'FRO', 'Italian Serie A'), ('23 Feb 2019', 'FRO', 2, 3, 'ROM', 'Italian Serie A'), ('26 Sep 2018', 'ROM', 4, 0, 'FRO', 'Italian Serie A'), ('30 Jan 2016', 'ROM', 3, 1, 'FRO', 'Italian Serie A')]

TBC_RAW = """
    
    
    
    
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
{_share.head("seriea")}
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
{_share.bar("seriea")}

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
</script>
{_share.script("seriea")}
</body></html>"""
write("index.html", _share.finish(page, "seriea"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote seriea/seriea.ics, {len(CLUBS)} team feeds, index.html")
