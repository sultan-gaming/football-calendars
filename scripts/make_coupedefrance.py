"""Coupe de France auto-updating calendar.

Builds (in the repository root):
  coupedefrance.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "coupedefrance")
SITE = "sultan-gaming.github.io/football-calendars/coupedefrance"
CET = ZoneInfo("Europe/Paris")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "LIM": "Limonest",
    "ANN": "FC Annecy",
    "END": "Endoume",
    "BO1": "Bourg-en-Bresse",
    "RIV": "Riviera FC",
    "ASM": "AS Monaco",
    "LAT": "La Tamponnaise",
    "MO1": "Montpellier HSC",
    "SAI": "Saint-Paul-en-Jarez",
    "TRO": "ESTAC Troyes",
    "SA1": "Saint-Pryvé Saint-Hilaire",
    "USO": "US Orléans",
    "CAS": "Castanet",
    "OM": "Olympique de Marseille",
    "NIC": "OGC Nice",
    "TFC": "Toulouse FC",
    "COS": "Cosne",
    "AUX": "AJ Auxerre",
    "PON": "Pontarlier",
    "SA2": "Saint-Étienne",
    "NIM": "Nîmes Olympique",
    "ASC": "AS Cannes",
    "CHA": "Châteaubriant",
    "BRE": "Stade Brestois",
    "LAN": "Lannion",
    "LMA": "Le Mans FC",
    "CLE": "Clermont Foot",
    "RED": "Red Star",
    "BR1": "Bressuire",
    "GE1": "Genêts d'Anglet",
    "AVI": "Aviron Bayonnais",
    "ANG": "Angers SCO",
    "SAB": "Sablé",
    "REN": "Stade Rennais",
    "VER": "FC Versailles",
    "NAN": "FC Nantes",
    "STA": "Stade Bordelais",
    "LOR": "FC Lorient",
    "FLE": "Fleury",
    "USC": "US Concarneau",
    "SA3": "Saint-Pierre Milizac",
    "PSG": "Paris Saint-Germain",
    "THA": "Thaon",
    "USQ": "US Quevilly",
    "REI": "Reipertswiller",
    "RCL": "RC Lens",
    "CH1": "FC Chambly",
    "SAE": "SA Épinal",
    "SA4": "Saint-Omer",
    "RA1": "Racing Besançon",
    "ST1": "Stade de Reims",
    "ROU": "FC Rouen",
    "OL": "Olympique Lyonnais",
    "ASN": "AS Nancy Lorraine",
    "RA2": "Racing CF 92",
    "HAC": "Le Havre AC",
    "LES": "Les Ulis",
    "SA5": "Saint-Ouen-l'Aumône",
    "VA1": "Valenciennes FC",
    "LIL": "Lille",
    "OBE": "Oberlauterbach",
    "STR": "RC Strasbourg",
    "PFC": "Paris FC",
    "SOC": "FC Sochaux",
}
CITY = {
    "LIM": "Limonest",
    "ANN": "FC Annecy",
    "END": "Endoume",
    "BO1": "Bourg-en-Bresse",
    "RIV": "Riviera FC",
    "ASM": "Stade Louis II, Monaco",
    "LAT": "La Tamponnaise",
    "MO1": "Montpellier HSC",
    "SAI": "Saint-Paul-en-Jarez",
    "TRO": "Stade de l'Aube, Troyes",
    "SA1": "Saint-Pryvé Saint-Hilaire",
    "USO": "US Orléans",
    "CAS": "Castanet",
    "OM": "Vélodrome, Marseille",
    "NIC": "Allianz Riviera, Nice",
    "TFC": "Stadium de Toulouse, Toulouse",
    "COS": "Cosne",
    "AUX": "Stade de l'Abbé-Deschamps, Auxerre",
    "PON": "Pontarlier",
    "SA2": "Saint-Étienne",
    "NIM": "Stade des Antonins, Nîmes",
    "ASC": "AS Cannes",
    "CHA": "Châteaubriant",
    "BRE": "Stade Francis-Le Blé, Brest",
    "LAN": "Lannion",
    "LMA": "MMArena, Le Mans",
    "CLE": "Clermont Foot",
    "RED": "Red Star",
    "BR1": "Bressuire",
    "GE1": "Genêts d'Anglet",
    "AVI": "Aviron Bayonnais",
    "ANG": "Stade Raymond-Kopa, Angers",
    "SAB": "Sablé",
    "REN": "Roazhon Park, Rennes",
    "VER": "FC Versailles",
    "NAN": "FC Nantes",
    "STA": "Stade Bordelais",
    "LOR": "Stade du Moustoir, Lorient",
    "FLE": "Fleury",
    "USC": "US Concarneau",
    "SA3": "Saint-Pierre Milizac",
    "PSG": "Parc des Princes, Paris",
    "THA": "Thaon",
    "USQ": "US Quevilly",
    "REI": "Reipertswiller",
    "RCL": "Stade Bollaert-Delelis, Lens",
    "CH1": "FC Chambly",
    "SAE": "SA Épinal",
    "SA4": "Saint-Omer",
    "RA1": "Racing Besançon",
    "ST1": "Stade de Reims",
    "ROU": "FC Rouen",
    "OL": "Groupama Stadium, Lyon",
    "ASN": "AS Nancy Lorraine",
    "RA2": "Racing CF 92",
    "HAC": "Stade Océane, Le Havre",
    "LES": "Les Ulis",
    "SA5": "Saint-Ouen-l'Aumône",
    "VA1": "Valenciennes FC",
    "LIL": "Stade Pierre-Mauroy, Lille",
    "OBE": "Oberlauterbach",
    "STR": "Stade de la Meinau, Strasbourg",
    "PFC": "Stade Jean-Bouin, Paris",
    "SOC": "FC Sochaux",
}  # used as the event location
COLOUR = {
    "LIM": "🤍🤍",
    "ANN": "❤️🤍",
    "END": "🤍🤍",
    "BO1": "🤍🤍",
    "RIV": "🤍🤍",
    "ASM": "❤️🤍",
    "LAT": "🤍🤍",
    "MO1": "🧡💙",
    "SAI": "🤍🤍",
    "TRO": "💙🤍",
    "SA1": "🤍🤍",
    "USO": "🤍🤍",
    "CAS": "🤍🤍",
    "OM": "🤍🩵",
    "NIC": "🖤❤️",
    "TFC": "💜🤍",
    "COS": "🤍🤍",
    "AUX": "🤍💙",
    "PON": "🤍🤍",
    "SA2": "💚🤍",
    "NIM": "🤍🤍",
    "ASC": "🤍🤍",
    "CHA": "🤍🤍",
    "BRE": "❤️❤️",
    "LAN": "🤍🤍",
    "LMA": "💛❤️",
    "CLE": "❤️💙",
    "RED": "💚🤍",
    "BR1": "🤍🤍",
    "GE1": "🤍🤍",
    "AVI": "🤍🤍",
    "ANG": "🖤🤍",
    "SAB": "🤍🤍",
    "REN": "❤️🖤",
    "VER": "🤍🤍",
    "NAN": "💛💚",
    "STA": "🤍🤍",
    "LOR": "🧡🖤",
    "FLE": "🤍🤍",
    "USC": "🤍🤍",
    "SA3": "🤍🤍",
    "PSG": "💙❤️",
    "THA": "🤍🤍",
    "USQ": "🤍🤍",
    "REI": "🤍🤍",
    "RCL": "❤️💛",
    "CH1": "🤍🤍",
    "SAE": "🤍🤍",
    "SA4": "🤍🤍",
    "RA1": "🤍🤍",
    "ST1": "❤️🤍",
    "ROU": "🤍🤍",
    "OL": "🤍❤️",
    "ASN": "❤️🤍",
    "RA2": "🤍🤍",
    "HAC": "🩵💙",
    "LES": "🤍🤍",
    "SA5": "🤍🤍",
    "VA1": "🤍🤍",
    "LIL": "❤️💙",
    "OBE": "🤍🤍",
    "STR": "💙💙",
    "PFC": "💙🩵",
    "SOC": "💛💙",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# cup competition: no table (zeros kept only so shared helpers work)
AS_OF = "20 Dec 2026, after SA4 1-3 RA1 (LIM v ANN, LAT v MO1, SAI v TRO, SA1 v USO, NIC v TFC, COS v AUX, PON v SA2, NIM v ASC, CHA v BRE, LAN v LMA, CLE v RED, AVI v ANG, VER v NAN, STA v LOR, SA3 v PSG, THA v USQ, REI v RCL, CH1 v SAE, ST1 v ROU, RA2 v HAC, LES v SA5, OBE v STR to play)"
TABLE = {
    "LIM": (1, 0, 0, 0, 0, 0, 0),
    "ANN": (2, 0, 0, 0, 0, 0, 0),
    "END": (3, 0, 0, 0, 0, 0, 0),
    "BO1": (4, 0, 0, 0, 0, 0, 0),
    "RIV": (5, 0, 0, 0, 0, 0, 0),
    "ASM": (6, 0, 0, 0, 0, 0, 0),
    "LAT": (7, 0, 0, 0, 0, 0, 0),
    "MO1": (8, 0, 0, 0, 0, 0, 0),
    "SAI": (9, 0, 0, 0, 0, 0, 0),
    "TRO": (10, 0, 0, 0, 0, 0, 0),
    "SA1": (11, 0, 0, 0, 0, 0, 0),
    "USO": (12, 0, 0, 0, 0, 0, 0),
    "CAS": (13, 0, 0, 0, 0, 0, 0),
    "OM": (14, 0, 0, 0, 0, 0, 0),
    "NIC": (15, 0, 0, 0, 0, 0, 0),
    "TFC": (16, 0, 0, 0, 0, 0, 0),
    "COS": (17, 0, 0, 0, 0, 0, 0),
    "AUX": (18, 0, 0, 0, 0, 0, 0),
    "PON": (19, 0, 0, 0, 0, 0, 0),
    "SA2": (20, 0, 0, 0, 0, 0, 0),
    "NIM": (21, 0, 0, 0, 0, 0, 0),
    "ASC": (22, 0, 0, 0, 0, 0, 0),
    "CHA": (23, 0, 0, 0, 0, 0, 0),
    "BRE": (24, 0, 0, 0, 0, 0, 0),
    "LAN": (25, 0, 0, 0, 0, 0, 0),
    "LMA": (26, 0, 0, 0, 0, 0, 0),
    "CLE": (27, 0, 0, 0, 0, 0, 0),
    "RED": (28, 0, 0, 0, 0, 0, 0),
    "BR1": (29, 0, 0, 0, 0, 0, 0),
    "GE1": (30, 0, 0, 0, 0, 0, 0),
    "AVI": (31, 0, 0, 0, 0, 0, 0),
    "ANG": (32, 0, 0, 0, 0, 0, 0),
    "SAB": (33, 0, 0, 0, 0, 0, 0),
    "REN": (34, 0, 0, 0, 0, 0, 0),
    "VER": (35, 0, 0, 0, 0, 0, 0),
    "NAN": (36, 0, 0, 0, 0, 0, 0),
    "STA": (37, 0, 0, 0, 0, 0, 0),
    "LOR": (38, 0, 0, 0, 0, 0, 0),
    "FLE": (39, 0, 0, 0, 0, 0, 0),
    "USC": (40, 0, 0, 0, 0, 0, 0),
    "SA3": (41, 0, 0, 0, 0, 0, 0),
    "PSG": (42, 0, 0, 0, 0, 0, 0),
    "THA": (43, 0, 0, 0, 0, 0, 0),
    "USQ": (44, 0, 0, 0, 0, 0, 0),
    "REI": (45, 0, 0, 0, 0, 0, 0),
    "RCL": (46, 0, 0, 0, 0, 0, 0),
    "CH1": (47, 0, 0, 0, 0, 0, 0),
    "SAE": (48, 0, 0, 0, 0, 0, 0),
    "SA4": (49, 0, 0, 0, 0, 0, 0),
    "RA1": (50, 0, 0, 0, 0, 0, 0),
    "ST1": (51, 0, 0, 0, 0, 0, 0),
    "ROU": (52, 0, 0, 0, 0, 0, 0),
    "OL": (53, 0, 0, 0, 0, 0, 0),
    "ASN": (54, 0, 0, 0, 0, 0, 0),
    "RA2": (55, 0, 0, 0, 0, 0, 0),
    "HAC": (56, 0, 0, 0, 0, 0, 0),
    "LES": (57, 0, 0, 0, 0, 0, 0),
    "SA5": (58, 0, 0, 0, 0, 0, 0),
    "VA1": (59, 0, 0, 0, 0, 0, 0),
    "LIL": (60, 0, 0, 0, 0, 0, 0),
    "OBE": (61, 0, 0, 0, 0, 0, 0),
    "STR": (62, 0, 0, 0, 0, 0, 0),
    "PFC": (63, 0, 0, 0, 0, 0, 0),
    "SOC": (64, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2027-01-10", "20:10", "THA", "OM", "R32"),
    ("2027-01-09", "14:00", "STR", "HAC", "R32"),
    ("2027-01-09", "17:00", "BRE", "REN", "R32"),
    ("2027-01-10", "14:00", "CH1", "ASM", "R32"),
    ("2027-01-08", "19:45", "NIM", "MO1", "R32"),
    ("2027-01-10", "14:00", "SA1", "SOC", "R32"),
    ("2027-01-09", "14:00", "GE1", "ANN", "R32"),
    ("2027-01-09", "17:00", "RCL", "AUX", "R32"),
    ("2027-01-10", "14:00", "LOR", "LES", "R32"),
    ("2027-01-10", "14:00", "AVI", "NIC", "R32"),
    ("2027-01-09", "20:00", "USC", "PSG", "R32"),
    ("2027-01-08", "20:00", "END", "OL", "R32"),
    ("2027-01-09", "14:00", "CLE", "LMA", "R32"),
    ("2027-01-09", "17:00", "ST1", "VER", "R32"),
    ("2027-01-09", "17:00", "RA1", "SA2", "R32"),
    ("2027-01-09", "17:00", "LIL", "TRO", "R32"),
    ("2026-12-19", "14:30", "LIM", "ANN", "R64"),
    ("2026-12-20", "16:30", "END", "BO1", "R64"),
    ("2026-12-20", "16:30", "RIV", "ASM", "R64"),
    ("2026-12-19", "14:30", "MO1", "LAT", "R64"),
    ("2026-12-19", "17:00", "SAI", "TRO", "R64"),
    ("2026-12-19", "14:30", "SA1", "USO", "R64"),
    ("2026-12-20", "13:45", "CAS", "OM", "R64"),
    ("2026-12-18", "17:00", "NIC", "TFC", "R64"),
    ("2026-12-19", "17:00", "COS", "AUX", "R64"),
    ("2026-12-18", "20:00", "PON", "SA2", "R64"),
    ("2026-12-18", "17:00", "NIM", "ASC", "R64"),
    ("2026-12-19", "17:00", "CHA", "BRE", "R64"),
    ("2026-12-19", "17:00", "LAN", "LMA", "R64"),
    ("2026-12-18", "19:45", "CLE", "RED", "R64"),
    ("2026-12-20", "16:30", "BR1", "GE1", "R64"),
    ("2026-12-18", "19:45", "AVI", "ANG", "R64"),
    ("2026-12-20", "13:45", "SAB", "REN", "R64"),
    ("2026-12-18", "19:45", "VER", "NAN", "R64"),
    ("2026-12-18", "19:45", "STA", "LOR", "R64"),
    ("2026-12-20", "16:30", "FLE", "USC", "R64"),
    ("2026-12-19", "20:00", "SA3", "PSG", "R64"),
    ("2026-12-19", "14:30", "THA", "USQ", "R64"),
    ("2026-12-20", "20:00", "REI", "RCL", "R64"),
    ("2026-12-19", "14:30", "CH1", "SAE", "R64"),
    ("2026-12-20", "16:30", "SA4", "RA1", "R64"),
    ("2026-12-18", "17:00", "ST1", "ROU", "R64"),
    ("2026-12-20", "13:45", "OL", "ASN", "R64"),
    ("2026-12-19", "17:00", "RA2", "HAC", "R64"),
    ("2026-12-19", "12:00", "LES", "SA5", "R64"),
    ("2026-12-20", "13:45", "VA1", "LIL", "R64"),
    ("2026-12-18", "19:45", "OBE", "STR", "R64"),
    ("2026-12-20", "13:45", "PFC", "SOC", "R64"),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
RESULTS[('2026-12-18', 'NIC', 'TFC')] = ('3-1', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'NIC', 'TFC')] = {'ht': '1-0', 'goals': [(41, 'NIC', 'Sofiane Diop', ''), (69, 'TFC', 'Sion Oppong', ''), (71, 'NIC', 'Ali Abdi', ''), ('90+3', 'NIC', "Nathan N'Goumou", '')], 'subs': [(45, 'TFC', 'Rafik Messali', 'Ismail Diallo'), (60, 'TFC', 'Mathis Amougou', 'Alexis Vossah'), (60, 'TFC', 'Sion Oppong', 'Santiago Hidalgo'), (68, 'NIC', 'Axel Witsel', 'Morgan Sanson'), (70, 'TFC', 'Jacen Russell-Rowe', 'Aron Donnum'), (76, 'NIC', 'Niels Nkounkou', 'Ali Abdi'), (77, 'NIC', 'Gauthier Hein', 'Sofiane Diop'), (83, 'NIC', 'Hamza Koutoune', 'Alidu Seidu'), (83, 'NIC', "Nathan N'Goumou", 'Elye Wahi')], 'stats': {'Possession %': (55, 45), 'Shots': (13, 9), 'On target': (6, 7), 'Corners': (5, 5), 'Fouls': (11, 12), 'Saves': (6, 3)}}
RESULTS[('2026-12-18', 'NIM', 'ASC')] = ('1-1 (8-7 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'NIM', 'ASC')] = {'ht': '1-0', 'goals': [(1, 'NIM', 'Charif Benhamza', ''), (56, 'ASC', 'Raphael Gerbeaud', '')], 'cards': [(3, 'ASC', "Cheikh N'Doye", 'Yellow'), (13, 'ASC', 'Malhory Noc', 'Yellow'), (13, 'NIM', 'Charif Benhamza', 'Yellow'), (29, 'ASC', 'Loup Hervieu', 'Yellow'), ('90+1', 'NIM', 'Maxime Corain', 'Yellow')], 'subs': [(45, 'ASC', 'Cédric Goncalves', 'Julien Lopez'), (57, 'ASC', "Almike Moussa N'diaye", "Cheikh N'Doye"), (68, 'NIM', 'Diaby Doucoure', 'Sory Doumbouya'), (73, 'ASC', 'Christ-Samuel Manassé Dié', 'Malhory Noc'), (74, 'ASC', 'Brice Oggad', 'Oumar Sidibé'), (80, 'NIM', 'Maxime Corain', 'Najib Bennour'), (80, 'NIM', 'Diawoye Diarra', 'Bissourou Touré'), (80, 'ASC', 'Leandro Morante', 'Cédric Makutungu'), (89, 'NIM', 'Ansoumana Dansokho', 'Oualid Orinel'), (89, 'NIM', 'Clément Depres', 'Mouhamed Coulibaly')], 'stats': {'Possession %': (52, 48), 'Shots': (13, 10), 'On target': (1, 4), 'Corners': (7, 4), 'Fouls': (19, 17), 'Saves': (3, 0)}}
RESULTS[('2026-12-18', 'ST1', 'ROU')] = ('2-2 (5-3 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'ST1', 'ROU')] = {'ht': '0-1', 'goals': [(5, 'ROU', 'Malik Tchokounte', ''), (57, 'ST1', 'Ange Tia', ''), (71, 'ROU', 'Issiaka Kazamoko', ''), (77, 'ST1', 'Papus Naser Ouattara', '')], 'cards': [(39, 'ROU', 'Formose Mendy', 'Yellow'), (39, 'ST1', 'Youssef El Kachati', 'Yellow'), (56, 'ROU', 'Salim Diaby', 'Yellow')], 'subs': [(45, 'ROU', 'Valentin Fuss', 'Jordy Gaspar'), (45, 'ST1', 'Sambou Soumano', 'Youssef El Kachati'), (45, 'ST1', 'Yaya Fofana', 'Arone Gadou'), (54, 'ROU', 'Joël Viana', 'Malik Tchokounte'), (71, 'ROU', 'Amara Touré', 'Woobens Pacius'), (72, 'ST1', 'Papus Naser Ouattara', 'Seydou Dembélé'), (78, 'ROU', 'Sory Traore', 'Melvin Borne'), (81, 'ST1', 'Jean Mambuku', 'Armel Junior Zohouri'), (90, 'ST1', 'John Finn', 'John Otomewo')], 'stats': {'Possession %': (57, 43), 'Shots': (17, 17), 'On target': (6, 8), 'Corners': (5, 6), 'Fouls': (13, 11), 'Saves': (5, 4)}}
RESULTS[('2026-12-18', 'CLE', 'RED')] = ('6-1', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'CLE', 'RED')] = {'ht': '2-0', 'goals': [(2, 'CLE', 'Rominigue Kouamé', ''), ('45+1', 'CLE', 'Abdellah Baallal', ''), (48, 'CLE', 'Ibrahim Coulibaly', ''), (55, 'CLE', 'Abdellah Baallal', ''), (70, 'RED', 'Kévin Cabral', ''), (89, 'CLE', 'Enzo Cantero', ''), ('90+3', 'CLE', 'Loïc Kouame', '')], 'cards': [(6, 'CLE', 'Florian Bianchini', 'Yellow'), (26, 'CLE', "Ivan M'Bahia", 'Yellow'), (39, 'CLE', 'Abdellah Baallal', 'Yellow'), (39, 'RED', 'Islamdine Halifa', 'Yellow'), (72, 'CLE', 'Jean Grillot', 'Yellow'), (85, 'RED', 'Damien Durand', 'Yellow')], 'subs': [(45, 'CLE', 'Marouane Admar', 'Rominigue Kouamé'), (62, 'RED', 'Bradley Danger', 'Samuel Renel'), (62, 'RED', 'Idrissa Sabaly', 'Matthieu Huard'), (62, 'RED', 'Côme Bianay', 'Ilija Despotovic'), (75, 'RED', 'Cheick Konate', 'Islamdine Halifa'), (81, 'CLE', 'Enzo Cantero', 'Florian Bianchini'), (81, 'RED', 'Guilaume Trani', 'Kémo Cissé'), (87, 'CLE', 'Loïc Kouame', 'Jean Nyindong Tsamouna'), (88, 'CLE', 'Junior Sambia', 'Abdellah Baallal')], 'stats': {'Possession %': (40, 60), 'Shots': (17, 13), 'On target': (9, 4), 'Corners': (6, 3), 'Fouls': (10, 11), 'Saves': (3, 3)}}
RESULTS[('2026-12-18', 'AVI', 'ANG')] = ('3-0', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'AVI', 'ANG')] = {'ht': '0-0', 'goals': [(50, 'AVI', 'Mario Fortunato', ''), (78, 'AVI', 'Youssouf Koné', ''), (88, 'AVI', 'Mehdi Nfati', '')], 'cards': [(18, 'ANG', 'Lilian Raolisoa', 'Yellow'), (37, 'ANG', 'Yassin Belkhdim', 'Yellow'), (37, 'ANG', 'Harouna Djibirin', 'Yellow'), (45, 'AVI', 'Sacha Inquel', 'Yellow')], 'subs': [(62, 'ANG', 'Branco van den Boomen', 'Louis Mouton'), (62, 'ANG', 'Prosper Peter', 'Anthony Bermont'), (70, 'AVI', 'Nohan Traore', 'Jibril Othman'), (70, 'AVI', 'Youssouf Koné', 'Sacha Inquel'), (73, 'ANG', 'Amine El Ouazzani', 'Harouna Djibirin'), (73, 'ANG', 'Mamadou Diallo', 'Mamadou Simbakoli'), (77, 'AVI', 'Tim Rey', 'Mario Fortunato'), (77, 'AVI', 'Noa Savignac', 'Nail Kheroua'), (87, 'AVI', 'Gabriel Andrieu', 'Beimarse Tankiev'), (88, 'ANG', 'Jules Bouffandeau', 'Yassin Belkhdim')], 'stats': {'Possession %': (45, 55), 'Shots': (19, 10), 'On target': (9, 4), 'Corners': (8, 1), 'Fouls': (16, 12), 'Saves': (4, 6)}}
RESULTS[('2026-12-18', 'VER', 'NAN')] = ('3-0', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'VER', 'NAN')] = {'ht': '2-0', 'goals': [(11, 'VER', 'Cedric Odzoumo', ''), (41, 'VER', 'Shelton Guillaume', ''), (64, 'VER', 'Maxime Dupé (own goal)', '')], 'cards': [(16, 'VER', 'Abdourahmane Barry', 'Yellow'), (37, 'NAN', 'Johann Lepenant', 'Yellow'), (58, 'VER', 'Emric Goumot', 'Yellow'), (68, 'NAN', 'Ibrahima Sissoko', 'Yellow')], 'subs': [(45, 'NAN', 'Kilian Corredor', 'Fodé Doucouré'), (55, 'VER', 'Djibril Khouma', 'Bilal Cissé'), (71, 'NAN', 'Loan Merrifield', 'Dehmaine Tabibou'), (72, 'NAN', 'Antoine Joujou', 'Mathieu Cafaro'), (72, 'NAN', 'Louis Leroux', 'Johann Lepenant'), (74, 'VER', 'Kenny Rocha', 'Romain Basque'), (74, 'VER', 'Alexis Kabamba', 'Jérémi Santini'), (81, 'NAN', 'Wilitty Younoussa', 'Frédéric Guilbert'), (86, 'VER', 'Simon Cara', 'Cedric Odzoumo'), (86, 'VER', 'Jawad Kalai', 'Ali Ouchen')], 'stats': {'Possession %': (38, 62), 'Shots': (14, 10), 'On target': (6, 4), 'Corners': (2, 3), 'Fouls': (12, 17), 'Saves': (4, 4)}}
RESULTS[('2026-12-18', 'STA', 'LOR')] = ('1-5', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'STA', 'LOR')] = {'ht': '0-3', 'goals': [(22, 'LOR', 'Isak Jensen', ''), (30, 'LOR', 'Mamadou Koné', ''), (42, 'LOR', 'Mamadou Koné', ''), (62, 'LOR', 'Gabin Bernardeau', ''), (68, 'LOR', 'Tosin Aiyegun', ''), (70, 'STA', 'Robin Lavignette', '')], 'cards': [(7, 'STA', 'Gaëtan Lacroix', 'Yellow'), (44, 'STA', 'Yassine Daifi', 'Yellow')], 'subs': [(17, 'STA', 'Yassine Daifi', 'Santiago Ciganda Forni'), (45, 'LOR', 'Tosin Aiyegun', 'Mamadou Koné'), (45, 'STA', 'Timéo Pepion', 'Gaëtan Lacroix'), (45, 'LOR', 'Lucas Leaudais', 'Isaak Touré'), (45, 'STA', 'Jordan Pinol', 'Thomas Inizan'), (64, 'LOR', 'Samir Said Haribou', 'Noah Mbamba'), (64, 'STA', 'Louka Goubert', 'Mathieu Blasco'), (64, 'LOR', 'Panos Katseris', 'Théo Le Bris'), (75, 'LOR', 'Souleymane Faye', 'Isak Jensen'), (75, 'STA', 'Thao Garban', 'Omar Sané')], 'stats': {'Possession %': (34, 66), 'Shots': (13, 13), 'On target': (5, 7), 'Corners': (3, 8), 'Fouls': (19, 14), 'Saves': (1, 4)}}
RESULTS[('2026-12-18', 'OBE', 'STR')] = ('0-8', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'OBE', 'STR')] = {'ht': '0-4', 'goals': [(19, 'STR', 'Sebastian Nanasi (pen)', ''), (23, 'STR', 'Martial Godo', ''), (29, 'STR', 'Jacobo Ortega Conde', ''), (36, 'STR', 'Sebastian Nanasi', ''), (55, 'STR', 'Jacobo Ortega Conde', ''), (60, 'STR', 'Jacobo Ortega Conde', ''), (67, 'STR', 'Jacobo Ortega Conde', ''), (85, 'STR', 'Yoann Becker', '')], 'subs': [(45, 'STR', 'Diogo Sousa', 'Samir El Mourabet'), (45, 'STR', 'Benjamin Brantlind', 'Sebastian Nanasi'), (56, 'STR', 'Omari Kellyman', 'Martial Godo'), (56, 'STR', 'Mateo Del Blanco', 'Oso'), (60, 'OBE', 'Julien Patou', 'Léo Renckert'), (62, 'STR', 'Yoann Becker', 'Karim Coulibaly'), (72, 'OBE', 'Youri Pinto', 'Corentin Albenesius'), (75, 'OBE', 'Thomas Muller', 'Joris Ursch')], 'stats': {'Possession %': (28, 72), 'Shots': (4, 32), 'On target': (1, 14), 'Corners': (1, 12), 'Fouls': (10, 20), 'Saves': (6, 1)}}
RESULTS[('2026-12-18', 'PON', 'SA2')] = ('1-2', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-18', 'PON', 'SA2')] = {'ht': '0-1', 'goals': [(45, 'SA2', 'Ben Old', ''), (84, 'PON', 'Valentin Helfer-Lebert', ''), (85, 'SA2', 'Ben Old', '')], 'cards': [(18, 'PON', 'Virgile Piechocki', 'Yellow'), (24, 'PON', 'Jordan Renaudin', 'Yellow'), (30, 'SA2', 'Ben Old', 'Yellow'), (58, 'SA2', 'Maxime Bernauer', 'Yellow'), (61, 'PON', 'Julien Chapit', 'Yellow'), (73, 'PON', 'Lucas Buisson', 'Yellow'), ('90+1', 'SA2', 'Jakob Breum', 'Yellow')], 'subs': [(67, 'PON', 'Maxime Bonnet', 'Thomas Rota'), (70, 'SA2', 'Áron Csongvai', 'Mahmoud Jaber'), (70, 'SA2', 'Joshua Duffus', 'Etienne Mendy'), (75, 'PON', 'Hugo Vegran', 'Quentin Deniaud'), (75, 'PON', 'Valentin Helfer-Lebert', 'Jordan Renaudin'), (88, 'PON', 'Mathieu Dufeal', 'Emilien Monney'), ('90+2', 'SA2', 'Adam Baallal', 'Zuriko Davitashvili')], 'stats': {'Possession %': (26, 74), 'Shots': (6, 19), 'On target': (1, 6), 'Corners': (2, 8), 'Fouls': (15, 17), 'Saves': (4, 0)}}
RESULTS[('2026-12-19', 'LES', 'SA5')] = ('1-0', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'LES', 'SA5')] = {'ht': '1-0', 'goals': [(2, 'LES', 'Coumada Dole', '')], 'cards': [(81, 'SA5', 'Mady Yatabaré', 'Yellow'), (90, 'SA5', 'Benoît Onambélé Baulay', 'Yellow')], 'subs': [(33, 'LES', 'Ahmed Kapend Mabobo', 'Tibaut Oberson'), (58, 'SA5', 'Benoît Onambélé Baulay', 'Aness Touhami'), (67, 'SA5', 'Manuel Semedo Da Veiga', 'Jason Jacqueray'), (68, 'SA5', 'Eliot Mbengi', 'Diégo Pineiro'), (70, 'LES', 'Nicolas Brafine', 'Mathis Marinho'), (83, 'SA5', 'Mickael Lautone', 'Moussa Dieng'), (84, 'LES', 'Daniel Maketa Kongo', 'Nicolas Brafine'), (84, 'LES', 'Ilyes Bouhardi', 'Bénito Manene Lukasi')], 'stats': {'Possession %': (37, 63), 'Shots': (7, 11), 'On target': (2, 1), 'Corners': (4, 7), 'Fouls': (10, 10), 'Saves': (1, 1)}}
RESULTS[('2026-12-19', 'LIM', 'ANN')] = ('1-1 (2-4 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'LIM', 'ANN')] = {'ht': '0-1', 'goals': [(18, 'ANN', 'Clément Billemaz', ''), (49, 'LIM', 'Théo Braillon', '')], 'cards': [(37, 'ANN', 'Souleymane Fofana', 'Yellow')], 'subs': [(64, 'ANN', 'Thibault Rambaud', 'Souleymane Fofana'), (64, 'ANN', 'Adam Yahi', 'Alan Mondesir'), (64, 'ANN', 'Antoine Larose', 'Zepiqueno Redmond'), (75, 'LIM', 'Mouhamadou Singoura', 'Marwane Benhmida'), (79, 'ANN', 'Kilyan Veniere', 'Clément Billemaz'), (84, 'LIM', 'Davis Abanda Mfomo', 'Théo Braillon'), ('90+2', 'LIM', 'Ilyas Hinane', 'Maxime Blanc')], 'stats': {'Possession %': (38, 62), 'Shots': (13, 13), 'On target': (7, 6), 'Corners': (5, 7), 'Fouls': (15, 12), 'Saves': (5, 6)}}
RESULTS[('2026-12-19', 'SA1', 'USO')] = ('1-1 (3-1 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'SA1', 'USO')] = {'ht': '0-1', 'goals': [('45+1', 'USO', 'Robin Legendre (pen)', ''), ('90+2', 'SA1', 'Carnejy Antoine (pen)', '')], 'cards': [(27, 'SA1', 'Thibault Lemesle', 'Red'), (45, 'SA1', 'Younesse Sabri', 'Yellow'), (52, 'USO', 'Mamadou Sylla', 'Yellow'), (60, 'SA1', 'Thomas Colléaux', 'Yellow'), (60, 'USO', 'Mehdi Baaloudj', 'Yellow'), ('90+4', 'USO', 'Abou Ba', 'Yellow')], 'subs': [(16, 'USO', 'Fei Faham', 'Stéphan Moussima'), (32, 'USO', 'Theo Ndicka Matam', 'Johann Obiang'), (68, 'SA1', 'Antoine Bernasque', 'Thomas Colléaux'), (76, 'USO', 'Adham Ribeiro', 'Mehdi Baaloudj'), (76, 'USO', 'Hugo Alain Bernard Aubourg', 'Mamadou Diako'), (76, 'USO', 'Mathéo Guiheneuf', 'César Obongo'), (81, 'SA1', 'Bryan Bantsimba Locko', 'Alexandre Fernandes'), (88, 'SA1', 'Mody Doucouré', 'Yanis Bousseaden'), (88, 'SA1', 'Moussa Kaba', 'Diedie Traore')], 'stats': {'Possession %': (34, 66), 'Shots': (12, 17), 'On target': (4, 5), 'Corners': (7, 0), 'Fouls': (11, 11), 'Saves': (4, 3)}}
RESULTS[('2026-12-19', 'THA', 'USQ')] = ('2-1', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'THA', 'USQ')] = {'ht': '0-1', 'goals': [(2, 'USQ', 'Djibril Sarr', ''), (53, 'THA', 'Thibaut Barbason', ''), (62, 'THA', 'Matt Condi', '')], 'cards': [(23, 'USQ', 'Billal El Kaddouri', 'Yellow'), (37, 'THA', 'Diego Alves', 'Yellow'), (37, 'USQ', 'Gabin Capuano', 'Yellow'), (37, 'USQ', 'Mathys Jean-Marie', 'Red'), (46, 'THA', 'Alexandre Leroy', 'Yellow'), ('90+1', 'THA', 'Théo Florentin', 'Yellow'), ('90+1', 'USQ', 'Youssef Gazzaoui', 'Yellow')], 'subs': [(29, 'USQ', 'Samuel Ruiz', 'Billal El Kaddouri'), (45, 'THA', 'Pierre-Ange Omombé Epoyo', 'Tom Condi'), (73, 'USQ', 'Djibi Seck', 'Ricardo Coutinho Da Silva'), (77, 'THA', 'Antoine Claudot', 'Marouane Fatmi'), (82, 'USQ', 'Warren Tchimbembé', 'Djibril Sarr'), (83, 'USQ', 'Youssef Gazzaoui', 'Marius Ros'), (89, 'THA', 'Théo Florentin', 'Thibaut Barbason'), ('90+3', 'THA', 'Baptiste Sadak', 'Loris Petitpain')], 'stats': {'Possession %': (50, 50), 'Shots': (10, 11), 'On target': (4, 2), 'Corners': (5, 3), 'Fouls': (20, 15), 'Saves': (1, 2)}}
RESULTS[('2026-12-19', 'CH1', 'SAE')] = ('4-0', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'CH1', 'SAE')] = {'ht': '2-0', 'goals': [(45, 'CH1', 'Anthony George', ''), ('45+1', 'CH1', 'Jared Khasa', ''), (61, 'CH1', 'Leon Delpech', ''), (74, 'CH1', 'Anthony George', '')], 'cards': [(28, 'CH1', 'Théo Trinker', 'Yellow'), (35, 'CH1', 'Ababacar Paye', 'Yellow'), (52, 'CH1', 'Anderson Goncalves', 'Yellow'), (52, 'SAE', 'Milan Corvino', 'Yellow'), (63, 'SAE', 'Lenny Nangis', 'Yellow'), (66, 'CH1', 'Andrea Marques', 'Yellow'), (77, 'SAE', 'Adel Mahamoud', 'Yellow')], 'subs': [(59, 'CH1', 'Andrea Marques', 'Ababacar Paye'), (59, 'CH1', 'Pierre Lavenant', 'Théo Trinker'), (60, 'SAE', 'Lenny Nangis', 'Naïm Bouresas'), (60, 'SAE', 'Adel Mahamoud', 'Saïd Saber'), (60, 'SAE', 'Victor Glaentzlin', 'Youssouf Tandia'), (69, 'CH1', 'Yanis Klitim', 'Anderson Goncalves'), (78, 'SAE', 'Cerene Traoré', 'Enzo Daoud'), (78, 'SAE', 'Angel Benard', 'Madi Correa'), (78, 'CH1', 'Noah Randazzo', 'Jared Khasa'), (78, 'CH1', 'Kemy Amiche', 'Anthony George')], 'stats': {'Possession %': (46, 54), 'Shots': (13, 5), 'On target': (7, 1), 'Corners': (6, 5), 'Fouls': (18, 11), 'Saves': (1, 3)}}
RESULTS[('2026-12-19', 'SAI', 'TRO')] = ('0-7', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'SAI', 'TRO')] = {'ht': '0-3', 'goals': [(12, 'TRO', 'Lucas Maronnier', ''), (13, 'TRO', 'Hugo Picard', ''), (41, 'TRO', 'Christ Batola', ''), (47, 'TRO', 'Idrissa Soukouna', ''), (51, 'TRO', 'Idrissa Soukouna', ''), (61, 'TRO', 'Christ Batola', ''), (75, 'TRO', 'Christ Batola', '')], 'cards': [(55, 'TRO', 'Lassana Simakha', 'Yellow'), (69, 'TRO', 'Naël-Badice Betka', 'Yellow')], 'subs': [(52, 'TRO', 'Naël-Badice Betka', 'Anis Ouzenadji'), (52, 'TRO', 'Enisio Carneiro', 'Lucas Maronnier'), (62, 'TRO', 'Yanis Kharbouch', 'Mouhamed Diop'), (62, 'TRO', 'Antoine Mille', 'Merwan Ifnaoui'), (66, 'SAI', 'André Ele Ada', 'Corentin Duchamp'), (66, 'SAI', 'Enzo Mayo', 'Rémi Giffey'), (72, 'TRO', 'Timothé Nkada', 'Hugo Picard'), (82, 'SAI', 'Tony Fargettas', 'Alexis Dupon'), (87, 'SAI', 'Evann Lepape', 'Matthias Louat'), (88, 'SAI', 'Redane Remmaz', 'Sébastien Trouiller')], 'stats': {'Possession %': (27, 73), 'Shots': (5, 34), 'On target': (1, 15), 'Corners': (0, 11), 'Fouls': (7, 10), 'Saves': (8, 1)}}
RESULTS[('2026-12-19', 'COS', 'AUX')] = ('0-0 (4-5 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'COS', 'AUX')] = {'cards': [(41, 'COS', 'Noa Hurtault', 'Yellow'), (57, 'AUX', 'Rayan Mandengue', 'Yellow')], 'subs': [(59, 'AUX', 'Mamoudou Cissokho', 'Lamfia Dioubaté'), (59, 'AUX', 'Marvin Senaya', 'Bryan Okoh'), (71, 'AUX', 'Fredrik Oppegard', 'Rayan Mandengue'), (71, 'COS', 'Ali Youssouf', 'Raoul Brossard'), (79, 'AUX', 'Youssef Khoudda', 'Aristide Zossou'), (81, 'COS', 'Kevin Balakesa', 'Noa Hurtault'), ('90+2', 'COS', 'William Amalensie', 'Antoine Desmergee')], 'stats': {'Possession %': (24, 76), 'Shots': (6, 10), 'On target': (2, 2), 'Corners': (4, 5), 'Fouls': (10, 16), 'Saves': (2, 2)}}
RESULTS[('2026-12-19', 'CHA', 'BRE')] = ('0-1', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'CHA', 'BRE')] = {'ht': '0-0', 'goals': [('90+1', 'BRE', 'Mama Baldé', '')], 'cards': [(17, 'CHA', 'Lemouya Goudiaby', 'Yellow'), (60, 'BRE', 'Lucas Tousart', 'Yellow'), (69, 'CHA', 'Cheick Abdou Khadry Konate', 'Yellow'), (75, 'BRE', 'Pathé Mboup', 'Red'), (76, 'BRE', 'Brendan Chardonnet', 'Yellow'), (87, 'CHA', 'Clément Milon', 'Yellow'), ('90+1', 'CHA', 'Noah Grégoire', 'Yellow')], 'subs': [(69, 'BRE', 'Mama Baldé', "Djylian N'Guessan"), (71, 'CHA', 'Assadillahi Ahamada', 'Clarence Kegongo'), (82, 'BRE', 'Ibrahim Kanté', 'Giovani Versini'), (82, 'BRE', 'Samba Hane Diop', 'Noah Edjouma'), (82, 'CHA', 'Godwin-Kobby Bentil', 'Babacar Gueye Sène'), (88, 'BRE', 'Luc Zogbe', 'Justin Bourgault')], 'stats': {'Possession %': (31, 69), 'Shots': (6, 19), 'On target': (3, 4), 'Corners': (5, 9), 'Fouls': (12, 12), 'Saves': (4, 3)}}
RESULTS[('2026-12-19', 'LAN', 'LMA')] = ('0-2', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'LAN', 'LMA')] = {'ht': '0-0', 'goals': [(52, 'LMA', 'William Harhouz', ''), (78, 'LMA', 'Dame Guèye', '')], 'cards': [(37, 'LAN', 'Enzo Herpe', 'Yellow'), (88, 'LMA', 'Daouda Traoré', 'Yellow')], 'subs': [(73, 'LMA', 'Dame Guèye', 'Habib Diallo'), (73, 'LMA', 'Daouda Traoré', 'Antoine Rabillard'), (73, 'LMA', 'Jean Vercruysse', 'Adnane Hamza Kharroubi'), (73, 'LAN', 'Sullyan Poha', 'Romain Le Méhauté'), (74, 'LAN', 'Aristide Bureau', 'Steve Devaux'), (79, 'LAN', 'Alexandre Normand', 'Enzo Herpe'), (79, 'LAN', 'Alexi Boucaud', 'Quentin Tamic'), (83, 'LAN', 'Mattéo Morin', 'Théo Boucaud'), (85, 'LMA', 'Lenny Videira', 'Alexandre Lauray'), (85, 'LMA', 'Mohamed Ediman', 'Lucas Buades')], 'stats': {'Possession %': (28, 72), 'Shots': (2, 19), 'On target': (0, 8), 'Corners': (1, 8), 'Fouls': (7, 15), 'Saves': (6, 0)}}
RESULTS[('2026-12-19', 'SA3', 'PSG')] = ('0-6', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-19', 'SA3', 'PSG')] = {'ht': '0-2', 'goals': [(15, 'PSG', 'Maghnes Akliouche', ''), (36, 'PSG', 'Maghnes Akliouche', ''), (54, 'PSG', 'Quentin Ndjantou', ''), (82, 'PSG', 'Ferran Torres', ''), (86, 'PSG', 'Younes Idder', ''), (89, 'PSG', 'Senny Mayulu', '')], 'subs': [(45, 'SA3', 'Yanis Héry', 'Nzaba Lungituka'), (56, 'PSG', 'Senny Mayulu', 'Warren Zaïre-Emery'), (64, 'SA3', 'Mathis Delannay', 'Maxime Dagorn'), (64, 'SA3', 'Nathan Rogel', 'Ilan Ettori'), (64, 'PSG', 'Ferran Torres', 'Dro Fernández'), (67, 'SA3', 'Romain Toanen', 'Cheikh Diao Serigne'), (75, 'SA3', 'Titouan Quellec', 'Yoann Vardin'), (78, 'PSG', 'Younes Idder', 'Quentin Ndjantou')], 'stats': {'Possession %': (29, 71), 'Shots': (4, 31), 'On target': (0, 16), 'Corners': (1, 7), 'Fouls': (11, 12), 'Saves': (10, 0)}}
RESULTS[('2026-12-20', 'CAS', 'OM')] = ('0-5', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'CAS', 'OM')] = {'ht': '0-2', 'goals': [(21, 'OM', 'Igor Paixão', ''), (31, 'OM', 'Amine Harit', ''), (47, 'OM', 'Alexi Koum', ''), (51, 'OM', 'Amine Gouiri', ''), (57, 'OM', 'Amine Gouiri', '')], 'cards': [(86, 'OM', 'Alexi Koum', 'Yellow')], 'subs': [(58, 'CAS', 'Hugo Oukoukes Jammes', 'Tijany Atallah'), (58, 'CAS', 'Benoït Commère', 'Maxence Villaescusa'), (58, 'CAS', 'Remi Vaysse', 'Matis Tait'), (61, 'OM', 'Keyliane Abdallah', 'Amine Harit'), (61, 'OM', 'Neal Maupay', 'Tochukwu Nnadi'), (61, 'OM', 'Bamo Meïté', 'Nayef Aguerd'), (68, 'CAS', 'Loris Tait', 'Thomas Mirouze'), (76, 'OM', 'Emerson', 'Pierre-Emile Højbjerg'), (76, 'OM', 'Geoffrey Kondogbia', 'Igor Paixão'), (76, 'CAS', 'Annis Aouladchaib', 'Yassine Amara')], 'stats': {'Possession %': (32, 68), 'Shots': (9, 14), 'On target': (3, 8), 'Corners': (1, 5), 'Fouls': (11, 12), 'Saves': (3, 3)}}
RESULTS[('2026-12-20', 'SAB', 'REN')] = ('0-6', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'SAB', 'REN')] = {'ht': '0-4', 'goals': [(23, 'REN', 'Mahamadou Nagida', ''), (28, 'REN', 'Esteban Lepaul (pen)', ''), (32, 'REN', 'Boulaye Dia', ''), ('45+2', 'REN', 'Esteban Lepaul', ''), (61, 'REN', 'Esteban Lepaul', ''), (72, 'REN', 'Issa Soumaré', '')], 'cards': [(28, 'SAB', 'Baptiste Foucault', 'Yellow'), (31, 'SAB', 'Enzo Bellouti', 'Yellow'), (41, 'REN', 'Djaoui Cissé', 'Yellow'), (69, 'REN', 'Przemyslaw Frankowski', 'Yellow')], 'subs': [(62, 'REN', 'Ludovic Blas', 'Djaoui Cissé'), (62, 'REN', 'Mousa Al-Tamari', 'Eliezer Mayenda'), (62, 'REN', 'Issa Soumaré', 'Boulaye Dia'), (64, 'SAB', 'Dymilan Selbonne', 'Enzo Bellouti'), (64, 'SAB', 'Antoine Bretonnière', 'Hamet Coulibaly'), (73, 'REN', 'Abdelhamid Aït Boudlal', 'Anthony Rouault'), (73, 'REN', 'Elias Legendre', 'Esteban Lepaul'), (75, 'SAB', 'Florian Deschamps', 'Tom Voirin'), (86, 'SAB', "Andy Junior Kadidi N'Sumbi", 'Florian Monnier')], 'stats': {'Possession %': (38, 62), 'Shots': (3, 24), 'On target': (0, 12), 'Corners': (0, 5), 'Fouls': (12, 11), 'Saves': (6, 0)}}
RESULTS[('2026-12-20', 'OL', 'ASN')] = ('2-2 (4-1 pens)', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'OL', 'ASN')] = {'ht': '2-1', 'goals': [(13, 'ASN', 'Enzo Tacafred', ''), (25, 'OL', 'Ruben Kluivert', ''), ('45+1', 'OL', 'Keito Nakamura', ''), ('90+2', 'ASN', 'Lucas Schnepp', '')], 'cards': [(42, 'ASN', 'Nordine Kandil', 'Yellow'), (43, 'OL', 'Khalis Merah', 'Yellow'), (43, 'OL', 'Kail Boudache', 'Yellow'), (44, 'OL', 'Noah Nartey', 'Yellow'), (49, 'ASN', 'El Hadary Raheriniaina', 'Yellow'), (73, 'OL', 'Zachary Athekame', 'Yellow'), (84, 'OL', 'Rémi Himbert', 'Yellow')], 'subs': [(45, 'ASN', 'Ilyes Housni', 'Nordine Kandil'), (45, 'ASN', 'Chafik El Hansar', 'Mamadou Fofana'), (69, 'OL', 'Rémi Himbert', 'Noah Nartey'), (76, 'ASN', 'Sidi Cissé', 'Nicholas Saint-Ruf'), (82, 'OL', 'Julien Duranville', 'Kail Boudache'), (82, 'OL', 'Steeve Kango', 'Zachary Athekame'), (82, 'ASN', 'Issam Bouaoune', 'Zakaria Fdaouch'), (86, 'ASN', 'Lucas Schnepp', 'Walid Bouabdelli')], 'stats': {'Possession %': (58, 42), 'Shots': (11, 23), 'On target': (4, 7), 'Corners': (5, 6), 'Fouls': (14, 14), 'Saves': (4, 2)}}
RESULTS[('2026-12-20', 'VA1', 'LIL')] = ('1-3', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'VA1', 'LIL')] = {'ht': '0-1', 'goals': [(6, 'LIL', 'Olivier Giroud', ''), (52, 'LIL', 'Olivier Giroud (pen)', ''), (62, 'VA1', 'Thibault Maréchal', ''), ('90+6', 'LIL', 'Ayase Ueda', '')], 'cards': [(60, 'LIL', 'Isaac Cossier', 'Yellow')], 'subs': [(69, 'VA1', 'Assue Rayane Jean Christophe Ekra', 'Zaid Amir'), (69, 'LIL', 'Nabil Bentaleb', 'Benjamin André'), (69, 'VA1', 'Luka Boiteau', 'Mabrouk Rouai'), (70, 'LIL', 'Dilane Bakwa', 'Ethan Mbappé'), (70, 'LIL', 'Ayase Ueda', 'Olivier Giroud'), (70, 'LIL', 'Basar Önal', 'Gaetan Perrin'), (81, 'VA1', 'Derrick Abu', 'Vincent Marcel'), (81, 'VA1', 'Junior Ndiaye', 'Célestin Emmanuel Nyemb'), (82, 'LIL', 'Osame Sahraoui', 'Hákon Haraldsson'), (90, 'VA1', 'Charles Abi', 'Samir Belloumou')], 'stats': {'Possession %': (38, 62), 'Shots': (11, 15), 'On target': (2, 7), 'Corners': (4, 3), 'Fouls': (10, 9), 'Saves': (4, 1)}}
RESULTS[('2026-12-20', 'PFC', 'SOC')] = ('2-3', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'PFC', 'SOC')] = {'ht': '1-0', 'goals': [(11, 'PFC', 'Lassine Sinayoko', ''), (52, 'SOC', 'Benjamin Gomel', ''), (64, 'SOC', 'Kapitbafan Djoco', ''), (69, 'SOC', 'Kapitbafan Djoco', ''), (78, 'PFC', 'Jean-Phillipe Krasso', '')], 'cards': [(82, 'PFC', 'Lassine Sinayoko', 'Yellow')], 'subs': [(59, 'PFC', 'Ilan Kebbal', 'Jonathan Ikoné'), (59, 'PFC', 'Omar Sissoko', 'Moses Simon'), (63, 'SOC', 'Kapitbafan Djoco', 'Benjamin Gomel'), (73, 'SOC', 'Louicius Deedson', 'Yohan Demoncy'), (73, 'SOC', 'Benjaloud Youssouf', 'Noa Kotto Kotto Mouyema'), (74, 'PFC', 'Jean-Phillipe Krasso', 'Zabi Gueu'), (74, 'PFC', 'Nhoa Sangui', 'Moustapha Mbow'), (74, 'PFC', 'Hamari Traoré', 'Rudy Matondo'), ('90+4', 'SOC', 'Dalangunypole Gomis', 'David Tebili Koukougnon')], 'stats': {'Possession %': (72, 28), 'Shots': (21, 5), 'On target': (6, 3), 'Corners': (8, 0), 'Fouls': (10, 6), 'Saves': (0, 6)}}
RESULTS[('2026-12-20', 'END', 'BO1')] = ('1-0', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'END', 'BO1')] = {'ht': '0-0', 'goals': [(90, 'END', 'Alexandre Mangoni', '')], 'cards': [(61, 'END', 'Taoufik El Faqyh', 'Yellow')], 'subs': [(39, 'BO1', 'Mounir El Hajjami', 'Thibaut-André Ehling'), (70, 'END', 'Alexandre Mangoni', 'Samih Hadji'), (88, 'END', 'Gabriel Dutertre', 'Dylan Sylvain Devadoss')], 'stats': {'Possession %': (39, 61), 'Shots': (10, 14), 'On target': (3, 2), 'Corners': (6, 3), 'Fouls': (9, 16), 'Saves': (2, 2)}}
RESULTS[('2026-12-20', 'RIV', 'ASM')] = ('0-6', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'RIV', 'ASM')] = {'ht': '0-5', 'goals': [(17, 'ASM', 'Ilies Belmokhtar', ''), (26, 'ASM', 'Matthis Abline', ''), (30, 'ASM', 'Folarin Balogun', ''), (37, 'ASM', 'Sadibou Sané', ''), ('45+3', 'ASM', 'Folarin Balogun', ''), (78, 'ASM', 'Ansu Fati', '')], 'cards': [(31, 'RIV', 'Davidson Guéguen', 'Yellow'), (40, 'RIV', 'Hatmen Reibec', 'Yellow'), (60, 'ASM', 'Mathys Detourbet', 'Yellow')], 'subs': [(45, 'ASM', 'Mamadou Coulibaly', 'Lamine Camara'), (45, 'ASM', 'Ilane Touré', 'Eric Dier'), (45, 'RIV', 'Zakaria Grich', 'Davidson Guéguen'), (58, 'ASM', 'Ansu Fati', 'Matthis Abline'), (58, 'ASM', 'Aleksandr Golovin', 'Edan Diop'), (64, 'RIV', 'Loïc Guilvic Gagnon', 'Akram El Mardi'), (64, 'RIV', 'Wassim Mohamed Felfoul', 'Maxime Bertin'), (69, 'ASM', 'Takumi Minamino', 'Folarin Balogun'), (71, 'RIV', 'Enzo Baglieri', 'Enzo Peirano'), (81, 'RIV', 'Youssef Ajroud', 'Florian Baranik')], 'stats': {'Possession %': (30, 70), 'Shots': (12, 16), 'On target': (5, 11), 'Corners': (6, 4), 'Fouls': (11, 12), 'Saves': (5, 5)}}
RESULTS[('2026-12-20', 'BR1', 'GE1')] = ('2-3', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'BR1', 'GE1')] = {'ht': '1-2', 'goals': [(36, 'GE1', 'Jimmy Estève', ''), (41, 'BR1', 'Anatole Dabin (pen)', ''), (45, 'GE1', 'Loan Husson', ''), (66, 'GE1', 'Jimmy Estève', ''), ('90+4', 'BR1', 'Ali Babouzid Larbas', '')], 'cards': [(44, 'BR1', 'Axel Babonneau', 'Yellow'), (73, 'BR1', 'Mehoue Traore', 'Yellow'), (76, 'BR1', 'Louison Billeau', 'Yellow')], 'subs': [(59, 'BR1', 'David Charif', 'Jordan Battais'), (60, 'BR1', 'Maxime Bacle', 'Mathurin Maudet'), (70, 'GE1', 'Ibrahim Taounti', 'Valentin Picoulet Sonder'), (78, 'BR1', 'Ali Babouzid Larbas', 'Mehoue Traore'), (83, 'BR1', 'Emilien Bodin Paulet', 'Romain Robert'), (83, 'BR1', 'Noah Liaigre', 'Enzo Barreira'), ('90+4', 'GE1', 'Malick Diane Gastdorf', 'Loan Husson')], 'stats': {'Possession %': (42, 58), 'Shots': (9, 14), 'On target': (4, 8), 'Corners': (0, 8), 'Fouls': (20, 10), 'Saves': (4, 2)}}
RESULTS[('2026-12-20', 'FLE', 'USC')] = ('1-2', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'FLE', 'USC')] = {'ht': '0-1', 'goals': [(11, 'USC', 'Kaïs Benabdelouahed', ''), (74, 'FLE', 'Kevin Farade (pen)', ''), (85, 'USC', 'Flavio Da Silva', '')], 'cards': [(28, 'USC', 'Raimane Daou', 'Red'), (55, 'FLE', 'Cyril Khetir', 'Yellow'), (63, 'FLE', 'Antoine Petit', 'Yellow'), (67, 'USC', 'Flavio Da Silva', 'Yellow'), (73, 'USC', 'Pierre Patron', 'Yellow'), (87, 'FLE', 'Yoann Le Mehaute', 'Yellow')], 'subs': [(45, 'USC', 'Flavio Da Silva', 'Aly Sidibé'), (61, 'FLE', 'Valentin Lavigne', 'Cheikhou Cissé'), (61, 'FLE', 'Kevin Farade', 'Souleymane Anne'), (61, 'FLE', 'Heraba Gassama', 'Cyril Khetir'), (75, 'FLE', 'Jovanie Tchouatcha', 'Jean-Pierre Morgan'), (76, 'USC', 'Jules Varvat', 'Stan Janno'), (76, 'USC', 'Garland Gbelle', 'Nabil Homssa'), (82, 'USC', 'Théïs Caro', 'Baptiste Macon'), (88, 'FLE', 'Jonathan Rivas Marouani', 'Yoann Le Mehaute')], 'stats': {'Possession %': (67, 33), 'Shots': (13, 7), 'On target': (5, 4), 'Corners': (4, 5), 'Fouls': (22, 12), 'Saves': (2, 5)}}
RESULTS[('2026-12-20', 'SA4', 'RA1')] = ('1-3', {'LIM': (1, 0, 0, 0, 0, 0, 0), 'ANN': (2, 0, 0, 0, 0, 0, 0), 'END': (3, 0, 0, 0, 0, 0, 0), 'BO1': (4, 0, 0, 0, 0, 0, 0), 'RIV': (5, 0, 0, 0, 0, 0, 0), 'ASM': (6, 0, 0, 0, 0, 0, 0), 'LAT': (7, 0, 0, 0, 0, 0, 0), 'MO1': (8, 0, 0, 0, 0, 0, 0), 'SAI': (9, 0, 0, 0, 0, 0, 0), 'TRO': (10, 0, 0, 0, 0, 0, 0), 'SA1': (11, 0, 0, 0, 0, 0, 0), 'USO': (12, 0, 0, 0, 0, 0, 0), 'CAS': (13, 0, 0, 0, 0, 0, 0), 'OM': (14, 0, 0, 0, 0, 0, 0), 'NIC': (15, 0, 0, 0, 0, 0, 0), 'TFC': (16, 0, 0, 0, 0, 0, 0), 'COS': (17, 0, 0, 0, 0, 0, 0), 'AUX': (18, 0, 0, 0, 0, 0, 0), 'PON': (19, 0, 0, 0, 0, 0, 0), 'SA2': (20, 0, 0, 0, 0, 0, 0), 'NIM': (21, 0, 0, 0, 0, 0, 0), 'ASC': (22, 0, 0, 0, 0, 0, 0), 'CHA': (23, 0, 0, 0, 0, 0, 0), 'BRE': (24, 0, 0, 0, 0, 0, 0), 'LAN': (25, 0, 0, 0, 0, 0, 0), 'LMA': (26, 0, 0, 0, 0, 0, 0), 'CLE': (27, 0, 0, 0, 0, 0, 0), 'RED': (28, 0, 0, 0, 0, 0, 0), 'BR1': (29, 0, 0, 0, 0, 0, 0), 'GE1': (30, 0, 0, 0, 0, 0, 0), 'AVI': (31, 0, 0, 0, 0, 0, 0), 'ANG': (32, 0, 0, 0, 0, 0, 0), 'SAB': (33, 0, 0, 0, 0, 0, 0), 'REN': (34, 0, 0, 0, 0, 0, 0), 'VER': (35, 0, 0, 0, 0, 0, 0), 'NAN': (36, 0, 0, 0, 0, 0, 0), 'STA': (37, 0, 0, 0, 0, 0, 0), 'LOR': (38, 0, 0, 0, 0, 0, 0), 'FLE': (39, 0, 0, 0, 0, 0, 0), 'USC': (40, 0, 0, 0, 0, 0, 0), 'SA3': (41, 0, 0, 0, 0, 0, 0), 'PSG': (42, 0, 0, 0, 0, 0, 0), 'THA': (43, 0, 0, 0, 0, 0, 0), 'USQ': (44, 0, 0, 0, 0, 0, 0), 'REI': (45, 0, 0, 0, 0, 0, 0), 'RCL': (46, 0, 0, 0, 0, 0, 0), 'CH1': (47, 0, 0, 0, 0, 0, 0), 'SAE': (48, 0, 0, 0, 0, 0, 0), 'SA4': (49, 0, 0, 0, 0, 0, 0), 'RA1': (50, 0, 0, 0, 0, 0, 0), 'ST1': (51, 0, 0, 0, 0, 0, 0), 'ROU': (52, 0, 0, 0, 0, 0, 0), 'OL': (53, 0, 0, 0, 0, 0, 0), 'ASN': (54, 0, 0, 0, 0, 0, 0), 'RA2': (55, 0, 0, 0, 0, 0, 0), 'HAC': (56, 0, 0, 0, 0, 0, 0), 'LES': (57, 0, 0, 0, 0, 0, 0), 'SA5': (58, 0, 0, 0, 0, 0, 0), 'VA1': (59, 0, 0, 0, 0, 0, 0), 'LIL': (60, 0, 0, 0, 0, 0, 0), 'OBE': (61, 0, 0, 0, 0, 0, 0), 'STR': (62, 0, 0, 0, 0, 0, 0), 'PFC': (63, 0, 0, 0, 0, 0, 0), 'SOC': (64, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-20', 'SA4', 'RA1')] = {'ht': '1-2', 'goals': [(5, 'RA1', 'Alexis Chaillet', ''), (18, 'RA1', 'Alexis Chaillet', ''), (41, 'SA4', 'Enzo Hairion', ''), (65, 'RA1', 'Alexis Chaillet', '')], 'cards': [(11, 'SA4', 'Asik Hasib', 'Yellow')], 'subs': [(59, 'RA1', 'Maxence Verquin', 'Maramadou-Lamine Kaba'), (59, 'RA1', 'Victor Tilliez', 'Naïm-Karim Cissokho'), (61, 'SA4', 'Louis Beaucamp', 'Asik Hasib'), (63, 'RA1', 'Kalpi Ouattara', 'Maka Gakou'), (70, 'SA4', 'Argjend Mernica', 'Luca Strobbe'), (70, 'SA4', 'Rémi Lebigot', 'Gregor Geru'), (80, 'RA1', 'Dariel Alberto Bernal Madruga', 'Alexis Chaillet'), (82, 'SA4', 'Julien Perrault', 'Raphaël Flahaut'), (82, 'SA4', 'Hugo Dubreucq', 'Lucas Telliez')], 'stats': {'Possession %': (50, 50), 'Shots': (9, 9), 'On target': (3, 4), 'Corners': (7, 0), 'Fouls': (20, 12), 'Saves': (1, 2)}}
H2H[frozenset({'LAT', 'MO1'})] = [('19 Dec 2026', 'MO1', 4, 2, 'LAT', 'Coupe de France')]
H2H[frozenset({'REI', 'RCL'})] = [('20 Dec 2026', 'RCL', 2, 0, 'REI', 'Coupe de France')]


# ---- 32es results not on the live feed (ouest-france.fr / lensois.com, 21 Dec 2026)
RESULTS[("2026-12-19", "MO1", "LAT")] = ("4-2", dict(TABLE))
RESULTS[("2026-12-19", "RA2", "HAC")] = ("1-2", dict(TABLE))
RESULTS[("2026-12-20", "REI", "RCL")] = ("0-2", dict(TABLE))


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'AVI', 'NIC'})] = []
H2H[frozenset({'BRE', 'REN'})] = [('06 Dec 2026', 'REN', 4, 3, 'BRE', 'French Ligue 1'), ('04 Apr 2026', 'BRE', 3, 4, 'REN', 'French Ligue 1'), ('13 Dec 2025', 'REN', 3, 1, 'BRE', 'French Ligue 1'), ('18 Jan 2025', 'REN', 1, 2, 'BRE', 'French Ligue 1'), ('19 Oct 2024', 'BRE', 1, 1, 'REN', 'French Ligue 1')]
H2H[frozenset({'CH1', 'ASM'})] = [('01 Feb 2017', 'CH1', 4, 5, 'ASM', 'Coupe de France, after extra time')]
H2H[frozenset({'CLE', 'LMA'})] = [('17 Apr 2026', 'LMA', 1, 0, 'CLE', 'French Ligue 2'), ('26 Sep 2025', 'CLE', 1, 1, 'LMA', 'French Ligue 2'), ('02 Nov 2019', 'CLE', 0, 1, 'LMA', 'French Ligue 2')]
H2H[frozenset({'END', 'OL'})] = []
H2H[frozenset({'GE1', 'ANN'})] = []
H2H[frozenset({'LES', 'LOR'})] = []
H2H[frozenset({'LIL', 'TRO'})] = [('13 Sep 2026', 'LIL', 2, 0, 'TRO', 'French Ligue 1'), ('03 Jun 2023', 'TRO', 1, 1, 'LIL', 'French Ligue 1'), ('15 Jan 2023', 'LIL', 5, 1, 'TRO', 'French Ligue 1'), ('08 Jan 2023', 'LIL', 2, 0, 'TRO', 'Coupe de France'), ('01 May 2022', 'TRO', 3, 0, 'LIL', 'French Ligue 1')]
H2H[frozenset({'NIM', 'MO1'})] = [('14 Mar 2021', 'NIM', 1, 1, 'MO1', 'French Ligue 1'), ('04 Oct 2020', 'MO1', 0, 1, 'NIM', 'French Ligue 1'), ('25 Sep 2019', 'MO1', 1, 0, 'NIM', 'French Ligue 1'), ('03 Feb 2019', 'NIM', 1, 1, 'MO1', 'French Ligue 1'), ('30 Sep 2018', 'MO1', 3, 0, 'NIM', 'French Ligue 1')]
H2H[frozenset({'RA1', 'SA2'})] = []
H2H[frozenset({'RCL', 'AUX'})] = [('22 Aug 2026', 'RCL', 5, 2, 'AUX', 'French Ligue 1'), ('17 Jan 2026', 'RCL', 1, 0, 'AUX', 'French Ligue 1'), ('04 Oct 2025', 'AUX', 1, 2, 'RCL', 'French Ligue 1'), ('27 Apr 2025', 'RCL', 0, 4, 'AUX', 'French Ligue 1'), ('14 Dec 2024', 'AUX', 2, 2, 'RCL', 'French Ligue 1')]
H2H[frozenset({'SA1', 'SOC'})] = []
H2H[frozenset({'ST1', 'VER'})] = []
H2H[frozenset({'STR', 'HAC'})] = [('28 Nov 2026', 'HAC', 1, 3, 'STR', 'French Ligue 1'), ('08 Feb 2026', 'HAC', 2, 1, 'STR', 'French Ligue 1'), ('14 Sep 2025', 'STR', 1, 0, 'HAC', 'French Ligue 1'), ('17 May 2025', 'STR', 2, 3, 'HAC', 'French Ligue 1'), ('15 Dec 2024', 'HAC', 0, 3, 'STR', 'French Ligue 1')]
H2H[frozenset({'THA', 'OM'})] = []
H2H[frozenset({'USC', 'PSG'})] = []

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'CLE', 'LMA'})] = [('17 Apr 2026', 'LMA', 1, 0, 'CLE', 'French Ligue 2'), ('26 Sep 2025', 'CLE', 1, 1, 'LMA', 'French Ligue 2'), ('02 Nov 2019', 'CLE', 0, 1, 'LMA', 'French Ligue 2'), ('08 Feb 2013', 'CLE', 1, 1, 'LMA', 'French Ligue 2'), ('31 Aug 2012', 'LMA', 3, 1, 'CLE', 'French Ligue 2')]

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
        return "Kick-off time to be confirmed by the FFF. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - CDF ({md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-02-03", None, "🇫🇷 CDF Round of 16"),
    ("2027-03-03", None, "🇫🇷 CDF Quarter-finals"),
    ("2027-04-21", None, "🇫🇷 CDF Semi-finals"),
    ("2027-05-15", None, "🇫🇷 CDF FINAL"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Coupe de France//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Paris",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Coupe de France fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:coupedefrance-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
        out += ["BEGIN:VEVENT", f"UID:coupedefrance-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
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


write("coupedefrance.ics", build_ics(ALL, "Coupe de France (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Coupe de France · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("🇫🇷 Coupe de France calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🏆 CDF ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Coupe de France {SEASON} calendar</title>
{_share.head("coupedefrance")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#002395;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#6b8cff;--pre:#262626}}}}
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
.tag.next{{background:#dfe5fd;color:#002395}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><span class="cur">🏆 Cups</span><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>🇫🇷 Coupe de France {SEASON} calendar</h1>
<p class="sub">All times French time (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("coupedefrance")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>Round dates</h2>\n<div class="box">{KO_HTML}</div>
<footer>Finished matches show the match report · later-round dates are in every club's calendar until the draws decide the ties.<br>Unofficial fan-made calendar, not affiliated with the organisers or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('CDF ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('coupedefrance.ics', 'All Coupe de France matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('coupedefrance_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('coupedefrance_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("coupedefrance")}
</body></html>"""
write("index.html", _share.finish(page, "coupedefrance"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote coupedefrance/coupedefrance.ics, {len(CLUBS)} team feeds, index.html")
