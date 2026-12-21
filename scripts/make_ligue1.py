"""Ligue 1 auto-updating calendar.

Builds (in the repository root):
  ligue1.ics  all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (French time (CET/CEST))

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import share as _share
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ligue1")
SITE = "sultan-gaming.github.io/football-calendars/ligue1"
LONDON = ZoneInfo("Europe/Paris")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "PSG": "Paris Saint-Germain",
    "OM": "Olympique de Marseille",
    "PFC": "Paris FC",
    "OL": "Olympique Lyonnais",
    "ASM": "AS Monaco",
    "LIL": "Lille",
    "BRE": "Stade Brestois",
    "RCL": "RC Lens",
    "NIC": "OGC Nice",
    "REN": "Stade Rennais",
    "LOR": "FC Lorient",
    "TFC": "Toulouse FC",
    "LMA": "Le Mans FC",
    "TRO": "ESTAC Troyes",
    "STR": "RC Strasbourg",
    "AUX": "AJ Auxerre",
    "ANG": "Angers SCO",
    "HAC": "Le Havre AC",
}
CITY = {
    "PSG": "Parc des Princes, Paris",
    "OM": "Vélodrome, Marseille",
    "PFC": "Stade Jean-Bouin, Paris",
    "OL": "Groupama Stadium, Lyon",
    "ASM": "Stade Louis II, Monaco",
    "LIL": "Stade Pierre-Mauroy, Lille",
    "BRE": "Stade Francis-Le Blé, Brest",
    "RCL": "Stade Bollaert-Delelis, Lens",
    "NIC": "Allianz Riviera, Nice",
    "REN": "Roazhon Park, Rennes",
    "LOR": "Stade du Moustoir, Lorient",
    "TFC": "Stadium de Toulouse, Toulouse",
    "LMA": "MMArena, Le Mans",
    "TRO": "Stade de l'Aube, Troyes",
    "STR": "Stade de la Meinau, Strasbourg",
    "AUX": "Stade de l'Abbé-Deschamps, Auxerre",
    "ANG": "Stade Raymond-Kopa, Angers",
    "HAC": "Stade Océane, Le Havre",
}  # home ground (event location)
COLOUR = {
    "PSG": "💙❤️",
    "OM": "🤍🩵",
    "PFC": "💙🩵",
    "OL": "🤍❤️",
    "ASM": "❤️🤍",
    "LIL": "❤️💙",
    "BRE": "❤️❤️",
    "RCL": "❤️💛",
    "NIC": "🖤❤️",
    "REN": "❤️🖤",
    "LOR": "🧡🖤",
    "TFC": "💜🤍",
    "LMA": "💛❤️",
    "TRO": "💙🤍",
    "STR": "💙💙",
    "AUX": "🤍💙",
    "ANG": "🖤🤍",
    "HAC": "🩵💙",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official Ligue 1 table
AS_OF = "13 Dec 2026, after OL 1-2 OM"
TABLE = {
    "PSG": (1, 14, 11, 2, 1, 19, 35),
    "OM": (2, 14, 9, 0, 5, 11, 27),
    "PFC": (3, 14, 7, 3, 4, 8, 24),
    "OL": (4, 14, 7, 2, 5, 5, 23),
    "ASM": (5, 14, 6, 5, 3, 3, 23),
    "REN": (6, 14, 7, 2, 5, 2, 23),
    "LIL": (7, 14, 6, 4, 4, 3, 22),
    "LOR": (8, 14, 6, 4, 4, 3, 22),
    "BRE": (9, 14, 6, 3, 5, 6, 21),
    "RCL": (10, 14, 6, 2, 6, 5, 20),
    "NIC": (11, 14, 6, 2, 6, 3, 20),
    "TFC": (12, 14, 4, 6, 4, 0, 18),
    "LMA": (13, 14, 3, 6, 5, -7, 15),
    "TRO": (14, 14, 4, 2, 8, -11, 14),
    "STR": (15, 14, 4, 1, 9, -6, 13),
    "AUX": (16, 14, 3, 4, 7, -13, 13),
    "ANG": (17, 14, 3, 2, 9, -17, 11),
    "HAC": (18, 14, 2, 2, 10, -14, 8),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until the league sets the time.
FIX = [
    ("2027-02-28", "19:45", "PSG", "RCL", 22),
    ("2027-02-07", "19:45", "PSG", "OM", 19),
    ("2026-12-13", "14:00", "LOR", "LIL", 14),
    ("2026-12-13", "16:15", "REN", "ASM", 14),
    ("2026-12-13", "19:45", "OL", "OM", 14),
    ("2027-01-02", "16:00", "BRE", "OM", 15),
    ("2027-01-02", "20:00", "LOR", "AUX", 15),
    ("2027-01-02", "20:00", "ASM", "NIC", 15),
    ("2027-01-02", "20:00", "TFC", "ANG", 15),
    ("2027-01-02", "20:00", "TRO", "REN", 15),
    ("2027-01-03", "14:00", "LMA", "OL", 15),
    ("2027-01-03", "16:15", "LIL", "STR", 15),
    ("2027-01-03", "16:15", "PFC", "HAC", 15),
    ("2027-01-03", "19:45", "RCL", "PSG", 15),
    ("2027-01-15", "19:45", "OM", "LIL", 16),
    ("2027-01-16", "16:15", "ANG", "PSG", 16),
    ("2027-01-16", "19:45", "AUX", "TRO", 16),
    ("2027-01-16", "19:45", "NIC", "HAC", 16),
    ("2027-01-16", "19:45", "REN", "RCL", 16),
    ("2027-01-16", "19:45", "STR", "LMA", 16),
    ("2027-01-17", "14:00", "PFC", "TFC", 16),
    ("2027-01-17", "16:15", "ASM", "BRE", 16),
    ("2027-01-17", "19:45", "OL", "LOR", 16),
    ("2027-01-22", "19:45", "TRO", "ASM", 17),
    ("2027-01-23", "16:15", "LIL", "PFC", 17),
    ("2027-01-23", "19:45", "LMA", "ANG", 17),
    ("2027-01-23", "19:45", "RCL", "BRE", 17),
    ("2027-01-23", "19:45", "PSG", "AUX", 17),
    ("2027-01-23", "19:45", "TFC", "NIC", 17),
    ("2027-01-24", "14:00", "HAC", "REN", 17),
    ("2027-01-24", "16:15", "LOR", "OM", 17),
    ("2027-01-24", "19:45", "STR", "OL", 17),
    ("2027-01-29", "19:45", "BRE", "STR", 18),
    ("2027-01-30", "16:15", "ASM", "PSG", 18),
    ("2027-01-30", "19:45", "ANG", "HAC", 18),
    ("2027-01-30", "19:45", "LMA", "NIC", 18),
    ("2027-01-30", "19:45", "PFC", "AUX", 18),
    ("2027-01-30", "19:45", "TFC", "RCL", 18),
    ("2027-01-31", "14:00", "REN", "LOR", 18),
    ("2027-01-31", "16:15", "OM", "TRO", 18),
    ("2027-01-31", "19:45", "OL", "LIL", 18),
    ("2027-03-21", "19:45", "OM", "OL", 25),
    ("2027-05-09", "18:45", "OL", "PSG", 31),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-13', 'LOR', 'LIL')] = ('13 Dec 2026, before LOR vs LIL', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 13, 8, 0, 5, 10, 24), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 13, 7, 2, 4, 6, 23), 'ASM': (5, 13, 6, 5, 2, 5, 23), 'LIL': (6, 13, 6, 4, 3, 5, 22), 'BRE': (7, 14, 6, 3, 5, 6, 21), 'RCL': (8, 14, 6, 2, 6, 5, 20), 'NIC': (9, 14, 6, 2, 6, 3, 20), 'REN': (10, 13, 6, 2, 5, 0, 20), 'LOR': (11, 13, 5, 4, 4, 1, 19), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
RESULTS[('2026-12-13', 'LOR', 'LIL')] = ('2-0', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 13, 8, 0, 5, 10, 24), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 13, 7, 2, 4, 6, 23), 'ASM': (5, 13, 6, 5, 2, 5, 23), 'LIL': (6, 14, 6, 4, 4, 3, 22), 'LOR': (7, 14, 6, 4, 4, 3, 22), 'BRE': (8, 14, 6, 3, 5, 6, 21), 'RCL': (9, 14, 6, 2, 6, 5, 20), 'NIC': (10, 14, 6, 2, 6, 3, 20), 'REN': (11, 13, 6, 2, 5, 0, 20), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
DETAILS[('2026-12-13', 'LOR', 'LIL')] = {'ht': '0-0', 'goals': [(84, 'LOR', 'Noah Mbamba', 'Tosin Aiyegun'), (90, 'LOR', 'Gabin Bernardeau (pen)', '')], 'cards': [(18, 'LIL', "Ngal'ayel Mukau", 'Red'), (73, 'LIL', 'Alexsandro', 'Yellow'), (87, 'LIL', 'Isaac Cossier', 'Yellow'), ('90+2', 'LOR', 'Gabin Bernardeau', 'Yellow')], 'subs': [(63, 'LOR', 'Isak Jensen', 'Souleymane Faye'), (63, 'LOR', 'Arsène Kouassi', 'Théo Le Bris'), (64, 'LIL', 'Gaetan Perrin', 'Soriba Diaoune'), (64, 'LIL', 'Dilane Bakwa', 'Hákon Haraldsson'), (74, 'LOR', 'Noah Mbamba', 'Jean-Victor Makengo'), (74, 'LOR', 'Gabin Bernardeau', 'Noah Cadiou'), (78, 'LIL', 'Olivier Giroud', 'Ayase Ueda'), (78, 'LIL', 'Romain Perraud', 'Calvin Verdonk'), (83, 'LOR', 'Tosin Aiyegun', 'Mamadou Koné'), (90, 'LIL', 'Osame Sahraoui', 'Nathan Ngoy')], 'stats': {'Possession %': (53, 47), 'Shots': (34, 7), 'On target': (10, 2), 'Corners': (8, 1), 'Fouls': (13, 6), 'Saves': (2, 8)}}
BEFORE[('2026-12-13', 'REN', 'ASM')] = ('13 Dec 2026, before REN vs ASM', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 13, 8, 0, 5, 10, 24), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 13, 7, 2, 4, 6, 23), 'ASM': (5, 13, 6, 5, 2, 5, 23), 'LIL': (6, 14, 6, 4, 4, 3, 22), 'LOR': (7, 14, 6, 4, 4, 3, 22), 'BRE': (8, 14, 6, 3, 5, 6, 21), 'RCL': (9, 14, 6, 2, 6, 5, 20), 'NIC': (10, 14, 6, 2, 6, 3, 20), 'REN': (11, 13, 6, 2, 5, 0, 20), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
RESULTS[('2026-12-13', 'REN', 'ASM')] = ('4-2', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 13, 8, 0, 5, 10, 24), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 13, 7, 2, 4, 6, 23), 'ASM': (5, 14, 6, 5, 3, 3, 23), 'REN': (6, 14, 7, 2, 5, 2, 23), 'LIL': (7, 14, 6, 4, 4, 3, 22), 'LOR': (8, 14, 6, 4, 4, 3, 22), 'BRE': (9, 14, 6, 3, 5, 6, 21), 'RCL': (10, 14, 6, 2, 6, 5, 20), 'NIC': (11, 14, 6, 2, 6, 3, 20), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
DETAILS[('2026-12-13', 'REN', 'ASM')] = {'ht': '2-1', 'goals': [(25, 'REN', 'Eliezer Mayenda', 'Mahamadou Nagida'), (29, 'ASM', 'Folarin Balogun', 'Matthis Abline'), ('45+3', 'REN', 'Esteban Lepaul', 'Mahamadou Nagida'), (67, 'ASM', 'Folarin Balogun', ''), (73, 'REN', 'Arnaud Nordin', 'Mahamadou Nagida'), (78, 'REN', 'Boulaye Dia', 'Esteban Lepaul')], 'cards': [(58, 'REN', 'Eliezer Mayenda', 'Yellow'), (66, 'REN', 'Adrien Thomasson', 'Yellow'), (80, 'ASM', 'Sadibou Sané', 'Yellow'), ('90+1', 'ASM', 'Edan Diop', 'Yellow')], 'subs': [(56, 'ASM', 'Stanis Idumbo', 'Lamine Camara'), (56, 'ASM', 'Názinho', 'Christian Mawissa'), (68, 'REN', 'Arnaud Nordin', 'Eliezer Mayenda'), (76, 'ASM', 'Ansu Fati', 'Matthis Abline'), (76, 'ASM', 'Mamadou Coulibaly', 'Takumi Minamino'), (81, 'REN', 'Elias Legendre', 'Boulaye Dia'), (84, 'ASM', 'Ilies Belmokhtar', 'Denis Zakaria'), (88, 'REN', 'Djaoui Cissé', 'Adrien Thomasson'), (88, 'REN', 'Issa Soumaré', 'Esteban Lepaul')], 'stats': {'Possession %': (57, 43), 'Shots': (30, 8), 'On target': (11, 5), 'Corners': (14, 3), 'Fouls': (13, 13), 'Saves': (3, 7)}, 'attendance': '27,167'}
BEFORE[('2026-12-13', 'OL', 'OM')] = ('13 Dec 2026, before OL vs OM', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 13, 8, 0, 5, 10, 24), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 13, 7, 2, 4, 6, 23), 'ASM': (5, 14, 6, 5, 3, 3, 23), 'REN': (6, 14, 7, 2, 5, 2, 23), 'LIL': (7, 14, 6, 4, 4, 3, 22), 'LOR': (8, 14, 6, 4, 4, 3, 22), 'BRE': (9, 14, 6, 3, 5, 6, 21), 'RCL': (10, 14, 6, 2, 6, 5, 20), 'NIC': (11, 14, 6, 2, 6, 3, 20), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
RESULTS[('2026-12-13', 'OL', 'OM')] = ('1-2', {'PSG': (1, 14, 11, 2, 1, 19, 35), 'OM': (2, 14, 9, 0, 5, 11, 27), 'PFC': (3, 14, 7, 3, 4, 8, 24), 'OL': (4, 14, 7, 2, 5, 5, 23), 'ASM': (5, 14, 6, 5, 3, 3, 23), 'REN': (6, 14, 7, 2, 5, 2, 23), 'LIL': (7, 14, 6, 4, 4, 3, 22), 'LOR': (8, 14, 6, 4, 4, 3, 22), 'BRE': (9, 14, 6, 3, 5, 6, 21), 'RCL': (10, 14, 6, 2, 6, 5, 20), 'NIC': (11, 14, 6, 2, 6, 3, 20), 'TFC': (12, 14, 4, 6, 4, 0, 18), 'LMA': (13, 14, 3, 6, 5, -7, 15), 'TRO': (14, 14, 4, 2, 8, -11, 14), 'STR': (15, 14, 4, 1, 9, -6, 13), 'AUX': (16, 14, 3, 4, 7, -13, 13), 'ANG': (17, 14, 3, 2, 9, -17, 11), 'HAC': (18, 14, 2, 2, 10, -14, 8)})
DETAILS[('2026-12-13', 'OL', 'OM')] = {'ht': '1-2', 'goals': [(18, 'OM', 'Amine Gouiri', 'Pierre-Emile Højbjerg'), (27, 'OL', 'Zachary Athekame', ''), (35, 'OM', 'Amine Gouiri (pen)', '')], 'cards': [(33, 'OL', 'Nicolás Tagliafico', 'Yellow')], 'subs': [(59, 'OL', 'Noah Nartey', 'Nicolás Tagliafico'), (65, 'OM', 'Alexi Koum', 'Ulisses Garcia'), (71, 'OL', 'Kail Boudache', 'Ernest Nuamah'), (71, 'OL', 'Ruben Kluivert', 'Felix Bacher'), (83, 'OL', 'Rémi Himbert', 'Khalis Merah'), (88, 'OM', 'Kelyann Bezahaf', 'Amine Harit')], 'stats': {'Possession %': (61, 39), 'Shots': (27, 6), 'On target': (7, 3), 'Corners': (11, 2), 'Fouls': (11, 13), 'Saves': (1, 6)}}
H2H[frozenset({'ASM', 'NIC'})] = [('08 Feb 2026', 'NIC', 0, 0, 'ASM', 'French Ligue 1'), ('05 Oct 2025', 'ASM', 2, 2, 'NIC', 'French Ligue 1'), ('29 Mar 2025', 'ASM', 2, 1, 'NIC', 'French Ligue 1'), ('27 Oct 2024', 'NIC', 2, 1, 'ASM', 'French Ligue 1'), ('11 Feb 2024', 'NIC', 2, 3, 'ASM', 'French Ligue 1')]
H2H[frozenset({'BRE', 'OM'})] = [('20 Feb 2026', 'BRE', 2, 0, 'OM', 'French Ligue 1'), ('08 Nov 2025', 'OM', 3, 0, 'BRE', 'French Ligue 1'), ('27 Apr 2025', 'OM', 4, 1, 'BRE', 'French Ligue 1'), ('17 Aug 2024', 'BRE', 1, 5, 'OM', 'French Ligue 1'), ('18 Feb 2024', 'BRE', 1, 0, 'OM', 'French Ligue 1')]
H2H[frozenset({'LIL', 'STR'})] = [('25 Jan 2026', 'LIL', 1, 4, 'STR', 'French Ligue 1'), ('09 Nov 2025', 'STR', 2, 0, 'LIL', 'French Ligue 1'), ('25 Jan 2025', 'STR', 2, 1, 'LIL', 'French Ligue 1'), ('21 Sep 2024', 'LIL', 3, 3, 'STR', 'French Ligue 1'), ('21 Apr 2024', 'LIL', 1, 0, 'STR', 'French Ligue 1')]
H2H[frozenset({'LMA', 'OL'})] = [('15 May 2010', 'OL', 2, 0, 'LMA', 'Ligue 1'), ('08 Aug 2009', 'LMA', 2, 2, 'OL', 'Ligue 1'), ('04 Apr 2009', 'LMA', 1, 3, 'OL', 'Ligue 1'), ('02 Nov 2008', 'OL', 2, 0, 'LMA', 'Ligue 1'), ('16 Feb 2008', 'LMA', 1, 0, 'OL', 'Ligue 1')]
H2H[frozenset({'LOR', 'AUX'})] = [('01 Mar 2026', 'LOR', 2, 2, 'AUX', 'French Ligue 1'), ('17 Aug 2025', 'AUX', 1, 0, 'LOR', 'French Ligue 1'), ('26 Feb 2023', 'LOR', 0, 1, 'AUX', 'French Ligue 1'), ('16 Sep 2022', 'AUX', 1, 3, 'LOR', 'French Ligue 1'), ('13 Dec 2019', 'LOR', 1, 0, 'AUX', 'French Ligue 2')]
H2H[frozenset({'PFC', 'HAC'})] = [('22 Mar 2026', 'PFC', 3, 2, 'HAC', 'French Ligue 1'), ('07 Dec 2025', 'HAC', 0, 0, 'PFC', 'French Ligue 1'), ('03 Feb 2023', 'HAC', 0, 0, 'PFC', 'French Ligue 2'), ('30 Dec 2022', 'PFC', 0, 0, 'HAC', 'French Ligue 2'), ('17 Jan 2022', 'PFC', 2, 2, 'HAC', 'French Ligue 2')]
H2H[frozenset({'RCL', 'PSG'})] = [('16 Aug 2026', 'RCL', 1, 0, 'PSG', 'French Trophee des Champions'), ('13 May 2026', 'RCL', 0, 2, 'PSG', 'French Ligue 1'), ('14 Sep 2025', 'PSG', 2, 0, 'RCL', 'French Ligue 1'), ('18 Jan 2025', 'RCL', 1, 2, 'PSG', 'French Ligue 1'), ('22 Dec 2024', 'RCL', 1, 1, 'PSG', 'Coupe de France')]
H2H[frozenset({'TFC', 'ANG'})] = [('08 Feb 2026', 'ANG', 1, 0, 'TFC', 'French Ligue 1'), ('10 Jan 2026', 'ANG', 1, 1, 'TFC', 'Coupe de France'), ('23 Nov 2025', 'TFC', 0, 1, 'ANG', 'French Ligue 1'), ('02 Mar 2025', 'ANG', 0, 4, 'TFC', 'French Ligue 1'), ('20 Oct 2024', 'TFC', 1, 1, 'ANG', 'French Ligue 1')]
H2H[frozenset({'TRO', 'REN'})] = [('15 Jan 2025', 'TRO', 1, 0, 'REN', 'Coupe de France'), ('14 May 2023', 'REN', 4, 0, 'TRO', 'French Ligue 1'), ('04 Sep 2022', 'TRO', 1, 1, 'REN', 'French Ligue 1'), ('20 Feb 2022', 'REN', 4, 1, 'TRO', 'French Ligue 1'), ('31 Oct 2021', 'TRO', 2, 2, 'REN', 'French Ligue 1')]

TBC_RAW = """
2027-02-06|AUX|ASM|19 2027-02-06|HAC|TFC|19 2027-02-06|RCL|ANG|19 2027-02-06|LOR|LMA|19 2027-02-06|NIC|BRE|19
 2027-02-06|REN|OL|19 2027-02-06|STR|PFC|19 2027-02-06|TRO|LIL|19 2027-02-13|AUX|STR|20
2027-02-13|BRE|REN|20 2027-02-13|LMA|PSG|20 2027-02-13|LIL|NIC|20 2027-02-13|LOR|HAC|20 2027-02-13|OL|RCL|20
2027-02-13|OM|ANG|20 2027-02-13|PFC|TRO|20 2027-02-13|TFC|ASM|20 2027-02-20|ANG|PFC|21 2027-02-20|HAC|OL|21
2027-02-20|LIL|LOR|21 2027-02-20|ASM|LMA|21 2027-02-20|NIC|AUX|21 2027-02-20|PSG|BRE|21 2027-02-20|REN|TFC|21
2027-02-20|STR|OM|21 2027-02-20|RCL|TRO|21 2027-02-27|AUX|LIL|22 2027-02-27|BRE|ASM|22 2027-02-27|LMA|PFC|22
2027-02-27|LOR|ANG|22 2027-02-27|OL|TFC|22 2027-02-27|OM|REN|22  2027-02-27|STR|HAC|22
2027-02-27|TRO|NIC|22 2027-03-06|ANG|AUX|23 2027-03-06|HAC|NIC|23 2027-03-06|RCL|STR|23 2027-03-06|LIL|OM|23
2027-03-06|ASM|OL|23 2027-03-06|PFC|BRE|23 2027-03-06|PSG|REN|23 2027-03-06|TFC|LMA|23 2027-03-06|TRO|LOR|23
2027-03-13|AUX|PSG|24 2027-03-13|BRE|LIL|24 2027-03-13|HAC|RCL|24 2027-03-13|LMA|REN|24 2027-03-13|OL|TRO|24
2027-03-13|OM|ASM|24 2027-03-13|NIC|TFC|24 2027-03-13|PFC|LOR|24 2027-03-13|STR|ANG|24 2027-03-20|ANG|LMA|25
2027-03-20|RCL|LIL|25 2027-03-20|LOR|NIC|25 2027-03-20|ASM|HAC|25 2027-03-20|PSG|STR|25
2027-03-20|REN|PFC|25 2027-03-20|TFC|BRE|25 2027-03-20|TRO|AUX|25 2027-04-03|ANG|ASM|26 2027-04-03|AUX|RCL|26
2027-04-03|BRE|LOR|26 2027-04-03|HAC|TRO|26 2027-04-03|LMA|OM|26 2027-04-03|LIL|REN|26 2027-04-03|NIC|OL|26
2027-04-03|PFC|PSG|26 2027-04-03|STR|TFC|26 2027-04-10|LMA|AUX|27 2027-04-10|LIL|TFC|27 2027-04-10|LOR|RCL|27
2027-04-10|OL|STR|27 2027-04-10|OM|BRE|27 2027-04-10|ASM|REN|27 2027-04-10|NIC|PFC|27 2027-04-10|PSG|HAC|27
2027-04-10|TRO|ANG|27 2027-04-17|ANG|OL|28 2027-04-17|AUX|LOR|28 2027-04-17|BRE|LMA|28 2027-04-17|HAC|OM|28
2027-04-17|RCL|NIC|28 2027-04-17|ASM|STR|28 2027-04-17|PSG|LIL|28 2027-04-17|REN|TRO|28 2027-04-17|TFC|PFC|28
2027-04-24|LMA|HAC|29 2027-04-24|LIL|ASM|29 2027-04-24|LOR|PSG|29 2027-04-24|OL|BRE|29 2027-04-24|OM|AUX|29
2027-04-24|NIC|ANG|29 2027-04-24|PFC|RCL|29 2027-04-24|STR|REN|29 2027-04-24|TRO|TFC|29 2027-05-01|AUX|OL|30
2027-05-01|HAC|PFC|30 2027-05-01|RCL|LMA|30 2027-05-01|ASM|LOR|30 2027-05-01|PSG|ANG|30 2027-05-01|REN|NIC|30
2027-05-01|STR|LIL|30 2027-05-01|TFC|OM|30 2027-05-01|TRO|BRE|30 2027-05-08|ANG|TFC|31 2027-05-08|BRE|AUX|31
2027-05-08|LMA|TRO|31 2027-05-08|RCL|ASM|31 2027-05-08|LOR|STR|31 2027-05-08|NIC|OM|31
2027-05-08|PFC|LIL|31 2027-05-08|REN|HAC|31 2027-05-16|AUX|REN|32 2027-05-16|BRE|HAC|32 2027-05-16|LIL|ANG|32
2027-05-16|OL|LMA|32 2027-05-16|OM|RCL|32 2027-05-16|ASM|PFC|32 2027-05-16|PSG|NIC|32 2027-05-16|STR|TRO|32
2027-05-16|TFC|LOR|32 2027-05-22|ANG|BRE|33 2027-05-22|HAC|LIL|33 2027-05-22|LMA|STR|33 2027-05-22|RCL|REN|33
2027-05-22|LOR|OL|33 2027-05-22|NIC|ASM|33 2027-05-22|PFC|OM|33 2027-05-22|TFC|AUX|33 2027-05-22|TRO|PSG|33
2027-05-29|AUX|HAC|34 2027-05-29|BRE|RCL|34 2027-05-29|LIL|LMA|34 2027-05-29|OL|PFC|34 2027-05-29|OM|LOR|34
2027-05-29|ASM|TRO|34 2027-05-29|PSG|TFC|34 2027-05-29|REN|ANG|34 2027-05-29|STR|NIC|34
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
                + f"\n\nFull Ligue 1 table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by the league (TV selections); the day may still move within the weekend. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - L1 (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Ligue 1//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Paris",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Ligue 1 fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:ligue1-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("ligue1.ics", build_ics(ALL, "Ligue 1 (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Ligue 1 · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("⚽ Ligue 1 calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ligue 1 {SEASON} calendar</title>
{_share.head("ligue1")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0b2d6b;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#7fa8ff;--pre:#262626}}}}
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
.tag.next{{background:#e2e8fb;color:#0b2d6b}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><span class="cur">🇫🇷 Ligue 1</span><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇫🇷 Ligue 1 {SEASON} calendar</h1>
<p class="sub">All times French time (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which team's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("ligue1")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Ligue 1 table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means the kick-off time hasn't been set for TV yet, and the date can still move.<br>Unofficial fan-made calendar, not affiliated with the Ligue 1 or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('L1 ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('ligue1.ics', 'All Ligue 1 matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('ligue1_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('ligue1_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("ligue1")}
</body></html>"""
write("index.html", _share.finish(page, "ligue1"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote ligue1/ligue1.ics, {len(CLUBS)} team feeds, index.html")
