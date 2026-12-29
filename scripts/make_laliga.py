"""La Liga auto-updating calendar.

Builds (in the repository root):
  laliga.ics          all matches
  teams/<CODE>.ics    one calendar per club (only that club's matches)
  index.html          preview page with team checkboxes (Spain time)

All data lives in this file. See docs/UPDATING.md for the after-match routine.
"""
import html as _h
import json as _json
import os
import share as _share
import urllib.parse as _up
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "laliga")
SITE = "sultan-gaming.github.io/football-calendars/laliga"
MADRID = ZoneInfo("Europe/Madrid")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ALA": "Deportivo Alavés", "ATH": "Athletic Club", "ATM": "Atlético de Madrid",
    "BAR": "FC Barcelona", "BET": "Real Betis", "CEL": "Celta de Vigo",
    "DEP": "Deportivo de La Coruña", "ELC": "Elche", "ESP": "Espanyol",
    "GET": "Getafe", "LEV": "Levante", "MAL": "Málaga", "OSA": "Osasuna",
    "RAC": "Racing de Santander", "RAY": "Rayo Vallecano", "RMA": "Real Madrid",
    "RSO": "Real Sociedad", "SEV": "Sevilla", "VAL": "Valencia", "VIL": "Villarreal",
}
CITY = {
    "ALA": "Vitoria-Gasteiz", "ATH": "Bilbao", "ATM": "Madrid", "BAR": "Barcelona",
    "BET": "Seville", "CEL": "Vigo", "DEP": "A Coruña", "ELC": "Elche",
    "ESP": "Cornellà (Barcelona)", "GET": "Getafe (Madrid)", "LEV": "Valencia",
    "MAL": "Málaga", "OSA": "Pamplona", "RAC": "Santander", "RAY": "Madrid",
    "RMA": "Madrid", "RSO": "San Sebastián", "SEV": "Seville", "VAL": "Valencia",
    "VIL": "Villarreal",
}
COLOUR = {  # home shirts as heart emoji (closest colours)
    "ALA": "💙💙", "ATH": "❤️🖤", "ATM": "❤️🤍", "BAR": "❤️💙", "BET": "💚🤍",
    "CEL": "🩵🩵", "DEP": "💙🤍", "ELC": "🤍💚", "ESP": "🤍💙", "GET": "💙🖤",
    "LEV": "💙❤️", "MAL": "🩵🤍", "OSA": "❤️💙", "RAC": "💚💚", "RAY": "🤍❤️",
    "RMA": "🤍💛", "RSO": "💙🤍", "SEV": "🤍🤍", "VAL": "🤍🖤", "VIL": "💛💛",
}

# ---------------------------------------------------------------- standings
# code: (pos, P, W, D, L, GD, Pts)   official LaLiga table
AS_OF = "21 Dec 2026, after ATH 2-1 BET (Matchday 17 complete)"
TABLE = {
    "BAR": (1, 18, 17, 0, 1, 53, 51),
    "RMA": (2, 18, 14, 1, 3, 33, 43),
    "ATM": (3, 18, 12, 2, 4, 17, 38),
    "BET": (4, 17, 9, 4, 4, 4, 31),
    "SEV": (5, 17, 8, 5, 4, 9, 29),
    "ATH": (6, 17, 7, 6, 4, 10, 27),
    "VIL": (7, 17, 8, 3, 6, 8, 27),
    "RSO": (8, 18, 8, 1, 9, -9, 25),
    "ALA": (9, 17, 6, 6, 5, 3, 24),
    "ESP": (10, 17, 5, 6, 6, 2, 21),
    "RAY": (11, 17, 6, 3, 8, -11, 21),
    "RAC": (12, 17, 6, 3, 8, -15, 21),
    "DEP": (13, 17, 4, 7, 6, -7, 19),
    "OSA": (14, 17, 5, 4, 8, -15, 19),
    "VAL": (15, 17, 4, 5, 8, -10, 17),
    "GET": (16, 17, 4, 4, 9, -17, 16),
    "CEL": (17, 17, 2, 8, 7, -7, 14),
    "LEV": (18, 17, 2, 7, 8, -9, 13),
    "ELC": (19, 17, 2, 6, 9, -11, 12),
    "MAL": (20, 17, 0, 5, 12, -28, 5),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until LaLiga sets the time.
FIX = [
    ("2027-01-10", "15:15", "VAL", "MAL", 19),
    ("2027-01-10", "15:15", "ESP", "BET", 19),
    ("2027-01-11", "20:00", "SEV", "CEL", 19),
    ("2027-01-10", "13:00", "ALA", "RSO", 19),
    ("2027-01-09", "13:00", "ATM", "RAC", 19),
    ("2027-01-09", "15:15", "DEP", "RAY", 19),
    ("2027-01-10", "20:00", "OSA", "BAR", 19),
    ("2027-01-09", "20:00", "RMA", "LEV", 19),
    ("2027-01-08", "20:00", "ELC", "GET", 19),
    ("2027-01-10", "17:30", "ATH", "VIL", 19),
    ("2026-12-14", "20:00", "ESP", "CEL", 16),
    ("2026-12-19", "13:00", "SEV", "RAC", 17), ("2026-12-19", "15:15", "VAL", "ESP", 17),
    ("2026-12-19", "17:30", "OSA", "VIL", 17), ("2026-12-19", "20:00", "BAR", "RSO", 17),
    ("2026-12-20", "13:00", "RAY", "MAL", 17), ("2026-12-20", "15:15", "CEL", "ATM", 17),
    ("2026-12-20", "17:30", "GET", "LEV", 17), ("2026-12-20", "17:30", "ALA", "ELC", 17),
    ("2026-12-20", "20:00", "DEP", "RMA", 17), ("2026-12-21", "20:00", "ATH", "BET", 17),
    ("2027-01-02", "13:00", "RAY", "ATM", 18), ("2027-01-02", "15:15", "LEV", "VAL", 18),
    ("2027-01-02", "17:30", "RSO", "OSA", 18), ("2027-01-02", "20:00", "ESP", "BAR", 18),
    ("2027-01-03", "13:00", "VIL", "SEV", 18), ("2027-01-03", "15:15", "RMA", "GET", 18),
    ("2027-01-03", "17:30", "RAC", "ATH", 18), ("2027-01-03", "17:30", "MAL", "ELC", 18),
    ("2027-01-03", "20:00", "CEL", "DEP", 18), ("2027-01-04", "20:00", "BET", "ALA", 18),
    ("2027-01-15", "20:00", "LEV", "ESP", 20),
    ("2027-01-16", "13:00", "VIL", "ALA", 20),
    ("2027-01-16", "15:15", "ATM", "RSO", 20),
    ("2027-01-16", "17:30", "BET", "DEP", 20),
    ("2027-01-16", "20:00", "MAL", "RMA", 20),
    ("2027-01-17", "13:00", "GET", "ATH", 20),
    ("2027-01-17", "15:15", "BAR", "ELC", 20),
    ("2027-01-17", "17:30", "RAY", "SEV", 20),
    ("2027-01-17", "20:00", "CEL", "VAL", 20),
    ("2027-01-18", "20:00", "RAC", "OSA", 20),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {
    frozenset({"ESP", "CEL"}): [
        ("14 Feb 2026", "ESP", 2, 2, "CEL", "LaLiga"),
        ("30 Nov 2025", "CEL", 0, 1, "ESP", "LaLiga"),
        ("12 Apr 2025", "CEL", 0, 2, "ESP", "LaLiga"),
        ("30 Nov 2024", "ESP", 3, 1, "CEL", "LaLiga"),
        ("18 Mar 2023", "ESP", 1, 3, "CEL", "LaLiga"),
    ],
}


# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-14', 'ESP', 'CEL')] = ('14 Dec 2026, before ESP vs CEL', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 16, 7, 5, 4, 5, 26), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ALA': (9, 16, 5, 6, 5, 1, 21), 'RAC': (10, 16, 6, 3, 7, -11, 21), 'DEP': (11, 16, 4, 7, 5, -4, 19), 'OSA': (12, 16, 5, 4, 7, -13, 19), 'RAY': (13, 16, 5, 3, 8, -12, 18), 'ESP': (14, 15, 4, 5, 6, 0, 17), 'VAL': (15, 16, 4, 5, 7, -8, 17), 'CEL': (16, 15, 2, 7, 6, -5, 13), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-14', 'ESP', 'CEL')] = ('1-1', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 16, 7, 5, 4, 5, 26), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ALA': (9, 16, 5, 6, 5, 1, 21), 'RAC': (10, 16, 6, 3, 7, -11, 21), 'DEP': (11, 16, 4, 7, 5, -4, 19), 'OSA': (12, 16, 5, 4, 7, -13, 19), 'ESP': (13, 16, 4, 6, 6, 0, 18), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 16, 4, 5, 7, -8, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
DETAILS[('2026-12-14', 'ESP', 'CEL')] = {'ht': '1-0', 'goals': [(16, 'ESP', 'Javi Hernandez', 'Roberto Fernández'), (84, 'CEL', 'Ilaix Moriba', 'Williot Swedberg')], 'cards': [(25, 'CEL', 'Javi Rodríguez', 'Yellow'), (48, 'ESP', 'Javi Hernandez', 'Yellow'), ('90+2', 'CEL', 'Ferran Jutglà', 'Yellow'), ('90+3', 'CEL', 'Aleix Febas', 'Yellow'), ('90+4', 'CEL', 'Aleix Febas', 'Red')], 'subs': [(62, 'CEL', 'Sergio Carreira', 'Javi Rodríguez'), (62, 'CEL', 'Williot Swedberg', 'Javi Galán'), (70, 'ESP', 'Jofre Carreras', 'Marcos Fernández'), (70, 'ESP', 'Pol Lozano', 'Alejandro Santiago'), (79, 'CEL', 'Ilaix Moriba', 'Marcos Alonso'), (83, 'ESP', 'Tyrhys Dolan', 'Bryan Zaragoza'), (83, 'ESP', 'Leandro Cabrera', 'Javi Hernandez'), (89, 'CEL', 'Couhaib Driouech', 'Hugo Álvarez'), (89, 'CEL', 'Hugo González', 'Pablo Durán'), (89, 'ESP', 'Javier Puado', 'Roger Hinojo')], 'stats': {'Possession %': (53, 47), 'Shots': (21, 13), 'On target': (6, 4), 'Corners': (11, 7), 'Fouls': (18, 13), 'Saves': (3, 5)}}
BEFORE[('2026-12-19', 'SEV', 'RAC')] = ('19 Dec 2026, before SEV vs RAC', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 16, 7, 5, 4, 5, 26), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ALA': (9, 16, 5, 6, 5, 1, 21), 'RAC': (10, 16, 6, 3, 7, -11, 21), 'DEP': (11, 16, 4, 7, 5, -4, 19), 'OSA': (12, 16, 5, 4, 7, -13, 19), 'ESP': (13, 16, 4, 6, 6, 0, 18), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 16, 4, 5, 7, -8, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-19', 'SEV', 'RAC')] = ('4-0', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ALA': (9, 16, 5, 6, 5, 1, 21), 'RAC': (10, 17, 6, 3, 8, -15, 21), 'DEP': (11, 16, 4, 7, 5, -4, 19), 'OSA': (12, 16, 5, 4, 7, -13, 19), 'ESP': (13, 16, 4, 6, 6, 0, 18), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 16, 4, 5, 7, -8, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
DETAILS[('2026-12-19', 'SEV', 'RAC')] = {'ht': '2-0', 'goals': [(14, 'SEV', 'Robbie Ure', ''), (34, 'SEV', 'Rubén Vargas', 'Jon Guridi'), (83, 'SEV', 'Giorgi Kochorashvili', 'Chidera Ejuke'), (90, 'SEV', 'Marc Scuri', 'Giorgi Kochorashvili')], 'cards': [(40, 'RAC', 'Facundo González', 'Yellow'), (47, 'RAC', 'Pedro Felipe', 'Yellow'), (61, 'RAC', 'Iñigo Vicente', 'Yellow'), (72, 'SEV', 'Lucien Agoumé', 'Yellow'), (80, 'SEV', 'Isaac Romero', 'Yellow')], 'subs': [(45, 'RAC', 'Jorge Castellanos Del Olmo', 'Iker Luque'), (45, 'RAC', 'Aarón Martín', 'Facundo González'), (58, 'RAC', 'Asier Villalibre', 'Sergio Canales'), (66, 'SEV', 'Isaac Romero', 'Robbie Ure'), (73, 'SEV', 'Giorgi Kochorashvili', 'Jon Guridi'), (73, 'SEV', 'Chidera Ejuke', 'Rubén Vargas'), (75, 'RAC', 'Matteo Prati', 'Iñigo Vicente'), (85, 'RAC', 'Juan Carlos Arana', 'Yassir Zabiri'), (85, 'SEV', 'Manu Bueno', 'Lucien Agoumé'), (85, 'SEV', 'Marc Scuri', 'Felix Correia')], 'stats': {'Possession %': (40, 60), 'Shots': (23, 11), 'On target': (10, 3), 'Corners': (6, 2), 'Fouls': (19, 7), 'Saves': (3, 7)}, 'attendance': '34,592'}
BEFORE[('2026-12-19', 'VAL', 'ESP')] = ('19 Dec 2026, before VAL vs ESP', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ALA': (9, 16, 5, 6, 5, 1, 21), 'RAC': (10, 17, 6, 3, 8, -15, 21), 'DEP': (11, 16, 4, 7, 5, -4, 19), 'OSA': (12, 16, 5, 4, 7, -13, 19), 'ESP': (13, 16, 4, 6, 6, 0, 18), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 16, 4, 5, 7, -8, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-19', 'VAL', 'ESP')] = ('0-2', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 16, 5, 4, 7, -13, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
DETAILS[('2026-12-19', 'VAL', 'ESP')] = {'ht': '0-2', 'goals': [(9, 'ESP', 'Roberto Fernández', 'Bryan Zaragoza'), ('45+1', 'ESP', 'Copete (own goal)', '')], 'cards': [(32, 'VAL', 'César Tárrega', 'Yellow'), (37, 'VAL', 'Umar Sadiq', 'Yellow'), (45, 'VAL', 'Luis Rioja', 'Yellow'), (47, 'ESP', 'Vanja Drkusic', 'Yellow'), (51, 'VAL', 'Javi Guerra', 'Yellow'), (66, 'VAL', 'Arnau Martínez', 'Yellow'), ('90+1', 'ESP', 'Marcos Fernández', 'Yellow')], 'subs': [(57, 'VAL', 'David Otorbi', 'Luis Rioja'), (58, 'VAL', 'Arnau Martínez', 'Pablo Maffeo'), (64, 'VAL', 'Pepelu', 'Copete'), (73, 'ESP', 'Urko Gonzalez', 'Bryan Zaragoza'), (73, 'ESP', 'Alejandro Santiago', 'Edu Expósito'), (75, 'VAL', 'Harvey Elliott', 'José Gayà'), (75, 'VAL', 'Jesús Vázquez', 'Guido Rodríguez'), (80, 'ESP', 'Marcos Fernández', 'Roberto Fernández'), (80, 'ESP', 'Pere Milla', 'Javi Hernandez'), (84, 'ESP', 'Leandro Cabrera', 'Vanja Drkusic')], 'stats': {'Possession %': (51, 49), 'Shots': (14, 13), 'On target': (4, 6), 'Corners': (7, 7), 'Fouls': (19, 10), 'Saves': (6, 5)}, 'attendance': '43,723'}
BEFORE[('2026-12-19', 'OSA', 'VIL')] = ('19 Dec 2026, before OSA vs VIL', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'RSO': (6, 17, 8, 1, 8, -6, 25), 'ATH': (7, 16, 6, 6, 4, 9, 24), 'VIL': (8, 16, 7, 3, 6, 6, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 16, 5, 4, 7, -13, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-19', 'OSA', 'VIL')] = ('1-3', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 17, 8, 1, 8, -6, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 17, 5, 4, 8, -15, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
DETAILS[('2026-12-19', 'OSA', 'VIL')] = {'ht': '1-3', 'goals': [(5, 'OSA', 'Aimar Oroz', ''), (8, 'VIL', 'Carlos Romero', ''), (31, 'VIL', 'Georges Mikautadze', 'Nicolas Pépé'), (35, 'VIL', 'Georges Mikautadze', 'Sergi Cardona')], 'cards': [(18, 'OSA', 'Ante Budimir', 'Yellow'), (20, 'VIL', 'Santi Comesaña', 'Yellow'), (30, 'VIL', 'Logan Costa', 'Yellow'), (45, 'OSA', 'Aimar Oroz', 'Yellow'), ('45+5', 'OSA', 'Enzo Boyomo', 'Red'), ('45+8', 'VIL', 'Nicolas Pépé', 'Yellow'), ('45+8', 'OSA', 'Jon Moncayola', 'Yellow'), (69, 'VIL', 'Alex Freeman', 'Yellow'), (69, 'OSA', 'Diego Rico', 'Yellow')], 'subs': [(45, 'OSA', 'Jorge Herrando', 'Moi Gómez'), (58, 'VIL', 'Gerard Moreno', 'Nicolas Pépé'), (58, 'VIL', 'Ayoze Pérez', 'Carlos Romero'), (67, 'VIL', 'Nizar El Jmili', 'Alberto Moleiro'), (67, 'VIL', 'Carlos Macià', 'Santi Comesaña'), (71, 'OSA', 'Enrique Barja', 'Raúl Moro'), (71, 'OSA', 'Lucas Torró', 'Rubén García'), (83, 'OSA', 'Iñigo Arguibide', 'Jon Moncayola'), (83, 'OSA', 'Raúl García', 'Ante Budimir'), (86, 'VIL', 'Juan Foyth', 'Alex Freeman')], 'stats': {'Possession %': (35, 65), 'Shots': (15, 15), 'On target': (6, 6), 'Corners': (3, 5), 'Fouls': (11, 17), 'Saves': (3, 5)}, 'attendance': '18,359'}
BEFORE[('2026-12-19', 'BAR', 'RSO')] = ('19 Dec 2026, before BAR vs RSO', {'BAR': (1, 17, 16, 0, 1, 50, 48), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 17, 8, 1, 8, -6, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 17, 5, 4, 8, -15, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-19', 'BAR', 'RSO')] = ('3-0', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 17, 5, 4, 8, -15, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
DETAILS[('2026-12-19', 'BAR', 'RSO')] = {'ht': '2-0', 'goals': [(1, 'BAR', 'Raphinha', 'Rodri'), (5, 'BAR', 'Raphinha', ''), (51, 'BAR', 'João Cancelo', 'Raphinha')], 'cards': [(38, 'BAR', 'Gerard Martín', 'Red'), (67, 'RSO', 'Jon Martín', 'Yellow')], 'subs': [(45, 'BAR', 'João Cancelo', 'Karim Adeyemi'), (45, 'RSO', 'Yangel Herrera', 'Jon Gorrotxategi'), (56, 'RSO', 'Orri Óskarsson', 'Takefusa Kubo'), (63, 'BAR', 'Dominik Livakovic', 'Joan García'), (72, 'BAR', 'Xavi Espart', 'Raphinha'), (72, 'BAR', 'Pedri', 'Dani Olmo'), (72, 'RSO', 'Arsen Zakharyan', 'Beñat Turrientes'), (79, 'RSO', 'Daniel Díaz', 'Gonçalo Guedes'), (82, 'BAR', 'Gabriel Jesus', 'Fermín López'), (90, 'RSO', 'Ibai Aguirre', 'Mikel Oyarzabal'), (90, 'BAR', 'Gavi', 'Anthony Gordon'), (90, 'RSO', 'Jon Aramburu', 'Héctor Fort')], 'stats': {'Possession %': (61, 39), 'Shots': (20, 11), 'On target': (7, 4), 'Corners': (6, 4), 'Fouls': (8, 12), 'Saves': (4, 4)}}
BEFORE[('2026-12-20', 'RAY', 'MAL')] = ('20 Dec 2026, before RAY vs MAL', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAC': (11, 17, 6, 3, 8, -15, 21), 'DEP': (12, 16, 4, 7, 5, -4, 19), 'OSA': (13, 17, 5, 4, 8, -15, 19), 'RAY': (14, 16, 5, 3, 8, -12, 18), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 16, 0, 5, 11, -27, 5)})
RESULTS[('2026-12-20', 'RAY', 'MAL')] = ('3-2', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-20', 'RAY', 'MAL')] = {'ht': '1-1', 'goals': [(3, 'MAL', 'Adrián Niño', 'Joaquín Muñoz'), (23, 'RAY', 'Alfonso Herrero (own goal)', ''), (50, 'RAY', 'Adrià Pedrosa', ''), (52, 'RAY', 'Jorge de Frutos', 'Isi Palazón'), (82, 'MAL', 'Adrián Niño', '')], 'cards': [(25, 'MAL', 'Óscar González', 'Yellow'), (29, 'RAY', 'Andrei Ratiu', 'Yellow'), (32, 'RAY', 'Mujaid Sadick', 'Yellow'), (38, 'MAL', 'Rafa Rodríguez', 'Yellow'), ('90+3', 'RAY', 'Pathé Ciss', 'Yellow')], 'subs': [(45, 'MAL', 'Álex Pastor', 'Fernando Calero'), (66, 'RAY', 'Randy Nteka', 'Sergio Camello'), (66, 'RAY', 'Gnangoro Bouare Samake', 'Unai López'), (66, 'MAL', 'Izan Merino', 'Rafa Rodríguez'), (66, 'MAL', 'Juan Cruz', 'Joaquín Muñoz'), (78, 'RAY', 'Alexandre Alemão', 'Isi Palazón'), (78, 'RAY', 'Giorgi Tsitaishvili', 'Jorge de Frutos'), (90, 'MAL', 'Jens Cajuste', 'David Larrubia'), (90, 'MAL', 'Adrián López Molina', 'Óscar González'), (90, 'RAY', 'Marash Kumbulla', 'Óscar Valentín')], 'stats': {'Possession %': (48, 52), 'Shots': (17, 17), 'On target': (8, 4), 'Corners': (12, 7), 'Fouls': (6, 7), 'Saves': (2, 6)}}
BEFORE[('2026-12-20', 'CEL', 'ATM')] = ('20 Dec 2026, before CEL vs ATM', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 17, 11, 2, 4, 15, 35), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 16, 2, 8, 6, -5, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
RESULTS[('2026-12-20', 'CEL', 'ATM')] = ('0-2', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 17, 2, 8, 7, -7, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-20', 'CEL', 'ATM')] = {'ht': '0-1', 'goals': [('45+2', 'ATM', 'Marcos Llorente', 'Cristian Romero'), (84, 'ATM', 'Dávid Hancko', 'Jonathan David')], 'cards': [(33, 'CEL', 'Hugo Burcio', 'Yellow'), (42, 'CEL', 'Ilaix Moriba', 'Yellow'), (71, 'ATM', 'Cristian Romero', 'Yellow'), (73, 'ATM', 'Dávid Hancko', 'Yellow'), ('90+1', 'ATM', 'Johnny Cardoso', 'Yellow')], 'subs': [(45, 'CEL', 'Marcos Alonso', 'Carl Starfelt'), (45, 'CEL', 'Andrés Antañón', 'Hugo Burcio'), (58, 'CEL', 'Ferran Jutglà', 'Hugo Álvarez'), (68, 'CEL', 'Jones El-Abdellaoui', 'Javi Rueda'), (69, 'ATM', 'Jonathan David', 'Arnau Ortiz'), (69, 'ATM', 'Marc Pubill', 'Lee Kang-In'), (80, 'CEL', 'Williot Swedberg', 'Ilaix Moriba'), (84, 'ATM', 'Robin Le Normand', 'Cristian Romero')], 'stats': {'Possession %': (41, 59), 'Shots': (13, 17), 'On target': (3, 6), 'Corners': (6, 8), 'Fouls': (19, 9), 'Saves': (4, 3)}, 'attendance': '20,778'}
BEFORE[('2026-12-20', 'GET', 'LEV')] = ('20 Dec 2026, before GET vs LEV', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'CEL': (16, 17, 2, 8, 7, -7, 14), 'LEV': (17, 16, 2, 7, 7, -8, 13), 'GET': (18, 16, 3, 4, 9, -18, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
RESULTS[('2026-12-20', 'GET', 'LEV')] = ('1-0', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-20', 'GET', 'LEV')] = {'ht': '0-0', 'goals': [('90+1', 'GET', 'Enes Ünal (pen)', '')], 'cards': [(2, 'GET', 'Johan Mojica', 'Yellow'), (26, 'GET', 'Dani Carvajal', 'Yellow'), (43, 'LEV', 'Nacho Pérez', 'Yellow'), (58, 'GET', 'Andrés García', 'Yellow'), (59, 'LEV', 'Iván Romero', 'Yellow'), ('90+2', 'LEV', 'Nacho Pérez', 'Red'), ('90+6', 'LEV', 'Yanis Kasonga Musuayi', 'Yellow'), ('90+7', 'GET', 'Ramón Terrats', 'Yellow')], 'subs': [(62, 'LEV', 'Etta Eyong', 'Petar Ratkov'), (66, 'GET', 'Ramón Terrats', 'Dani Carvajal'), (66, 'GET', 'Enes Ünal', 'Ivan Azón'), (75, 'LEV', 'Thiago Fernández', 'Enzo Bardeli'), (75, 'LEV', 'Víctor García', 'Hugo Sotelo'), (78, 'GET', 'Francho Serrano', 'Mario Martín'), ('90+4', 'LEV', 'Yanis Kasonga Musuayi', 'Iván Romero')], 'stats': {'Possession %': (48, 52), 'Shots': (16, 5), 'On target': (2, 2), 'Corners': (4, 2), 'Fouls': (15, 13), 'Saves': (2, 1)}, 'attendance': '7,349'}
BEFORE[('2026-12-20', 'ALA', 'ELC')] = ('20 Dec 2026, before ALA vs ELC', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ESP': (9, 17, 5, 6, 6, 2, 21), 'ALA': (10, 16, 5, 6, 5, 1, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 16, 2, 6, 8, -9, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
RESULTS[('2026-12-20', 'ALA', 'ELC')] = ('2-0', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ALA': (9, 17, 6, 6, 5, 3, 24), 'ESP': (10, 17, 5, 6, 6, 2, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 17, 2, 6, 9, -11, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-20', 'ALA', 'ELC')] = {'ht': '0-0', 'goals': [(59, 'ALA', 'Toni Martínez', 'Abde Rebbach'), (71, 'ALA', 'Lucas Boyé', 'Ángel Pérez')], 'cards': [(44, 'ALA', 'Ángel Pérez', 'Yellow'), (66, 'ALA', 'Nahuel Tenaglia', 'Yellow'), (66, 'ALA', 'Toni Martínez', 'Yellow'), (69, 'ALA', 'Abde Rebbach', 'Yellow'), ('90+2', 'ELC', 'Ezequiel Ponce', 'Yellow')], 'subs': [(41, 'ELC', 'Kevin Lomónaco', 'Pedro Bigas'), (65, 'ELC', 'Grady Diangana', 'Javier Morcillo'), (65, 'ELC', 'Abiel Osorio', 'Fer Niño'), (68, 'ALA', 'Miguel Rodríguez', 'Toni Martínez'), (69, 'ALA', 'Carles Aleñá', 'Denis Suárez'), (79, 'ELC', 'Josan', 'José Antonio Morente'), (79, 'ELC', 'Ezequiel Ponce', 'Martim Neto'), (80, 'ALA', 'Carlos Protesoni', 'Pablo Ibáñez'), (80, 'ALA', 'Xanet Oláiz', 'Jonny'), (83, 'ALA', 'Mariano Díaz', 'Lucas Boyé')], 'stats': {'Possession %': (42, 58), 'Shots': (18, 7), 'On target': (7, 2), 'Corners': (6, 1), 'Fouls': (17, 13), 'Saves': (2, 5)}, 'attendance': '15,773'}
BEFORE[('2026-12-20', 'DEP', 'RMA')] = ('20 Dec 2026, before DEP vs RMA', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 17, 13, 1, 3, 30, 40), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ALA': (9, 17, 6, 6, 5, 3, 24), 'ESP': (10, 17, 5, 6, 6, 2, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 16, 4, 7, 5, -4, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 17, 2, 6, 9, -11, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
RESULTS[('2026-12-20', 'DEP', 'RMA')] = ('0-3', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 18, 14, 1, 3, 33, 43), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ALA': (9, 17, 6, 6, 5, 3, 24), 'ESP': (10, 17, 5, 6, 6, 2, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 17, 4, 7, 6, -7, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 17, 2, 6, 9, -11, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-20', 'DEP', 'RMA')] = {'ht': '0-1', 'goals': [(20, 'RMA', 'Kylian Mbappé (pen)', ''), (65, 'RMA', 'Kylian Mbappé', 'Arda Güler'), (78, 'RMA', 'Jude Bellingham', 'Kylian Mbappé')], 'cards': [(13, 'RMA', 'Eduardo Camavinga', 'Yellow'), (84, 'DEP', 'Miguel Loureiro', 'Yellow'), (87, 'RMA', 'Kylian Mbappé', 'Yellow'), (87, 'DEP', 'Marc Casadó', 'Yellow'), (89, 'DEP', 'Adrià Altimira', 'Yellow')], 'subs': [(45, 'RMA', 'Bernardo Silva', 'Eduardo Camavinga'), (63, 'DEP', 'Luismi Cruz', 'David Mella'), (70, 'DEP', 'Marc Casadó', 'Lorenzo Amatucci'), (70, 'DEP', 'Adama Traoré', 'Mario Soriano Carreno'), (76, 'DEP', 'Riki Rodríguez', 'Diego Villares'), (76, 'DEP', 'Yeremay Hernández', 'Pierre-Emerick Aubameyang'), (81, 'RMA', 'Vinícius Júnior', 'Arda Güler'), (88, 'RMA', 'Trent Alexander-Arnold', 'Jude Bellingham'), (88, 'RMA', 'Endrick', 'Kylian Mbappé'), (89, 'RMA', 'Denzel Dumfries', 'Yan Diomande')], 'stats': {'Possession %': (44, 56), 'Shots': (14, 14), 'On target': (7, 6), 'Corners': (4, 6), 'Fouls': (17, 10), 'Saves': (3, 7)}}
BEFORE[('2026-12-21', 'ATH', 'BET')] = ('21 Dec 2026, before ATH vs BET', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 18, 14, 1, 3, 33, 43), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 16, 9, 4, 3, 5, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'VIL': (6, 17, 8, 3, 6, 8, 27), 'RSO': (7, 18, 8, 1, 9, -9, 25), 'ATH': (8, 16, 6, 6, 4, 9, 24), 'ALA': (9, 17, 6, 6, 5, 3, 24), 'ESP': (10, 17, 5, 6, 6, 2, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 17, 4, 7, 6, -7, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 17, 2, 6, 9, -11, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
RESULTS[('2026-12-21', 'ATH', 'BET')] = ('2-1', {'BAR': (1, 18, 17, 0, 1, 53, 51), 'RMA': (2, 18, 14, 1, 3, 33, 43), 'ATM': (3, 18, 12, 2, 4, 17, 38), 'BET': (4, 17, 9, 4, 4, 4, 31), 'SEV': (5, 17, 8, 5, 4, 9, 29), 'ATH': (6, 17, 7, 6, 4, 10, 27), 'VIL': (7, 17, 8, 3, 6, 8, 27), 'RSO': (8, 18, 8, 1, 9, -9, 25), 'ALA': (9, 17, 6, 6, 5, 3, 24), 'ESP': (10, 17, 5, 6, 6, 2, 21), 'RAY': (11, 17, 6, 3, 8, -11, 21), 'RAC': (12, 17, 6, 3, 8, -15, 21), 'DEP': (13, 17, 4, 7, 6, -7, 19), 'OSA': (14, 17, 5, 4, 8, -15, 19), 'VAL': (15, 17, 4, 5, 8, -10, 17), 'GET': (16, 17, 4, 4, 9, -17, 16), 'CEL': (17, 17, 2, 8, 7, -7, 14), 'LEV': (18, 17, 2, 7, 8, -9, 13), 'ELC': (19, 17, 2, 6, 9, -11, 12), 'MAL': (20, 17, 0, 5, 12, -28, 5)})
DETAILS[('2026-12-21', 'ATH', 'BET')] = {'ht': '0-1', 'goals': [(10, 'BET', 'Nelson Deossa', 'Aitor Ruibal'), (49, 'ATH', 'Robert Navarro', 'Oihan Sancet'), (66, 'ATH', 'Nico Williams (free kick)', '')], 'cards': [(44, 'ATH', 'Iñaki Williams', 'Red'), ('45+4', 'ATH', 'Aymeric Laporte', 'Yellow'), (51, 'BET', 'Junior Firpo', 'Yellow'), ('90+7', 'BET', 'Natan', 'Yellow'), ('90+7', 'BET', 'Nelson Deossa', 'Yellow')], 'subs': [(27, 'ATH', 'Peio Canales', 'Iñigo Ruiz de Galarreta'), (56, 'ATH', 'Beñat Prados', 'Beñat Gerenabarrena'), (57, 'ATH', 'Jesús Areso', 'Hugo Rincón'), (61, 'BET', 'Álvaro Fidalgo', 'Isco'), (61, 'BET', 'José Morante', 'Héctor Bellerín'), (72, 'BET', 'Rodrigo Riquelme', 'Abde Ezzalzouli'), (72, 'BET', 'Troy Parrott', 'Cucho Hernández'), (80, 'ATH', 'Mikel Jauregizar', 'Robert Navarro'), (80, 'ATH', 'Alejandro Rego', 'Peio Canales'), (81, 'BET', 'Fran García', 'Junior Firpo')], 'stats': {'Possession %': (48, 52), 'Shots': (18, 11), 'On target': (4, 4), 'Corners': (5, 3), 'Fouls': (7, 7), 'Saves': (3, 2)}}
H2H[frozenset({'ATH', 'BET'})] = [('22 Mar 2026', 'ATH', 2, 1, 'BET', 'LaLiga'), ('31 Aug 2025', 'BET', 1, 2, 'ATH', 'LaLiga'), ('02 Feb 2025', 'BET', 2, 2, 'ATH', 'LaLiga'), ('03 Nov 2024', 'ATH', 1, 1, 'BET', 'LaLiga'), ('25 Feb 2024', 'BET', 3, 1, 'ATH', 'LaLiga')]
H2H[frozenset({'BET', 'ALA'})] = [('25 Jan 2026', 'ALA', 2, 1, 'BET', 'LaLiga'), ('22 Aug 2025', 'BET', 1, 0, 'ALA', 'LaLiga'), ('18 Jan 2025', 'BET', 1, 3, 'ALA', 'LaLiga'), ('25 Aug 2024', 'ALA', 0, 0, 'BET', 'LaLiga'), ('18 Feb 2024', 'BET', 0, 0, 'ALA', 'LaLiga')]
H2H[frozenset({'CEL', 'DEP'})] = [('05 May 2018', 'CEL', 1, 1, 'DEP', 'LaLiga'), ('23 Dec 2017', 'DEP', 1, 3, 'CEL', 'LaLiga'), ('19 Mar 2017', 'DEP', 0, 1, 'CEL', 'LaLiga'), ('23 Oct 2016', 'CEL', 4, 1, 'DEP', 'LaLiga'), ('02 Apr 2016', 'CEL', 1, 1, 'DEP', 'LaLiga')]
H2H[frozenset({'ESP', 'BAR'})] = [('11 Apr 2026', 'BAR', 4, 1, 'ESP', 'LaLiga'), ('03 Jan 2026', 'ESP', 0, 2, 'BAR', 'LaLiga'), ('15 May 2025', 'ESP', 0, 2, 'BAR', 'LaLiga'), ('03 Nov 2024', 'BAR', 3, 1, 'ESP', 'LaLiga'), ('14 May 2023', 'ESP', 2, 4, 'BAR', 'LaLiga')]
H2H[frozenset({'LEV', 'VAL'})] = [('15 Feb 2026', 'LEV', 0, 2, 'VAL', 'LaLiga'), ('21 Nov 2025', 'VAL', 1, 0, 'LEV', 'LaLiga'), ('30 Apr 2022', 'VAL', 1, 1, 'LEV', 'LaLiga'), ('20 Dec 2021', 'LEV', 3, 4, 'VAL', 'LaLiga'), ('12 Mar 2021', 'LEV', 1, 0, 'VAL', 'LaLiga')]
H2H[frozenset({'MAL', 'ELC'})] = [('25 May 2025', 'ELC', 2, 0, 'MAL', 'LALIGA 2'), ('28 Sep 2024', 'MAL', 0, 3, 'ELC', 'LALIGA 2'), ('01 Feb 2020', 'ELC', 2, 0, 'MAL', 'LALIGA 2'), ('24 Nov 2019', 'MAL', 3, 3, 'ELC', 'LALIGA 2'), ('08 Jun 2019', 'MAL', 3, 0, 'ELC', 'LALIGA 2')]
H2H[frozenset({'RAC', 'ATH'})] = [('22 Dec 2016', 'ATH', 3, 0, 'RAC', 'Copa del Rey'), ('01 Dec 2016', 'RAC', 1, 2, 'ATH', 'Copa del Rey'), ('22 Apr 2012', 'RAC', 0, 1, 'ATH', 'LaLiga'), ('11 Dec 2011', 'ATH', 1, 1, 'RAC', 'LaLiga'), ('21 May 2011', 'RAC', 1, 2, 'ATH', 'LaLiga')]
H2H[frozenset({'RAY', 'ATM'})] = [('15 Feb 2026', 'RAY', 3, 0, 'ATM', 'LaLiga'), ('24 Sep 2025', 'ATM', 3, 2, 'RAY', 'LaLiga'), ('24 Apr 2025', 'ATM', 3, 0, 'RAY', 'LaLiga'), ('22 Sep 2024', 'RAY', 1, 1, 'ATM', 'LaLiga'), ('31 Jan 2024', 'ATM', 2, 1, 'RAY', 'LaLiga')]
H2H[frozenset({'RMA', 'GET'})] = [('02 Mar 2026', 'RMA', 0, 1, 'GET', 'LaLiga'), ('19 Oct 2025', 'GET', 0, 1, 'RMA', 'LaLiga'), ('23 Apr 2025', 'GET', 0, 1, 'RMA', 'LaLiga'), ('01 Dec 2024', 'RMA', 2, 0, 'GET', 'LaLiga'), ('01 Feb 2024', 'GET', 0, 2, 'RMA', 'LaLiga')]
H2H[frozenset({'RSO', 'OSA'})] = [('15 Mar 2026', 'RSO', 3, 1, 'OSA', 'LaLiga'), ('13 Jan 2026', 'RSO', 2, 2, 'OSA', 'Copa del Rey'), ('22 Nov 2025', 'OSA', 1, 3, 'RSO', 'LaLiga'), ('06 Feb 2025', 'RSO', 2, 0, 'OSA', 'Copa del Rey'), ('02 Feb 2025', 'OSA', 2, 1, 'RSO', 'LaLiga')]
H2H[frozenset({'VIL', 'SEV'})] = [('13 May 2026', 'VIL', 2, 3, 'SEV', 'LaLiga'), ('23 Sep 2025', 'SEV', 1, 2, 'VIL', 'LaLiga'), ('25 May 2025', 'VIL', 4, 2, 'SEV', 'LaLiga'), ('23 Aug 2024', 'SEV', 1, 2, 'VIL', 'LaLiga'), ('11 May 2024', 'VIL', 3, 2, 'SEV', 'LaLiga')]

TBC_RAW = """
2027-01-24|RMA|BET|21 2027-01-24|GET|OSA|21 2027-01-24|VAL|SEV|21 2027-01-24|ELC|RAY|21 2027-01-24|ALA|BAR|21
2027-01-24|RSO|MAL|21 2027-01-24|RAC|CEL|21 2027-01-24|ATH|LEV|21 2027-01-24|ESP|VIL|21 2027-01-24|DEP|ATM|21
2027-01-31|BET|ELC|22 2027-01-31|RAY|RMA|22 2027-01-31|ATM|ESP|22 2027-01-31|CEL|GET|22 2027-01-31|VIL|RAC|22
2027-01-31|LEV|RSO|22 2027-01-31|BAR|VAL|22 2027-01-31|SEV|ATH|22 2027-01-31|OSA|DEP|22 2027-01-31|MAL|ALA|22
2027-02-07|ATH|OSA|23 2027-02-07|ALA|CEL|23 2027-02-07|BET|SEV|23 2027-02-07|ELC|LEV|23 2027-02-07|ESP|RAY|23
2027-02-07|GET|VIL|23 2027-02-07|DEP|MAL|23 2027-02-07|VAL|RAC|23
2027-02-14|SEV|ESP|24 2027-02-14|OSA|ATM|24 2027-02-14|CEL|RAY|24 2027-02-14|VIL|BAR|24 2027-02-14|RSO|BET|24
2027-02-14|ELC|DEP|24 2027-02-14|VAL|ALA|24 2027-02-14|LEV|MAL|24 2027-02-14|RAC|GET|24 2027-02-14|RMA|ATH|24
2027-02-21|ALA|RAC|25 2027-02-21|MAL|BET|25 2027-02-21|VIL|VAL|25 2027-02-21|BAR|LEV|25 2027-02-21|ATH|CEL|25
2027-02-21|ESP|OSA|25 2027-02-21|SEV|RMA|25 2027-02-21|ATM|ELC|25 2027-02-21|DEP|RSO|25 2027-02-21|RAY|GET|25
2027-02-28|CEL|ESP|26 2027-02-28|LEV|DEP|26 2027-02-28|MAL|ATM|26 2027-02-28|OSA|SEV|26 2027-02-28|RMA|VAL|26
2027-02-28|GET|ALA|26 2027-02-28|ATH|BAR|26 2027-02-28|RAC|RAY|26 2027-02-28|BET|VIL|26 2027-02-28|RSO|ELC|26
2027-03-07|BAR|BET|27 2027-03-07|ELC|MAL|27 2027-03-07|ALA|ATH|27 2027-03-07|RAY|OSA|27 2027-03-07|SEV|RSO|27
2027-03-07|ATM|CEL|27 2027-03-07|VIL|RMA|27 2027-03-07|VAL|LEV|27 2027-03-07|DEP|GET|27 2027-03-07|ESP|RAC|27
2027-03-14|OSA|CEL|28 2027-03-14|ELC|VIL|28 2027-03-14|ALA|SEV|28 2027-03-14|ATH|VAL|28 2027-03-14|BET|LEV|28
2027-03-14|RAC|ATM|28 2027-03-14|MAL|RAY|28 2027-03-14|GET|RSO|28 2027-03-14|BAR|DEP|28 2027-03-14|RMA|ESP|28
2027-03-21|VIL|MAL|29 2027-03-21|SEV|ELC|29 2027-03-21|LEV|OSA|29 2027-03-21|CEL|RMA|29 2027-03-21|RAY|BAR|29
2027-03-21|RSO|ALA|29 2027-03-21|ESP|ATH|29 2027-03-21|RAC|BET|29 2027-03-21|VAL|DEP|29 2027-03-21|ATM|GET|29
2027-04-04|LEV|RAY|30 2027-04-04|BAR|SEV|30 2027-04-04|MAL|OSA|30 2027-04-04|ATH|RAC|30 2027-04-04|DEP|VIL|30
2027-04-04|RSO|VAL|30 2027-04-04|ELC|ALA|30 2027-04-04|RMA|ATM|30 2027-04-04|GET|ESP|30 2027-04-04|BET|CEL|30
2027-04-11|RAY|RSO|31 2027-04-11|ESP|MAL|31 2027-04-11|VIL|ATH|31 2027-04-11|ALA|BET|31 2027-04-11|VAL|GET|31
2027-04-11|SEV|DEP|31 2027-04-11|CEL|ELC|31 2027-04-11|RAC|BAR|31 2027-04-11|OSA|RMA|31 2027-04-11|ATM|LEV|31
2027-04-18|ATM|SEV|32 2027-04-18|BAR|ESP|32 2027-04-18|LEV|VIL|32 2027-04-18|RSO|RAC|32 2027-04-18|MAL|VAL|32
2027-04-18|DEP|CEL|32 2027-04-18|ELC|OSA|32 2027-04-18|ALA|RAY|32 2027-04-18|BET|ATH|32 2027-04-18|GET|RMA|32
2027-04-21|GET|BET|33 2027-04-21|VAL|RAY|33 2027-04-21|CEL|BAR|33 2027-04-21|OSA|ALA|33 2027-04-21|RMA|ELC|33
2027-04-21|ATH|DEP|33 2027-04-21|RAC|MAL|33 2027-04-21|VIL|ATM|33 2027-04-21|SEV|LEV|33 2027-04-21|ESP|RSO|33
2027-05-02|DEP|RAC|34 2027-05-02|CEL|SEV|34 2027-05-02|RSO|ATH|34 2027-05-02|BAR|OSA|34 2027-05-02|RAY|VIL|34
2027-05-02|MAL|GET|34 2027-05-02|BET|VAL|34 2027-05-02|ELC|ESP|34 2027-05-02|LEV|RMA|34 2027-05-02|ATM|ALA|34
2027-05-09|VAL|ATM|35 2027-05-09|OSA|RSO|35 2027-05-09|ALA|LEV|35 2027-05-09|ATH|MAL|35 2027-05-09|RAC|SEV|35
2027-05-09|RAY|DEP|35 2027-05-09|BET|ESP|35 2027-05-09|RMA|BAR|35 2027-05-09|GET|ELC|35 2027-05-09|VIL|CEL|35
2027-05-16|ATM|RAY|36 2027-05-16|SEV|VIL|36 2027-05-16|RSO|BAR|36 2027-05-16|ELC|ATH|36 2027-05-16|MAL|CEL|36
2027-05-16|DEP|ALA|36 2027-05-16|LEV|GET|36 2027-05-16|ESP|VAL|36 2027-05-16|RMA|RAC|36 2027-05-16|OSA|BET|36
2027-05-23|RAY|BET|37 2027-05-23|BAR|MAL|37 2027-05-23|VAL|ELC|37 2027-05-23|CEL|RSO|37 2027-05-23|ATM|ATH|37
2027-05-23|ALA|RMA|37 2027-05-23|SEV|GET|37 2027-05-23|VIL|OSA|37 2027-05-23|RAC|LEV|37 2027-05-23|DEP|ESP|37
2027-05-30|LEV|CEL|38 2027-05-30|RMA|DEP|38 2027-05-30|BET|ATM|38 2027-05-30|RSO|VIL|38 2027-05-30|MAL|SEV|38
2027-05-30|ELC|RAC|38 2027-05-30|ATH|RAY|38 2027-05-30|ESP|ALA|38 2027-05-30|GET|BAR|38 2027-05-30|OSA|VAL|38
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
                + f"\n\nFull LaLiga table after {h} {score} {a}.")
    nxt = next_match(team)
    if nxt and (nxt[0], nxt[2], nxt[3]) == key:
        return two_team(h, a, h2h=True)
    if ko is None:
        return "Kick-off time to be confirmed by LaLiga. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - LaLiga (MD {md})"


# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//LaLiga//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Madrid",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "LaLiga fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:laliga-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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


write("laliga.ics", build_ics(ALL, "LaLiga (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"LaLiga · {CLUBS[c]}", team=c))

# ---------------------------------------------------------------- preview page
def es_time(date, ko):
    if not ko:
        return None
    return datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(MADRID)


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
updated = datetime.now(timezone.utc).astimezone(MADRID).strftime("%d %b %Y, %H:%M %Z")
SHARE_PAGE = f"https://{SITE}/"
SHARE_TEXT = ("⚽ LaLiga calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LaLiga {SEASON} calendar</title>
{_share.head("laliga")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#c8102e;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#ff5a6e;--pre:#262626}}}}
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
.tag.next{{background:#fde3e7;color:#a00d25}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><span class="cur">🇪🇸 LaLiga</span><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>⚽ LaLiga {SEASON} calendar</h1>
<p class="sub">All times Spain (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which team's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("laliga")}

<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2>LaLiga table</h2>
<div class="box"><table><tr><th>#</th><th>Club</th><th>P</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr>{full_rows}</table>
<p class="sub" style="margin:8px 0 0">As of {AS_OF}.</p></div>
<footer>Finished matches show the before-match table, then the match report and full table · "TBC" means LaLiga hasn't set the kick-off time yet.<br>Unofficial fan-made calendar, not affiliated with LaLiga or any club.</footer>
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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('LaLiga ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('laliga.ics', 'All LaLiga matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('ll_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('ll_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("laliga")}
</body></html>"""
write("index.html", _share.finish(page, "laliga"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote laliga.ics, {len(CLUBS)} team feeds, index.html")
