"""Saudi Pro League auto-updating calendar.

Builds (in the repository root):
  spl.ics  all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (Saudi time (AST, UTC+3))

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import share as _share
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "spl")
SITE = "sultan-gaming.github.io/football-calendars/spl"
LONDON = ZoneInfo("Asia/Riyadh")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "HIL": "Al Hilal",
    "NSR": "Al Nassr",
    "QAD": "Al Qadsiah",
    "AHL": "Al Ahli",
    "ITT": "Al Ittihad",
    "NEO": "Neom SC",
    "ETT": "Al Ettifaq",
    "KHO": "Al Kholood",
    "SHB": "Al Shabab",
    "DIR": "Al Diriyah",
    "KHA": "Al Khaleej",
    "FAY": "Al Fayha",
    "FAI": "Al Faisaly",
    "HAZ": "Al Hazem",
    "RIY": "Al Riyadh",
    "TAA": "Al Taawoun",
    "FAT": "Al Fateh",
    "ABH": "Abha",
}
CITY = {
    "HIL": "Kingdom Arena, Riyadh",
    "NSR": "Al-Awwal Park, Riyadh",
    "QAD": "Prince Saud bin Jalawi Stadium, Khobar",
    "AHL": "King Abdullah Sports City, Jeddah",
    "ITT": "King Abdullah Sports City, Jeddah",
    "NEO": "Neom",
    "ETT": "EGO Stadium, Dammam",
    "KHO": "Al Hazem Club Stadium, Ar Rass",
    "SHB": "Al Shabab Club Stadium, Riyadh",
    "DIR": "Diriyah",
    "KHA": "Prince Mohamed bin Fahd Stadium, Dammam",
    "FAY": "Al Majma'ah Sports City, Al Majma'ah",
    "FAI": "Al Majma'ah Sports City, Harmah",
    "HAZ": "Al Hazem Club Stadium, Ar Rass",
    "RIY": "Prince Faisal bin Fahd Stadium, Riyadh",
    "TAA": "King Abdullah Sport City, Buraidah",
    "FAT": "Prince Abdullah bin Jalawi Stadium, Al-Hasa",
    "ABH": "Prince Sultan bin Abdul Aziz Stadium, Abha",
}  # home ground (event location)
COLOUR = {
    "HIL": "💙🤍",
    "NSR": "💛💙",
    "QAD": "❤️💛",
    "AHL": "💚🤍",
    "ITT": "💛🖤",
    "NEO": "💙🖤",
    "ETT": "💚❤️",
    "KHO": "❤️🖤",
    "SHB": "🤍🖤",
    "DIR": "🤍💛",
    "KHA": "💚💛",
    "FAY": "🧡💙",
    "FAI": "🤎💛",
    "HAZ": "🧡🖤",
    "RIY": "🤍❤️",
    "TAA": "💛💙",
    "FAT": "💙🤍",
    "ABH": "💚🤍",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official Saudi Pro League table
AS_OF = "21 Dec 2026, after ITT 4-4 SHB"
TABLE = {
    "HIL": (1, 16, 14, 1, 1, 33, 43),
    "NSR": (2, 16, 13, 1, 2, 20, 40),
    "QAD": (3, 16, 12, 1, 3, 27, 37),
    "AHL": (4, 16, 11, 1, 4, 16, 34),
    "ITT": (5, 16, 9, 6, 1, 13, 33),
    "SHB": (6, 16, 6, 6, 4, 8, 24),
    "NEO": (7, 16, 7, 2, 7, 3, 23),
    "KHO": (8, 16, 6, 5, 5, -5, 23),
    "ETT": (9, 16, 6, 4, 6, -3, 22),
    "DIR": (10, 16, 5, 5, 6, -2, 20),
    "KHA": (11, 16, 3, 7, 6, -12, 16),
    "FAY": (12, 16, 3, 6, 7, -6, 15),
    "FAI": (13, 16, 3, 5, 8, -12, 14),
    "HAZ": (14, 16, 3, 4, 9, -9, 13),
    "RIY": (15, 16, 3, 4, 9, -25, 13),
    "TAA": (16, 16, 2, 6, 8, -13, 12),
    "FAT": (17, 16, 2, 3, 11, -18, 9),
    "ABH": (18, 16, 0, 5, 11, -15, 5),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2026-12-15", "15:50", "HAZ", "QAD", 16),
    ("2026-12-15", "18:30", "AHL", "ETT", 16),
    ("2026-12-16", "15:30", "FAT", "KHO", 16),
    ("2026-12-16", "15:45", "SHB", "NEO", 16),
    ("2026-12-16", "18:30", "FAY", "NSR", 16),
    ("2026-12-17", "15:45", "RIY", "ITT", 16),
    ("2026-12-17", "18:30", "HIL", "ABH", 16),
    ("2026-12-18", "14:00", "KHA", "DIR", 16),
    ("2026-12-18", "18:30", "TAA", "FAI", 16),
    ("2026-12-21", "14:45", "RIY", "HIL", 15),
    ("2026-12-21", "17:00", "ITT", "SHB", 15),
    ("2026-12-31", "13:10", "ETT", "FAY", 17),
    ("2026-12-31", "15:10", "KHO", "HAZ", 17),
    ("2026-12-31", "17:00", "ITT", "TAA", 17),
    ("2027-01-01", "12:50", "ABH", "FAT", 17),
    ("2027-01-01", "14:00", "NEO", "AHL", 17),
    ("2027-01-01", "16:30", "NSR", "HIL", 17),
    ("2027-01-02", "13:30", "FAI", "RIY", 17),
    ("2027-01-02", "14:55", "DIR", "SHB", 17),
    ("2027-01-02", "16:30", "QAD", "KHA", 17),
    ("2027-01-07", "13:35", "FAY", "NEO", 18),
    ("2027-01-07", "15:10", "KHO", "ITT", 18),
    ("2027-01-07", "16:30", "FAT", "NSR", 18),
    ("2027-01-08", "13:35", "FAI", "HIL", 18),
    ("2027-01-08", "14:45", "KHA", "TAA", 18),
    ("2027-01-08", "17:00", "AHL", "DIR", 18),
    ("2027-01-09", "12:30", "HAZ", "ABH", 18),
    ("2027-01-09", "15:00", "RIY", "ETT", 18),
    ("2027-01-09", "16:30", "QAD", "SHB", 18),
    ("2027-01-14", "13:00", "ABH", "AHL", 19),
    ("2027-01-14", "15:05", "SHB", "KHA", 19),
    ("2027-01-14", "16:30", "ETT", "FAT", 19),
    ("2027-01-15", "12:40", "TAA", "KHO", 19),
    ("2027-01-15", "15:05", "NSR", "RIY", 19),
    ("2027-01-15", "17:00", "ITT", "QAD", 19),
    ("2027-01-16", "13:00", "NEO", "FAI", 19),
    ("2027-01-16", "15:05", "DIR", "HAZ", 19),
    ("2027-01-16", "16:30", "HIL", "FAY", 19),
    ("2027-01-22", "17:00", "AHL", "HIL", 20),
    ("2027-01-21", "14:55", "KHA", "ABH", 20),
    ("2027-01-21", "15:00", "FAT", "FAI", 20),
    ("2027-01-21", "16:30", "NSR", "ETT", 20),
    ("2027-01-22", "12:40", "FAY", "TAA", 20),
    ("2027-01-22", "15:20", "HAZ", "ITT", 20),
    ("2027-01-23", "12:40", "KHO", "DIR", 20),
    ("2027-01-23", "15:10", "RIY", "SHB", 20),
    ("2027-01-23", "16:30", "QAD", "NEO", 20),
    ("2027-01-28", "12:40", "FAI", "QAD", 21),
    ("2027-01-28", "15:15", "HIL", "KHA", 21),
    ("2027-01-28", "17:00", "AHL", "KHO", 21),
    ("2027-01-29", "12:40", "TAA", "NSR", 21),
    ("2027-01-29", "15:15", "SHB", "HAZ", 21),
    ("2027-01-29", "17:00", "ITT", "FAT", 21),
    ("2027-01-30", "13:15", "NEO", "RIY", 21),
    ("2027-01-30", "14:15", "ABH", "FAY", 21),
    ("2027-01-30", "16:30", "DIR", "ETT", 21),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-15', 'HAZ', 'QAD')] = ('15 Dec 2026, before HAZ vs QAD', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'NSR': (2, 15, 12, 1, 2, 18, 37), 'QAD': (3, 15, 11, 1, 3, 22, 34), 'AHL': (4, 15, 10, 1, 4, 14, 31), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'ETT': (7, 15, 6, 4, 5, -1, 22), 'KHO': (8, 15, 5, 5, 5, -6, 20), 'SHB': (9, 14, 5, 5, 4, 6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 15, 3, 4, 8, -4, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 15, 2, 3, 10, -17, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-15', 'HAZ', 'QAD')] = ('1-6', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 15, 10, 1, 4, 14, 31), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'ETT': (7, 15, 6, 4, 5, -1, 22), 'SHB': (8, 14, 5, 5, 4, 6, 20), 'KHO': (9, 15, 5, 5, 5, -6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 15, 2, 3, 10, -17, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-15', 'HAZ', 'QAD')] = {'ht': '1-3', 'goals': [(4, 'QAD', 'Julián Quiñones', ''), (6, 'QAD', 'Mateo Retegui', ''), (30, 'HAZ', 'Aboubacar Diakite', ''), (38, 'QAD', 'Julián Quiñones', ''), (64, 'QAD', 'Julián Quiñones', ''), (73, 'QAD', 'Nacho', ''), (76, 'QAD', 'Abdullah Al-Salem', '')], 'cards': [(24, 'QAD', 'Mohammed Al-Qahtani', 'Yellow')], 'subs': [(70, 'HAZ', 'Mohammed Turki Al Hamdani', 'Ahmed Al-Nakhli'), (70, 'QAD', 'Abdulmalik Al Jaber', 'Eyad Houssa'), (70, 'HAZ', 'Afimico Pululu', 'Abdulaziz Aldhuwayhi'), (70, 'QAD', 'Turki Al-Ammar', 'Sani Suleiman'), (75, 'QAD', 'Mahamadou Sangaré', 'Julián Quiñones'), (75, 'QAD', 'Abdullah Al-Salem', 'Mateo Retegui'), (78, 'HAZ', 'Mory Konaté', 'Aboubacar Bah'), (78, 'QAD', 'Abdulaziz Al-Aliwa', 'Julian Weigl'), (78, 'HAZ', 'Jaser Muneer Shleaah Ateeq', 'Amir Sayoud'), (82, 'HAZ', 'Khalid Faisal Hasan Abduljawad', 'Bonheur Mugisha')], 'stats': {'Possession %': (36, 64), 'Shots': (5, 16), 'On target': (2, 11), 'Corners': (3, 7), 'Fouls': (10, 7), 'Saves': (4, 1)}}
BEFORE[('2026-12-15', 'AHL', 'ETT')] = ('15 Dec 2026, before AHL vs ETT', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 15, 10, 1, 4, 14, 31), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'ETT': (7, 15, 6, 4, 5, -1, 22), 'SHB': (8, 14, 5, 5, 4, 6, 20), 'KHO': (9, 15, 5, 5, 5, -6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 15, 2, 3, 10, -17, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-15', 'AHL', 'ETT')] = ('3-1', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'ETT': (7, 16, 6, 4, 6, -3, 22), 'SHB': (8, 14, 5, 5, 4, 6, 20), 'KHO': (9, 15, 5, 5, 5, -6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 15, 2, 3, 10, -17, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-15', 'AHL', 'ETT')] = {'ht': '2-1', 'goals': [(19, 'AHL', 'Matheus Gonçalves', ''), (41, 'AHL', 'Galeno', ''), ('45+1', 'ETT', 'Jack Hendry', ''), ('90+2', 'AHL', 'Ivan Toney (pen)', '')], 'cards': [(43, 'AHL', 'Naif Masoud', 'Yellow'), (59, 'AHL', 'Eduard Spertsyan', 'Yellow'), (71, 'AHL', 'Merih Demiral', 'Yellow'), (83, 'ETT', 'Jack Hendry', 'Yellow'), ('90+1', 'ETT', 'Marek Rodák', 'Yellow'), ('90+3', 'AHL', 'Ivan Toney', 'Yellow')], 'subs': [(65, 'ETT', 'Turki Al Madani', 'Radhi Al-Otaibi'), (69, 'AHL', 'Mohammed Sulaiman', 'Roger Ibañez'), (69, 'AHL', 'Waheb Saleh', 'Naif Masoud'), (70, 'ETT', 'Sultan Ali Harun', 'Khalid Al-Ghannam'), (75, 'AHL', 'Feras Al-Brikan', 'Francisco Trincão'), (80, 'AHL', 'Saad Balobaid', 'Zakaria Al Hawsawi'), (80, 'ETT', 'Abdulelah Hawsawi', 'Ondrej Duda'), (81, 'ETT', 'Wafi Sheikh Sharif Mohamed', 'Yasir Shammari')], 'stats': {'Possession %': (49, 51), 'Shots': (27, 6), 'On target': (12, 3), 'Corners': (7, 1), 'Fouls': (14, 5), 'Saves': (2, 9)}}
BEFORE[('2026-12-16', 'FAT', 'KHO')] = ('16 Dec 2026, before FAT vs KHO', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'ETT': (7, 16, 6, 4, 6, -3, 22), 'SHB': (8, 14, 5, 5, 4, 6, 20), 'KHO': (9, 15, 5, 5, 5, -6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 15, 2, 3, 10, -17, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-16', 'FAT', 'KHO')] = ('1-2', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'KHO': (7, 16, 6, 5, 5, -5, 23), 'ETT': (8, 16, 6, 4, 6, -3, 22), 'SHB': (9, 14, 5, 5, 4, 6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-16', 'FAT', 'KHO')] = {'ht': '1-0', 'goals': [(35, 'FAT', 'Lukás Haraslín', ''), (71, 'KHO', 'Guga', ''), (89, 'KHO', 'Coba da Costa', '')], 'cards': [(19, 'KHO', 'Sultan Al-Shehri', 'Yellow'), (51, 'KHO', 'Coba da Costa', 'Yellow'), (69, 'FAT', 'Mohammed Al-Sahihi', 'Yellow'), (85, 'KHO', 'Mansour Camara', 'Yellow'), (86, 'FAT', 'Faisal Al Abdulwahed', 'Yellow'), ('90+5', 'FAT', 'Faisal Al Abdulwahed', 'Red'), ('90+6', 'KHO', 'John Buckley', 'Yellow')], 'subs': [(45, 'KHO', 'Guga', 'Sultan Al-Shehri'), (45, 'FAT', 'Zaydou Youssef', 'Abdulaziz Al Fawaz'), (45, 'FAT', 'Abdulelah Al Khaibari', 'Muntathir Al Shaqaq'), (63, 'FAT', 'Mohammed Al-Sahihi', 'Hossam Essadak'), (79, 'FAT', 'Faisal Al Abdulwahed', 'Lukás Haraslín'), (88, 'KHO', 'Julien Domingues', 'Muhammad Sawan'), ('90+5', 'FAT', 'Saad Al-Shurafa', 'Abdulaziz Anwar Abdulrahman Al Suwailem')], 'stats': {'Possession %': (36, 64), 'Shots': (7, 16), 'On target': (3, 4), 'Corners': (7, 9), 'Fouls': (20, 11), 'Saves': (3, 2)}, 'attendance': '6,120'}
BEFORE[('2026-12-16', 'SHB', 'NEO')] = ('16 Dec 2026, before SHB vs NEO', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'NEO': (6, 15, 7, 2, 6, 5, 23), 'KHO': (7, 16, 6, 5, 5, -5, 23), 'ETT': (8, 16, 6, 4, 6, -3, 22), 'SHB': (9, 14, 5, 5, 4, 6, 20), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-16', 'SHB', 'NEO')] = ('4-2', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-16', 'SHB', 'NEO')] = {'ht': '0-1', 'goals': [(42, 'NEO', 'Mohannad Abu Taha', ''), (57, 'SHB', 'Roger Martínez', ''), (66, 'SHB', 'Yannick Carrasco (pen)', ''), (73, 'NEO', 'Saïd Benrahma (pen)', ''), (83, 'SHB', 'Thomas Partey', ''), (86, 'SHB', 'Yacine Adli', '')], 'cards': [(10, 'NEO', 'Abdulmalik Al Oyayari', 'Yellow'), (59, 'NEO', 'Faisal Al-Ghamdi', 'Yellow'), (60, 'NEO', 'Valentin Vada', 'Yellow')], 'subs': [(58, 'SHB', 'Mohammed Al Thani', 'Abdullah Al Hawsawi'), (67, 'NEO', 'Alexandre Lacazette', 'Haroune Camara'), (67, 'NEO', 'Abbas Al Hassan', 'Faisal Al-Ghamdi'), (67, 'NEO', 'Ahmed Al Anazi', 'Islam Hawsawi'), (75, 'SHB', 'Thomas Partey', 'Ricardo Mathias'), (87, 'NEO', 'Abdulaziz Al Othman', 'Georgios Masouras'), (90, 'SHB', 'Awad Al Nashri', 'Yacine Adli'), (90, 'SHB', 'Abdullah Saeed', 'Daniel Podence')], 'stats': {'Possession %': (59, 41), 'Shots': (24, 7), 'On target': (11, 4), 'Corners': (4, 1), 'Fouls': (10, 10), 'Saves': (2, 6)}, 'attendance': '4,107'}
BEFORE[('2026-12-16', 'FAY', 'NSR')] = ('16 Dec 2026, before FAY vs NSR', {'HIL': (1, 14, 12, 1, 1, 28, 37), 'QAD': (2, 16, 12, 1, 3, 27, 37), 'NSR': (3, 15, 12, 1, 2, 18, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 15, 3, 6, 6, -4, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-16', 'FAY', 'NSR')] = ('2-4', {'NSR': (1, 16, 13, 1, 2, 20, 40), 'HIL': (2, 14, 12, 1, 1, 28, 37), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-16', 'FAY', 'NSR')] = {'ht': '1-2', 'goals': [(8, 'NSR', 'Mohamed Simakan', ''), (35, 'NSR', 'Samú Costa', ''), ('45+1', 'FAY', 'Lázaro', ''), (66, 'NSR', 'Cristiano Ronaldo', ''), (73, 'FAY', 'Alfa Semedo', ''), (82, 'NSR', 'Cristiano Ronaldo', '')], 'cards': [(57, 'FAY', 'Alfa Semedo', 'Yellow'), (78, 'FAY', 'Mohammed Al Baqawi', 'Yellow')], 'subs': [(36, 'NSR', 'Aiman Yahya', 'Nader Al Sharari'), (78, 'NSR', 'Abdullah Al-Hamdan', 'Ângelo Gabriel'), (81, 'FAY', 'Nawaf Al-Harthi', 'Ali Al Hussain'), (86, 'NSR', 'Sami Al-Najei', 'João Félix'), (86, 'NSR', 'Abdullah Al-Khaibari', 'Samú Costa'), (86, 'NSR', 'Abdulrahman Ghareeb', 'Rakan Al Ghamdi')], 'stats': {'Possession %': (40, 60), 'Shots': (8, 21), 'On target': (3, 9), 'Corners': (2, 17), 'Fouls': (6, 9), 'Saves': (5, 1)}}
BEFORE[('2026-12-17', 'RIY', 'ITT')] = ('17 Dec 2026, before RIY vs ITT', {'NSR': (1, 16, 13, 1, 2, 20, 40), 'HIL': (2, 14, 12, 1, 1, 28, 37), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 14, 8, 5, 1, 11, 29), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 14, 3, 4, 7, -19, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-17', 'RIY', 'ITT')] = ('0-2', {'NSR': (1, 16, 13, 1, 2, 20, 40), 'HIL': (2, 14, 12, 1, 1, 28, 37), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
DETAILS[('2026-12-17', 'RIY', 'ITT')] = {'ht': '0-2', 'goals': [(11, 'ITT', 'Youssef En-Nesyri', ''), (23, 'ITT', 'Youssef En-Nesyri', '')], 'cards': [(15, 'RIY', 'Trézéguet', 'Red'), (74, 'ITT', 'Dion Lopy', 'Yellow'), (79, 'ITT', 'George Ilenikhena', 'Yellow'), (83, 'RIY', 'Hussain Salem', 'Yellow'), (89, 'RIY', 'Bernard Mensah', 'Yellow')], 'subs': [(45, 'RIY', 'Sultan Alessa', 'Awad Dahal'), (68, 'ITT', 'Ahmed Al-Julaydan', 'Muhannad Al-Shanqiti'), (68, 'ITT', 'George Ilenikhena', 'Youssef En-Nesyri'), (68, 'RIY', 'Fahad Al Jayzani', 'Teddy Okou'), (79, 'ITT', 'Ahmed Al Ghamdi', 'Mukhtar Ali'), (79, 'ITT', 'Suhaib Al Hawsawi', 'Marwan Al-Sahafi'), (85, 'ITT', 'Saleh Al-Shehri', 'Houssem Aouar'), (87, 'RIY', 'Battal Al Harthi', 'Leandro Antunes'), (87, 'RIY', 'Sulaiman Hazazi', 'Hussain Al Shurafaa')], 'stats': {'Possession %': (28, 72), 'Shots': (6, 14), 'On target': (2, 5), 'Corners': (1, 5), 'Fouls': (14, 15), 'Saves': (3, 3)}, 'attendance': '4,359'}
BEFORE[('2026-12-17', 'HIL', 'ABH')] = ('17 Dec 2026, before HIL vs ABH', {'NSR': (1, 16, 13, 1, 2, 20, 40), 'HIL': (2, 14, 12, 1, 1, 28, 37), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 15, 0, 5, 10, -14, 5)})
RESULTS[('2026-12-17', 'HIL', 'ABH')] = ('1-0', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
DETAILS[('2026-12-17', 'HIL', 'ABH')] = {'ht': '0-0', 'goals': [(88, 'HIL', 'Sergej Milinkovic-Savic', '')], 'cards': [(24, 'ABH', 'Mateo Borrell', 'Yellow'), (70, 'ABH', 'Faisal Al Sibyani', 'Yellow')], 'subs': [(45, 'ABH', 'Faisal Al Sibyani', 'Mateo Borrell'), (59, 'HIL', 'Crysencio Summerville', 'Salem Al-Dawsari'), (69, 'HIL', 'Sultan Mandash', 'Hassan Al-Tambakti'), (72, 'ABH', 'Feras Al Ghamdi', 'Abdullah Al Fahad'), (80, 'ABH', 'Abdulkarim Darisi', 'Alimani Gory'), (86, 'HIL', 'Mohamed Kanno', 'Nasser Al-Dawsari'), (89, 'ABH', 'Amar Al Yuhaybi', 'Michy Batshuayi')], 'stats': {'Possession %': (66, 34), 'Shots': (22, 1), 'On target': (5, 0), 'Corners': (4, 1), 'Fouls': (3, 10), 'Saves': (0, 4)}}
BEFORE[('2026-12-18', 'KHA', 'DIR')] = ('18 Dec 2026, before KHA vs DIR', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 15, 4, 5, 6, -6, 17), 'KHA': (11, 15, 3, 7, 5, -8, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
RESULTS[('2026-12-18', 'KHA', 'DIR')] = ('1-5', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
DETAILS[('2026-12-18', 'KHA', 'DIR')] = {'ht': '0-3', 'goals': [(2, 'DIR', 'Enzo Millot', ''), (37, 'DIR', 'Darwin Núñez', ''), (39, 'DIR', 'Darwin Núñez', ''), (53, 'KHA', 'Joshua King', ''), (59, 'DIR', 'Idrissa Gueye', ''), (64, 'DIR', 'Darwin Núñez', '')], 'cards': [(4, 'KHA', 'Ahmad Asiri', 'Yellow'), (15, 'KHA', 'Majed Kanabah', 'Red'), (17, 'DIR', 'Enzo Millot', 'Yellow'), (31, 'KHA', 'Joshua King', 'Yellow'), (67, 'KHA', 'Mateo Benegas', 'Yellow'), (74, 'KHA', 'Mansour Hamzi', 'Yellow')], 'subs': [(45, 'KHA', 'Mateo Benegas', 'Musa Barrow'), (70, 'DIR', 'Hussain Al-Qahtani', 'Sultan Al Farhan'), (70, 'DIR', 'Abdulelah Al-Malki', 'Idrissa Gueye'), (70, 'KHA', 'Abdoulie Mboge', 'Fawaz Al Saqour'), (75, 'DIR', 'Meshari Al Nemer', 'Darwin Núñez'), (76, 'DIR', 'Clayton Diandy', 'Adil Boulbina'), (80, 'KHA', 'Thamer Al Khaibri', 'Angelo Fulgini'), (80, 'KHA', 'Hussain Ahmed Al Issa', 'Joshua King'), (82, 'DIR', 'Abdullah Al Zaid', 'Enzo Millot')]}
BEFORE[('2026-12-18', 'TAA', 'FAI')] = ('18 Dec 2026, before TAA vs FAI', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 15, 3, 5, 7, -10, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 15, 1, 6, 8, -15, 9), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
RESULTS[('2026-12-18', 'TAA', 'FAI')] = ('2-0', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 16, 3, 5, 8, -12, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 16, 2, 6, 8, -13, 12), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
DETAILS[('2026-12-18', 'TAA', 'FAI')] = {'ht': '1-0', 'goals': [(45, 'TAA', 'Younes El Bahraoui', ''), (49, 'TAA', 'Younes El Bahraoui', '')], 'cards': [(12, 'FAI', 'Jaime Seoane', 'Yellow'), (15, 'TAA', 'Faris Al Ghamdi', 'Yellow'), (51, 'TAA', 'Parfait Guiagon', 'Yellow'), (52, 'TAA', 'Mohammed Al Hurayji', 'Red')], 'subs': [(26, 'FAI', 'Abdullah Almogren', 'Christian Bassogog'), (26, 'FAI', 'Abdullah Subayt', 'Andrei Girotto'), (58, 'TAA', 'Nasser Al Haleel', 'Parfait Guiagon'), (76, 'FAI', 'Yousef Al Shammari', 'Abdulaziz Al-Bishi'), (76, 'FAI', 'Abdulrahman Al Sharif', 'Jaime Seoane'), (79, 'TAA', 'Marin Petkov', 'Mohammed Al Kuwaykibi'), (83, 'FAI', 'Hussain Al Zarie', 'Mohammed Al-Shanqiti'), (87, 'TAA', 'Nedim Bajrami', 'Younes El Bahraoui')], 'stats': {'Possession %': (44, 56), 'Shots': (9, 18), 'On target': (3, 3), 'Corners': (4, 7), 'Fouls': (18, 7), 'Saves': (3, 1)}}
BEFORE[('2026-12-21', 'RIY', 'HIL')] = ('21 Dec 2026, before RIY vs HIL', {'HIL': (1, 15, 13, 1, 1, 29, 40), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 16, 3, 5, 8, -12, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 15, 3, 4, 8, -21, 13), 'TAA': (16, 16, 2, 6, 8, -13, 12), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
RESULTS[('2026-12-21', 'RIY', 'HIL')] = ('0-4', {'HIL': (1, 16, 14, 1, 1, 33, 43), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 16, 3, 5, 8, -12, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 16, 3, 4, 9, -25, 13), 'TAA': (16, 16, 2, 6, 8, -13, 12), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
DETAILS[('2026-12-21', 'RIY', 'HIL')] = {'ht': '0-3', 'goals': [(26, 'HIL', 'Mohamed Kanno', ''), (43, 'HIL', 'Gabriel Martinelli', ''), ('45+1', 'HIL', 'Ollie Watkins', ''), (60, 'HIL', 'Theo Hernández', '')], 'cards': [(37, 'RIY', 'Abdul Keita', 'Yellow'), (67, 'HIL', 'Gabriel Martinelli', 'Yellow'), (82, 'HIL', 'Mohamed Kanno', 'Yellow'), (86, 'HIL', 'Mohammed Al-Owais', 'Yellow')], 'subs': [(45, 'RIY', 'Hossam Majrashi', 'Abdul Keita'), (45, 'HIL', 'Ali Lajami', 'Hassan Al-Tambakti'), (45, 'RIY', 'Essam Bahri', 'Hussain Al Shurafaa'), (45, 'RIY', 'Sultan Alessa', 'Teddy Okou'), (72, 'HIL', 'Hamad Al-Yami', 'Mohammed Mahzari'), (72, 'HIL', 'Mohammed Al-Owais', 'Yassine Bounou'), (72, 'HIL', 'Moteb Al-Harbi', 'Theo Hernández'), (81, 'HIL', 'Sabri Abdu Dahal', 'Gabriel Martinelli'), (81, 'RIY', 'Abdulilah Al Tale', 'Awad Dahal'), (87, 'RIY', 'Battal Al Harthi', 'Leandro Antunes')], 'stats': {'Possession %': (34, 66), 'Shots': (5, 30), 'On target': (3, 13), 'Corners': (0, 9), 'Fouls': (11, 11), 'Saves': (9, 3)}}
BEFORE[('2026-12-21', 'ITT', 'SHB')] = ('21 Dec 2026, before ITT vs SHB', {'HIL': (1, 16, 14, 1, 1, 33, 43), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 15, 9, 5, 1, 13, 32), 'SHB': (6, 15, 6, 5, 4, 8, 23), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 16, 3, 5, 8, -12, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 16, 3, 4, 9, -25, 13), 'TAA': (16, 16, 2, 6, 8, -13, 12), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
RESULTS[('2026-12-21', 'ITT', 'SHB')] = ('4-4', {'HIL': (1, 16, 14, 1, 1, 33, 43), 'NSR': (2, 16, 13, 1, 2, 20, 40), 'QAD': (3, 16, 12, 1, 3, 27, 37), 'AHL': (4, 16, 11, 1, 4, 16, 34), 'ITT': (5, 16, 9, 6, 1, 13, 33), 'SHB': (6, 16, 6, 6, 4, 8, 24), 'NEO': (7, 16, 7, 2, 7, 3, 23), 'KHO': (8, 16, 6, 5, 5, -5, 23), 'ETT': (9, 16, 6, 4, 6, -3, 22), 'DIR': (10, 16, 5, 5, 6, -2, 20), 'KHA': (11, 16, 3, 7, 6, -12, 16), 'FAY': (12, 16, 3, 6, 7, -6, 15), 'FAI': (13, 16, 3, 5, 8, -12, 14), 'HAZ': (14, 16, 3, 4, 9, -9, 13), 'RIY': (15, 16, 3, 4, 9, -25, 13), 'TAA': (16, 16, 2, 6, 8, -13, 12), 'FAT': (17, 16, 2, 3, 11, -18, 9), 'ABH': (18, 16, 0, 5, 11, -15, 5)})
DETAILS[('2026-12-21', 'ITT', 'SHB')] = {'ht': '2-3', 'goals': [(4, 'SHB', 'Josh Brownhill', ''), (13, 'ITT', 'Steven Bergwijn', ''), (29, 'SHB', 'Yannick Carrasco (pen)', ''), (32, 'ITT', 'Youssef En-Nesyri', ''), (44, 'SHB', 'Roger Martínez', ''), (88, 'ITT', 'Saleh Al-Shehri', ''), (90, 'SHB', 'Yannick Carrasco', ''), ('90+4', 'ITT', 'George Ilenikhena', '')], 'cards': [(40, 'SHB', 'Josh Brownhill', 'Yellow'), (61, 'ITT', 'Steven Bergwijn', 'Yellow'), (75, 'SHB', 'Abdullah Al Hawsawi', 'Yellow'), ('90+2', 'SHB', 'Ricardo Mathias', 'Yellow')], 'subs': [(61, 'ITT', 'George Ilenikhena', 'Houssem Aouar'), (61, 'ITT', 'Ahmed Al Ghamdi', 'Marwan Al-Sahafi'), (67, 'SHB', 'Ricardo Mathias', 'Roger Martínez'), (76, 'SHB', 'Mohammed Al Thani', 'Yacine Adli'), (76, 'SHB', 'Hammam Al-Hammami', 'Daniel Podence'), (78, 'ITT', 'Ahmed Al-Julaydan', 'Muhannad Al-Shanqiti'), (82, 'ITT', 'Saleh Al-Shehri', 'Richard Ríos'), (82, 'ITT', 'Muath', 'Abdi Faris'), (86, 'SHB', 'Awad Al Nashri', 'Abdullah Al Hawsawi'), (86, 'SHB', 'Sultan', 'Dhari Al Anazi')], 'stats': {'Possession %': (46, 54), 'Shots': (17, 17), 'On target': (10, 5), 'Corners': (4, 3), 'Fouls': (17, 15), 'Saves': (1, 6)}}
H2H[frozenset({'ABH', 'FAT'})] = [('07 Apr 2024', 'ABH', 2, 1, 'FAT', 'Saudi Pro League'), ('20 Oct 2023', 'FAT', 4, 1, 'ABH', 'Saudi Pro League'), ('10 Mar 2023', 'ABH', 2, 2, 'FAT', 'Saudi Pro League'), ('02 Oct 2022', 'FAT', 3, 0, 'ABH', 'Saudi Pro League')]
H2H[frozenset({'DIR', 'SHB'})] = []
H2H[frozenset({'ETT', 'FAY'})] = [('13 Mar 2026', 'FAY', 1, 0, 'ETT', 'Saudi Pro League'), ('22 Nov 2025', 'ETT', 3, 2, 'FAY', 'Saudi Pro League'), ('15 Mar 2025', 'ETT', 0, 2, 'FAY', 'Saudi Pro League'), ('26 Oct 2024', 'FAY', 1, 1, 'ETT', 'Saudi Pro League'), ('03 May 2024', 'ETT', 1, 2, 'FAY', 'Saudi Pro League')]
H2H[frozenset({'FAI', 'RIY'})] = [('27 Jan 2023', 'FAI', 0, 1, 'RIY', 'Saudi First Division'), ('24 Aug 2022', 'RIY', 1, 2, 'FAI', 'Saudi First Division')]
H2H[frozenset({'ITT', 'SHB'})] = [('17 May 2026', 'SHB', 3, 2, 'ITT', 'Saudi Pro League'), ('27 Dec 2025', 'ITT', 2, 0, 'SHB', 'Saudi Pro League'), ('29 Nov 2025', 'ITT', 4, 1, 'SHB', "Saudi King's Cup"), ('20 May 2025', 'SHB', 2, 3, 'ITT', 'Saudi Pro League'), ('01 Apr 2025', 'ITT', 3, 2, 'SHB', "Saudi King's Cup")]
H2H[frozenset({'ITT', 'TAA'})] = [('29 Apr 2026', 'TAA', 0, 2, 'ITT', 'Saudi Pro League'), ('03 Jan 2026', 'ITT', 1, 0, 'TAA', 'Saudi Pro League'), ('06 Feb 2025', 'TAA', 1, 2, 'ITT', 'Saudi Pro League'), ('29 Aug 2024', 'ITT', 2, 1, 'TAA', 'Saudi Pro League'), ('05 Apr 2024', 'ITT', 0, 0, 'TAA', 'Saudi Pro League')]
H2H[frozenset({'KHO', 'HAZ'})] = [('12 Mar 2026', 'HAZ', 2, 1, 'KHO', 'Saudi Pro League'), ('21 Nov 2025', 'KHO', 1, 2, 'HAZ', 'Saudi Pro League')]
H2H[frozenset({'NEO', 'AHL'})] = [('24 Jan 2026', 'NEO', 0, 3, 'AHL', 'Saudi Pro League'), ('28 Aug 2025', 'AHL', 1, 0, 'NEO', 'Saudi Pro League')]
H2H[frozenset({'NSR', 'HIL'})] = [('12 May 2026', 'NSR', 1, 1, 'HIL', 'Saudi Pro League'), ('12 Jan 2026', 'HIL', 3, 1, 'NSR', 'Saudi Pro League'), ('04 Apr 2025', 'HIL', 1, 3, 'NSR', 'Saudi Pro League'), ('01 Nov 2024', 'NSR', 1, 1, 'HIL', 'Saudi Pro League'), ('31 May 2024', 'HIL', 1, 1, 'NSR', "Saudi King's Cup")]
H2H[frozenset({'QAD', 'KHA'})] = [('03 Feb 2026', 'KHA', 0, 1, 'QAD', 'Saudi Pro League'), ('19 Sep 2025', 'QAD', 2, 1, 'KHA', 'Saudi Pro League'), ('23 Apr 2025', 'KHA', 1, 1, 'QAD', 'Saudi Pro League'), ('29 Nov 2024', 'QAD', 1, 0, 'KHA', 'Saudi Pro League')]
H2H[frozenset({'RIY', 'HIL'})] = [('25 Jan 2026', 'RIY', 1, 1, 'HIL', 'Saudi Pro League'), ('29 Aug 2025', 'HIL', 2, 0, 'RIY', 'Saudi Pro League'), ('14 Feb 2025', 'HIL', 1, 1, 'RIY', 'Saudi Pro League'), ('14 Sep 2024', 'RIY', 0, 3, 'HIL', 'Saudi Pro League'), ('08 Mar 2024', 'RIY', 1, 3, 'HIL', 'Saudi Pro League')]

TBC_RAW = """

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
                + f"\n\nFull Saudi Pro League table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by the league (TV selections); the day may still move within the weekend. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - SPL (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Saudi Pro League//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Asia/Riyadh",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Saudi Pro League fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:spl-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("spl.ics", build_ics(ALL, "Saudi Pro League (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Saudi Pro League · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("⚽ Saudi Pro League calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Saudi Pro League {SEASON} calendar</title>
{_share.head("spl")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#006c35;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#3ccf7f;--pre:#262626}}}}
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
.tag.next{{background:#d9f3e4;color:#006c35}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><span class="cur">🇸🇦 Saudi Pro League</span><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇸🇦 Saudi Pro League {SEASON} calendar</h1>
<p class="sub">All times Saudi time (AST, UTC+3) · Updated {updated}</p>

<div class="box">
<p class="q">Which team's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("spl")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Saudi Pro League table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means the kick-off time hasn't been set for TV yet, and the date can still move.<br>Unofficial fan-made calendar, not affiliated with the Saudi Pro League or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('SPL ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('spl.ics', 'All Saudi Pro League matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('spl_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('spl_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("spl")}
</body></html>"""
write("index.html", _share.finish(page, "spl"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote spl/spl.ics, {len(CLUBS)} team feeds, index.html")
