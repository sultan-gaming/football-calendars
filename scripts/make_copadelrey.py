"""Copa del Rey auto-updating calendar.

Builds (in the repository root):
  copadelrey.ics  all matches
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

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "copadelrey")
SITE = "sultan-gaming.github.io/football-calendars/copadelrey"
CET = ZoneInfo("Europe/Madrid")
SEASON = "2026-27"

# ---------------------------------------------------------------- clubs
CLUBS = {
    "ZAM": "Zamora CF",
    "BET": "Real Betis",
    "CEE": "CE Europa",
    "MAL": "Málaga",
    "ANT": "Antequera CF",
    "VIL": "Villarreal",
    "REA": "Real Zaragoza",
    "BAR": "FC Barcelona",
    "CAR": "FC Cartagena",
    "SEV": "Sevilla",
    "GIR": "Girona FC",
    "ALA": "Deportivo Alavés",
    "CDC": "CD Castellón",
    "ALB": "Albacete Balompié",
    "REU": "Reus FC Reddis",
    "RSO": "Real Sociedad",
    "CDM": "CD Mirandés",
    "DEP": "Deportivo de La Coruña",
    "ARO": "Arosa SC",
    "ATM": "Atlético de Madrid",
    "RA1": "CF Rayo Majadahonda",
    "OSA": "Osasuna",
    "UES": "UE Sant Andreu",
    "VAL": "Valencia",
    "CAD": "Cádiz CF",
    "RE1": "Real Sporting de Gijón",
    "AND": "FC Andorra",
    "CDT": "CD Tenerife",
    "GRA": "Granada CF",
    "ATH": "Athletic Club",
    "RE2": "Real Ávila CF",
    "RMA": "Real Madrid",
}
CITY = {
    "ZAM": "Zamora CF",
    "BET": "Seville",
    "CEE": "CE Europa",
    "MAL": "Málaga",
    "ANT": "Antequera CF",
    "VIL": "Villarreal",
    "REA": "Real Zaragoza",
    "BAR": "Barcelona",
    "CAR": "FC Cartagena",
    "SEV": "Seville",
    "GIR": "Girona FC",
    "ALA": "Vitoria-Gasteiz",
    "CDC": "CD Castellón",
    "ALB": "Albacete Balompié",
    "REU": "Reus FC Reddis",
    "RSO": "San Sebastián",
    "CDM": "CD Mirandés",
    "DEP": "A Coruña",
    "ARO": "Arosa SC",
    "ATM": "Madrid",
    "RA1": "CF Rayo Majadahonda",
    "OSA": "Pamplona",
    "UES": "UE Sant Andreu",
    "VAL": "Valencia",
    "CAD": "Cádiz CF",
    "RE1": "Real Sporting de Gijón",
    "AND": "FC Andorra",
    "CDT": "CD Tenerife",
    "GRA": "Granada CF",
    "ATH": "Bilbao",
    "RE2": "Real Ávila CF",
    "RMA": "Madrid",
}  # used as the event location
COLOUR = {
    "ZAM": "🤍🤍",
    "BET": "💚🤍",
    "CEE": "🤍🤍",
    "MAL": "🩵🤍",
    "ANT": "🤍🤍",
    "VIL": "💛💛",
    "REA": "🤍💙",
    "BAR": "❤️💙",
    "CAR": "🖤🤍",
    "SEV": "🤍🤍",
    "GIR": "❤️🤍",
    "ALA": "💙💙",
    "CDC": "🖤🤍",
    "ALB": "🤍🤍",
    "REU": "🤍🤍",
    "RSO": "💙🤍",
    "CDM": "❤️🖤",
    "DEP": "💙🤍",
    "ARO": "🤍🤍",
    "ATM": "❤️🤍",
    "RA1": "🤍🤍",
    "OSA": "❤️💙",
    "UES": "🤍🤍",
    "VAL": "🤍🖤",
    "CAD": "💛💙",
    "RE1": "❤️🤍",
    "AND": "💙💛",
    "CDT": "💙🤍",
    "GRA": "❤️🤍",
    "ATH": "❤️🖤",
    "RE2": "🤍🤍",
    "RMA": "🤍💛",
}  # home shirts as heart emoji (closest colours)

# ---------------------------------------------------------------- standings
# cup competition: no table (zeros kept only so shared helpers work)
AS_OF = "17 Dec 2026, after RE2 1-3 RMA"
TABLE = {
    "ZAM": (1, 0, 0, 0, 0, 0, 0),
    "BET": (2, 0, 0, 0, 0, 0, 0),
    "CEE": (3, 0, 0, 0, 0, 0, 0),
    "MAL": (4, 0, 0, 0, 0, 0, 0),
    "ANT": (5, 0, 0, 0, 0, 0, 0),
    "VIL": (6, 0, 0, 0, 0, 0, 0),
    "REA": (7, 0, 0, 0, 0, 0, 0),
    "BAR": (8, 0, 0, 0, 0, 0, 0),
    "CAR": (9, 0, 0, 0, 0, 0, 0),
    "SEV": (10, 0, 0, 0, 0, 0, 0),
    "GIR": (11, 0, 0, 0, 0, 0, 0),
    "ALA": (12, 0, 0, 0, 0, 0, 0),
    "CDC": (13, 0, 0, 0, 0, 0, 0),
    "ALB": (14, 0, 0, 0, 0, 0, 0),
    "REU": (15, 0, 0, 0, 0, 0, 0),
    "RSO": (16, 0, 0, 0, 0, 0, 0),
    "CDM": (17, 0, 0, 0, 0, 0, 0),
    "DEP": (18, 0, 0, 0, 0, 0, 0),
    "ARO": (19, 0, 0, 0, 0, 0, 0),
    "ATM": (20, 0, 0, 0, 0, 0, 0),
    "RA1": (21, 0, 0, 0, 0, 0, 0),
    "OSA": (22, 0, 0, 0, 0, 0, 0),
    "UES": (23, 0, 0, 0, 0, 0, 0),
    "VAL": (24, 0, 0, 0, 0, 0, 0),
    "CAD": (25, 0, 0, 0, 0, 0, 0),
    "RE1": (26, 0, 0, 0, 0, 0, 0),
    "AND": (27, 0, 0, 0, 0, 0, 0),
    "CDT": (28, 0, 0, 0, 0, 0, 0),
    "GRA": (29, 0, 0, 0, 0, 0, 0),
    "ATH": (30, 0, 0, 0, 0, 0, 0),
    "RE2": (31, 0, 0, 0, 0, 0, 0),
    "RMA": (32, 0, 0, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- fixtures
# (date YYYY-MM-DD, kick-off "HH:MM" UTC or None if TBC, home, away, matchday)
# Matches with None are shown as all-day "time TBC" events until UEFA sets the time.
FIX = [
    ("2027-01-06", "20:00", "CEE", "RMA", "R16"),
    ("2027-01-07", "20:00", "RE1", "BAR", "R16"),
    ("2027-01-05", "20:00", "RA1", "ATM", "R16"),
    ("2027-01-06", "15:30", "ANT", "RSO", "R16"),
    ("2027-01-07", "19:00", "CDT", "SEV", "R16"),
    ("2027-01-07", "18:00", "CDC", "BET", "R16"),
    ("2027-01-07", "20:00", "VAL", "ALA", "R16"),
    ("2027-01-06", "17:45", "ATH", "DEP", "R16"),
    ("2026-12-15", "18:00", "ZAM", "BET", "R32"),
    ("2026-12-15", "18:00", "CEE", "MAL", "R32"),
    ("2026-12-15", "20:00", "ANT", "VIL", "R32"),
    ("2026-12-15", "20:00", "REA", "BAR", "R32"),
    ("2026-12-15", "20:00", "CAR", "SEV", "R32"),
    ("2026-12-16", "18:00", "GIR", "ALA", "R32"),
    ("2026-12-16", "18:00", "CDC", "ALB", "R32"),
    ("2026-12-16", "18:00", "REU", "RSO", "R32"),
    ("2026-12-16", "20:00", "CDM", "DEP", "R32"),
    ("2026-12-16", "20:00", "ARO", "ATM", "R32"),
    ("2026-12-16", "20:00", "RA1", "OSA", "R32"),
    ("2026-12-16", "20:00", "UES", "VAL", "R32"),
    ("2026-12-17", "18:00", "CAD", "RE1", "R32"),
    ("2026-12-17", "18:00", "AND", "CDT", "R32"),
    ("2026-12-17", "20:00", "GRA", "ATH", "R32"),
    ("2026-12-17", "20:00", "RE2", "RMA", "R32"),
]
# FIX_TBC is appended below from the published season list (dates set, times not yet).
FIX_TBC = []  # filled by _load_tbc()

RESULTS = {}   # (date, home, away) -> ("H-A", full table snapshot after the match)
BEFORE = {}    # (date, home, away) -> ("as-of text", table snapshot before the match)
DETAILS = {}   # (date, home, away) -> dict(ht, goals, cards, subs, stats, potm, attendance, referee)

# Head to head (next match only). frozenset({A, B}) -> [(date, home, hg, ag, away, comp), ...]
H2H = {}   # filled by the daily update for each club's next match


# ---- update 2026-12-21 (results, tables, head to head)
RESULTS[('2026-12-15', 'ZAM', 'BET')] = ('0-3', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'ZAM', 'BET')] = {'ht': '0-1', 'goals': [(33, 'BET', 'Álvaro Fidalgo', 'Marc Bartra'), (69, 'BET', 'Aitor Ruibal', ''), (86, 'BET', 'Iker Losada', 'Cucho Hernández')], 'cards': [(38, 'ZAM', 'Unai Dufur', 'Yellow'), (49, 'BET', 'Diego Llorente', 'Yellow'), (55, 'BET', 'Facundo Bernal', 'Yellow')], 'subs': [(59, 'BET', 'Rodrigo Riquelme', 'José Morante'), (60, 'BET', 'Cucho Hernández', 'Troy Parrott'), (60, 'ZAM', 'Javier Carbonell', 'Pau Mascaró'), (60, 'ZAM', 'Diego Moreno', 'Guillem Rodríguez'), (70, 'ZAM', 'Mauro Costa', 'Izan Yurrieta'), (70, 'BET', 'Isco', 'Facundo Bernal'), (70, 'ZAM', 'Isaiah Navarro', 'Carlos Ramos Blanco'), (82, 'ZAM', 'Eric Gómez', 'Eudald Vergés'), (83, 'BET', 'Marc Roca', 'Aitor Ruibal'), (83, 'BET', 'Iker Losada', 'Álvaro Fidalgo')], 'stats': {'Possession %': (42, 58), 'Shots': (16, 13), 'On target': (3, 5), 'Corners': (8, 5), 'Fouls': (15, 12), 'Saves': (2, 3)}}
RESULTS[('2026-12-15', 'CEE', 'MAL')] = ('1-0', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'CEE', 'MAL')] = {'ht': '0-0', 'goals': [(81, 'CEE', 'Khalid Noureddine', 'Joan Mascaró Amer')], 'cards': [(32, 'MAL', 'Juani', 'Yellow'), (44, 'CEE', 'Joan Mascaró Amer', 'Yellow'), (68, 'CEE', 'Marcel Sgró', 'Yellow'), (85, 'MAL', 'Fernando Calero', 'Yellow'), ('90+1', 'CEE', 'Arnau Campeny', 'Yellow')], 'subs': [(62, 'MAL', 'Joaquín Muñoz', 'Haitam Abaida'), (62, 'MAL', 'Juan Cruz', 'Juani'), (70, 'CEE', 'Albert Tolosa', 'Teto'), (71, 'CEE', 'Flavio André Ribeiro Guimaraes', 'Guillem Cardelus'), (73, 'MAL', 'Rafa Rodríguez', 'Jens Cajuste'), (83, 'CEE', 'Joel Cadenas Fernández', 'Youssef Zayzoun'), (83, 'CEE', 'Adrián Expósito López', 'Joan Mascaró Amer'), (83, 'MAL', 'Chupete', 'Eneko Jauregui'), (83, 'MAL', 'Adrián Niño', 'José Salinas'), (90, 'CEE', 'Pablo García Villalba', 'Adrià López Padillo')], 'stats': {'Possession %': (47, 53), 'Shots': (20, 14), 'On target': (5, 3), 'Corners': (6, 5), 'Fouls': (14, 11), 'Saves': (2, 4)}}
RESULTS[('2026-12-15', 'ANT', 'VIL')] = ('1-1 (4-2 pens)', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'ANT', 'VIL')] = {'ht': '0-1', 'goals': [(20, 'VIL', 'Gerard Moreno', ''), (61, 'ANT', 'Adrià Gené', 'Luismi Gutiérrez')], 'cards': [(10, 'ANT', 'Rafael Diz', 'Yellow'), (49, 'VIL', 'Sergi Cardona', 'Yellow'), (56, 'ANT', 'Luismi Gutiérrez', 'Yellow'), (81, 'ANT', 'Israel Domínguez', 'Yellow'), (81, 'VIL', 'Pau Navarro', 'Yellow'), (115, 'VIL', 'Santi Comesaña', 'Yellow')], 'subs': [(64, 'VIL', 'Carlos Romero', 'Sergi Cardona'), (65, 'VIL', 'Alberto Moleiro', 'Nizar El Jmili'), (65, 'VIL', 'Nicolas Pépé', 'Ilias Akhomach'), (66, 'ANT', 'Raúl Alarcón', 'David Cuenca Barreno'), (72, 'ANT', 'Israel Domínguez', 'Adrià Gené'), (72, 'ANT', 'Moi Parra', 'Cristian Fernández'), (78, 'VIL', 'Georges Mikautadze', 'Ayoze Pérez'), (98, 'VIL', 'Santi Comesaña', 'Carlos Macià'), (98, 'ANT', 'Carlos Mangada', 'Rafael Diz'), (105, 'VIL', 'Logan Costa', 'Pau Navarro'), (114, 'ANT', 'Pablo Rodríguez', 'Luismi Gutiérrez'), (114, 'ANT', 'Samu Almagro', 'Destiny Ilahude')], 'stats': {'Possession %': (38, 62), 'Shots': (16, 22), 'On target': (5, 6), 'Corners': (6, 5), 'Fouls': (17, 24), 'Saves': (5, 4)}}
RESULTS[('2026-12-15', 'REA', 'BAR')] = ('0-3', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'REA', 'BAR')] = {'ht': '0-3', 'goals': [(7, 'BAR', 'Gabriel Jesus', 'João Cancelo'), (12, 'BAR', 'Karim Adeyemi', 'João Cancelo'), (42, 'BAR', 'Gabriel Jesus', 'João Cancelo')], 'cards': [(10, 'REA', 'Yussif Saidu', 'Yellow'), (43, 'REA', 'Diego González', 'Yellow'), (48, 'REA', 'Jaime Tobajas', 'Yellow'), (63, 'BAR', 'Alejandro Balde', 'Yellow'), (66, 'BAR', 'João Cancelo', 'Red'), (69, 'REA', 'Iker Vadillo', 'Yellow')], 'subs': [(45, 'BAR', 'Anthony Gordon', 'Karim Adeyemi'), (45, 'BAR', 'Orian Goren', 'Dani Olmo'), (45, 'REA', 'Iker Vadillo', 'Pau Sans'), (45, 'REA', 'Diego Monzón', 'Peter Ademo'), (60, 'REA', 'Edu Espiau', 'Hugo Pinilla'), (60, 'REA', 'Rubén Díez Adán', 'Jaime Tobajas'), (74, 'BAR', 'Gerard Martín', 'Gavi'), (76, 'REA', 'Jaume Jardi', 'Marcos Cuenca'), (82, 'BAR', 'Álex Campos', 'Brian Fariñas'), (83, 'BAR', 'Fermín López', 'Alejandro Balde')], 'stats': {'Possession %': (34, 66), 'Shots': (14, 9), 'On target': (3, 6), 'Corners': (7, 5), 'Fouls': (12, 14), 'Saves': (3, 3)}}
RESULTS[('2026-12-15', 'CAR', 'SEV')] = ('1-1 (0-2 pens)', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-15', 'CAR', 'SEV')] = {'ht': '0-1', 'goals': [(42, 'SEV', 'Manu Bueno', 'Peque'), (85, 'CAR', 'Ibán', 'Marcos Moreno')], 'cards': [(23, 'SEV', 'Nico Guillén', 'Yellow'), (40, 'CAR', 'Luca Löhr', 'Yellow'), (59, 'CAR', 'Imanol Baz', 'Yellow'), (79, 'SEV', 'Arouna Sangante', 'Yellow'), (103, 'CAR', 'Jean Jules Sepp Mvondo', 'Yellow'), (115, 'CAR', 'Álex Gutiérrez', 'Yellow'), (119, 'SEV', 'Manu Bueno', 'Yellow'), (120, 'CAR', 'Daniel Perejón', 'Yellow')], 'subs': [(45, 'SEV', 'Felix Correia', 'Peque'), (60, 'CAR', 'Marcos Moreno', 'Javier Ajenjo Hyjek'), (60, 'CAR', 'Ibán', 'Marcelo dos Santos'), (63, 'SEV', 'Giorgi Kochorashvili', 'Nico Guillén'), (64, 'SEV', 'Lucas Stassin', 'Jon Guridi'), (68, 'CAR', 'Pablo de Blasis', 'Clavería'), (69, 'CAR', 'Álex Gutiérrez', 'Rubén Richarte Lacida'), (72, 'SEV', 'Youssouf Fofana', 'Robbie Ure'), ('90+4', 'SEV', 'Juan Iglesias', 'Adrián Pérez'), (96, 'SEV', 'Andrés Castrín', 'Arouna Sangante'), (103, 'CAR', 'Toni Villa', 'Raúl Dacosta')], 'stats': {'Possession %': (41, 59), 'Shots': (17, 31), 'On target': (5, 12), 'Corners': (4, 7), 'Fouls': (23, 18), 'Saves': (9, 4)}}
RESULTS[('2026-12-16', 'GIR', 'ALA')] = ('0-3', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'GIR', 'ALA')] = {'ht': '0-2', 'goals': [(6, 'ALA', 'Miguel Rodríguez', ''), ('45+2', 'ALA', 'Carles Aleñá', 'Miguel Rodríguez'), (54, 'ALA', 'Carles Aleñá', '')], 'cards': [(45, 'GIR', 'Ivan Ruiz Morante', 'Yellow'), (49, 'ALA', 'Abde Rebbach', 'Yellow'), (75, 'GIR', 'Unai Hernandez', 'Yellow'), (76, 'ALA', 'Carlos Protesoni', 'Yellow')], 'subs': [(31, 'ALA', 'Ángel Pérez', 'Hugo Novoa'), (58, 'GIR', 'Bryan Gil', 'Carles Pérez'), (58, 'GIR', 'Unai Hernandez', 'Portu'), (65, 'ALA', 'Aitor Mañas', 'Toni Martínez'), (65, 'ALA', 'Youssef Lekhedim', 'Abde Rebbach'), (70, 'GIR', 'Javier Sarasa', 'Lancinet Kourouma'), (70, 'GIR', 'Izan González', 'Abel Ruiz'), (72, 'ALA', 'Denis Suárez', 'Miguel Rodríguez'), (72, 'ALA', 'Selu Diallo', 'Pablo Ibáñez'), (76, 'GIR', 'Mateu Morey', 'Javier Boñar')], 'stats': {'Possession %': (49, 51), 'Shots': (5, 13), 'On target': (3, 5), 'Corners': (3, 0), 'Fouls': (14, 24), 'Saves': (2, 3)}, 'attendance': '5,803'}
RESULTS[('2026-12-16', 'CDC', 'ALB')] = ('3-1', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'CDC', 'ALB')] = {'ht': '1-1', 'goals': [(5, 'CDC', 'Varo', 'Hamza Bellari'), (32, 'ALB', 'Ilias Kostis (own goal)', ''), (49, 'CDC', 'Varo', ''), (57, 'CDC', 'Ilias Kostis', '')], 'cards': [(21, 'CDC', 'Martín Conde', 'Red'), (45, 'ALB', 'Fabio Garcia-Moreno', 'Yellow'), (48, 'ALB', 'Agus Medina', 'Yellow'), (68, 'ALB', 'Munir El Haddadi', 'Yellow'), (82, 'ALB', 'Pepe Sanchez', 'Yellow'), (84, 'CDC', 'Amir Saipi', 'Yellow')], 'subs': [(35, 'CDC', 'Lucas Alcázar', 'Francisco Castillo'), (53, 'ALB', 'Munir El Haddadi', 'Fabio Garcia-Moreno'), (60, 'ALB', 'Álex Rubio', 'Mario Soberón'), (60, 'ALB', 'Ortu', 'Agus Medina'), (66, 'CDC', 'Iñigo Córdoba', 'Antonio Gala'), (66, 'CDC', 'Pablo Santiago', 'Hamza Bellari'), (73, 'ALB', 'Higinio Marín', 'Roberto González'), (73, 'ALB', 'Joaquín Domingo', 'José Corpas'), (79, 'CDC', 'Diego Hernández Barriuso', 'Raúl Sánchez'), (79, 'CDC', 'Jaime Pérez', 'Varo')], 'stats': {'Possession %': (45, 55), 'Shots': (10, 14), 'On target': (6, 2), 'Corners': (6, 8), 'Fouls': (15, 22), 'Saves': (2, 3)}, 'attendance': '7,423'}
RESULTS[('2026-12-16', 'REU', 'RSO')] = ('1-2', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'REU', 'RSO')] = {'ht': '1-0', 'goals': [(31, 'REU', 'Pol Fernández', 'Sergi Casals'), (50, 'RSO', 'Orri Óskarsson', 'Pablo Marín'), (65, 'RSO', 'Jon Aramburu', '')], 'cards': [(30, 'RSO', 'Jon Pacheco', 'Yellow'), (64, 'REU', 'Alya Camara', 'Yellow'), (82, 'RSO', 'Mamadou Sarr', 'Yellow')], 'subs': [(72, 'RSO', 'Mamadou Sarr', 'Jon Pacheco'), (72, 'RSO', 'Takefusa Kubo', 'Daniel Díaz'), (73, 'REU', 'Óscar Jiménez Rodríguez', 'Alya Camara'), (73, 'REU', 'Vincent Koziello', 'Marc Canteras León'), (81, 'RSO', 'Job Ochieng', 'Pablo Marín'), (81, 'RSO', 'Mikel Oyarzabal', 'Beñat Turrientes'), (87, 'REU', 'Fidel Rey Sanchís', 'Ricardo Vaz'), (87, 'REU', 'Aitor Serrano', 'Pol Fernández'), ('90+4', 'REU', 'Nacho Nuñez Codoñer', 'Alberto Benito')], 'stats': {'Possession %': (44, 56), 'Shots': (7, 21), 'On target': (2, 6), 'Corners': (3, 5), 'Fouls': (13, 13), 'Saves': (4, 0)}}
RESULTS[('2026-12-16', 'CDM', 'DEP')] = ('1-2', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'CDM', 'DEP')] = {'ht': '0-0', 'goals': [(67, 'CDM', 'Raúl Martínez Moreno', ''), (73, 'DEP', 'Adama Traoré', 'Adrià Altimira'), ('90+1', 'DEP', 'Bil Nsongo', 'Luismi Cruz')], 'cards': [(33, 'DEP', 'Arnau Comas', 'Yellow'), (35, 'DEP', 'Ximo Navarro', 'Yellow'), (51, 'CDM', 'Jorge González', 'Yellow'), (52, 'DEP', 'Luismi Cruz', 'Yellow'), (87, 'CDM', 'Iker Unzueta', 'Yellow')], 'subs': [(45, 'CDM', 'Miguel Auría Olazábal', 'Aritz Arambarri'), (54, 'DEP', 'Bil Nsongo', 'Zakaria Eddahchouri'), (54, 'DEP', 'Adrià Altimira', 'Ximo Navarro'), (58, 'CDM', 'Iker Unzueta', 'Jorge González'), (58, 'CDM', 'Nico Espinosa', 'Ricardo de Moraes'), (66, 'DEP', 'Jonathan Asp Jensen', 'Yeremay Hernández'), (71, 'CDM', 'Marcos Gracia', 'David De La Iglesia Rey'), (81, 'CDM', 'Hodei Arrillaga', 'Carlos Navarro'), (82, 'DEP', 'Mario Soriano Carreno', 'Riki Rodríguez'), (82, 'DEP', 'Giacomo Quagliata', 'Angeliño')], 'stats': {'Possession %': (49, 51), 'Shots': (11, 19), 'On target': (6, 8), 'Corners': (6, 6), 'Fouls': (9, 15), 'Saves': (6, 5)}, 'attendance': '1,121'}
RESULTS[('2026-12-16', 'ARO', 'ATM')] = ('0-5', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'ARO', 'ATM')] = {'ht': '0-1', 'goals': [(11, 'ATM', 'Cristian Romero', 'Lee Kang-In'), (56, 'ATM', 'Arnau Ortiz', 'Lee Kang-In'), (60, 'ATM', 'Arnau Ortiz', 'Jonathan David'), (74, 'ATM', 'Arnau Ortiz', 'Rodrigo Mendoza'), (80, 'ATM', 'Arnau Ortiz', 'Johnny Cardoso')], 'subs': [(45, 'ATM', 'Dávid Hancko', 'Cristian Romero'), (45, 'ATM', 'Jorge Castillo', 'Giuliano Simeone'), (53, 'ATM', 'Koke', 'Morten Hjulmand'), (58, 'ARO', 'Jorge Maceira González', 'Alejandro Rey Cantero'), (58, 'ARO', 'Antón Concheiro', 'Mateo Arellano'), (64, 'ARO', 'José Rivera', 'Marcos Remeseiro'), (64, 'ARO', 'Martín Diz', 'Inaki Martínez'), (66, 'ATM', 'Johnny Cardoso', 'Jonathan David'), (77, 'ATM', 'Obed Vargas', 'Lee Kang-In'), (81, 'ARO', 'Adrian Lombao Chao', 'Hugo García Fernández')], 'stats': {'Possession %': (36, 64), 'Shots': (7, 20), 'On target': (1, 10), 'Corners': (3, 4), 'Fouls': (11, 13), 'Saves': (5, 1)}}
RESULTS[('2026-12-16', 'RA1', 'OSA')] = ('2-1', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'RA1', 'OSA')] = {'ht': '0-0', 'goals': [(52, 'RA1', 'Jorge Herrando (own goal)', ''), (58, 'RA1', 'Rubén Quintanilla', ''), (67, 'OSA', 'Raúl García', 'Enrique Barja')], 'cards': [(35, 'RA1', 'Antonio Amaro Mendo', 'Yellow'), (44, 'RA1', 'Daniel Gallardo', 'Yellow'), (57, 'OSA', 'Asier Osambela', 'Yellow'), (88, 'OSA', 'Enrique Barja', 'Yellow'), (90, 'RA1', 'Gonzalo Calçada', 'Yellow'), ('90+1', 'RA1', 'David Del Pozo', 'Yellow')], 'subs': [(63, 'OSA', 'Raúl Moro', 'Jonathan Dubasin'), (63, 'OSA', 'Aimar Oroz', 'Asier Osambela'), (63, 'OSA', 'Ante Budimir', 'Iker Muñoz'), (63, 'OSA', 'Jon Moncayola', 'Rubén García'), (68, 'RA1', 'Yuya Yoshimura', 'Jeremy Jorge'), (68, 'RA1', 'Tarsi', 'Antonio Amaro Mendo'), (68, 'RA1', 'Gonzalo Calçada', 'José Cambra'), (72, 'RA1', 'Daniel Ramos', 'Daniel Gallardo'), (78, 'RA1', 'David Del Pozo', 'Manin Gonzaga'), (82, 'OSA', 'Valentin Rosier', 'Iñigo Arguibide')], 'stats': {'Possession %': (33, 67), 'Shots': (6, 21), 'On target': (2, 4), 'Corners': (3, 6), 'Fouls': (12, 9), 'Saves': (3, 1)}}
RESULTS[('2026-12-16', 'UES', 'VAL')] = ('1-2', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-16', 'UES', 'VAL')] = {'ht': '1-0', 'goals': [(31, 'UES', 'Alexis García', 'Iñaki Álvarez'), (58, 'VAL', 'Hugo Duro', ''), ('90+1', 'VAL', 'Hugo Duro (pen)', '')], 'subs': [(45, 'VAL', 'David Otorbi', 'Ryunosuke Sato'), (60, 'VAL', 'Umar Sadiq', 'Dani Raba'), (60, 'VAL', 'Filip Ugrinic', 'Pepelu'), (60, 'VAL', 'Jesús Vázquez', 'Pablo Maffeo'), (66, 'UES', 'Álex Bermejo', 'Carles Garrido'), (66, 'UES', 'Andreu', 'Javi Gómez'), (73, 'UES', 'Pablo Agudín', 'Sergi Serrano'), (73, 'UES', 'Oscar Carrasco', 'Pau Darbra'), (86, 'VAL', 'Luis Rioja', 'Harvey Elliott'), ('90+2', 'UES', 'Sergi Armero', 'Marc Delgado')], 'stats': {'Possession %': (40, 60), 'Shots': (19, 16), 'On target': (6, 6), 'Corners': (5, 7), 'Fouls': (10, 15), 'Saves': (4, 5)}}
RESULTS[('2026-12-17', 'CAD', 'RE1')] = ('2-4 (aet)', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-17', 'CAD', 'RE1')] = {'ht': '1-0', 'goals': [(10, 'CAD', 'García Pascual', 'Efe Ugiagbe'), (84, 'RE1', 'Aimar Duñabeitia', 'César Gelabert'), (91, 'CAD', 'Antonio Cordero', 'Ibon Sánchez'), (97, 'RE1', 'César Gelabert', 'Antonio Casas'), (103, 'RE1', 'Antonio Casas', 'Diego Sanchez'), ('105+1', 'RE1', 'Manuel Rivera Domínguez (own goal)', '')], 'cards': [(5, 'RE1', 'Jorge', 'Yellow'), (41, 'CAD', 'Damián Rodríguez', 'Yellow'), (44, 'RE1', 'Aimar Duñabeitia', 'Yellow'), (53, 'CAD', 'García Pascual', 'Yellow'), (54, 'RE1', 'Pablo Vázquez', 'Yellow'), (80, 'RE1', 'Diego Sanchez', 'Yellow'), (82, 'RE1', 'Iker Martínez', 'Yellow'), (83, 'CAD', 'Borja Vázquez', 'Red'), ('105+4', 'RE1', 'Nikita Iosifov', 'Yellow')], 'subs': [(45, 'RE1', 'Pablo Vázquez', 'Pablo García'), (45, 'RE1', 'Nikita Iosifov', 'Jorge'), (53, 'CAD', 'Marc-Oliver Doué', 'Efe Ugiagbe'), (58, 'RE1', 'Juan Otero', 'Enol Prendes'), (58, 'RE1', 'César Gelabert', 'Bruno Rubio'), (64, 'CAD', 'Antonio Cordero', 'Gonzalo Petit'), (64, 'CAD', 'Borja Vázquez', 'Damián Rodríguez'), (74, 'RE1', 'Antonio Casas', 'Andrés Ferrari'), (76, 'CAD', 'Vladyslav Kopotun', 'García Pascual'), (76, 'CAD', 'Dilan Zárate', 'Jandro Orellana'), (90, 'CAD', 'Juan Díaz', 'Manuel Fernández'), (90, 'RE1', 'Guillermo Rosas', 'Iker Martínez')], 'stats': {'Possession %': (37, 63), 'Shots': (15, 26), 'On target': (5, 10), 'Corners': (8, 7), 'Fouls': (19, 20), 'Saves': (7, 3)}}
RESULTS[('2026-12-17', 'AND', 'CDT')] = ('1-1 (1-3 pens)', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-17', 'AND', 'CDT')] = {'ht': '1-0', 'goals': [(10, 'AND', 'Julian Rijkhoff', 'Jordi Cano'), (51, 'CDT', 'Christian Gomis', 'Roko Jureskin')], 'cards': [(22, 'CDT', 'Jorge Moreno', 'Yellow'), (42, 'AND', 'Sergio Molina', 'Yellow'), (56, 'CDT', 'David Rodríguez Ramos', 'Yellow'), (65, 'AND', 'Randy Schneider', 'Yellow'), (72, 'CDT', 'Fabricio', 'Yellow'), (80, 'AND', 'Stefan Golubović', 'Yellow'), (88, 'CDT', 'Enric Gallego', 'Yellow'), ('90+2', 'AND', 'Lautaro Spatz', 'Yellow'), (111, 'CDT', 'Christian Gomis', 'Yellow')], 'subs': [(45, 'CDT', 'Enric Gallego', 'Jorge Moreno'), (45, 'CDT', 'Juanjo', 'Noel López'), (45, 'CDT', 'Christian Gomis', 'Martin Pecar'), (63, 'CDT', 'Iván Chapela', 'Jesús Álvarez'), (69, 'AND', 'Stefan Golubović', 'Jordi Cano'), (69, 'AND', 'Enes Sali', 'Julian Rijkhoff'), (78, 'AND', 'Marc Domenech', 'Randy Schneider'), (79, 'AND', 'Diego Diaz', 'Álex Calvo'), (83, 'AND', 'Thomas Carrique', 'Andoni López'), (86, 'CDT', 'Baba Diocou', 'Sergio Fernández'), (100, 'AND', 'Tiago Olmedo Vila', 'Sergio Molina'), (109, 'CDT', 'Mauro Pittón', 'Fabricio')], 'stats': {'Possession %': (63, 37), 'Shots': (26, 9), 'On target': (8, 2), 'Corners': (10, 4), 'Fouls': (16, 18), 'Saves': (1, 6)}}
RESULTS[('2026-12-17', 'GRA', 'ATH')] = ('0-6', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-17', 'GRA', 'ATH')] = {'ht': '0-3', 'goals': [(8, 'ATH', 'Beñat Gerenabarrena', 'Dani Vivian'), (28, 'ATH', 'Robert Navarro', ''), (33, 'ATH', 'Nico Williams', 'Iñaki Williams'), (50, 'ATH', 'Jesús Areso', 'Mikel Jauregizar'), (57, 'ATH', 'Robert Navarro', 'Nico Williams'), (86, 'ATH', 'Maroan Sannadi', 'Oihan Sancet')], 'subs': [(45, 'GRA', 'Owen Emeka', 'Mario Jiménez Gambin'), (45, 'ATH', 'Jesús Areso', 'Yuri Berchiche'), (45, 'GRA', 'Manuel Maza Barranco', 'Dylan Rodríguez Vellisca'), (63, 'ATH', 'Maroan Sannadi', 'Nico Williams'), (63, 'ATH', 'Christian Imga', 'Iñaki Williams'), (63, 'ATH', 'Aymeric Laporte', 'Dani Vivian'), (65, 'GRA', 'Sergio López', 'Diego Hormigo'), (65, 'GRA', 'Jorge Pascual Medina', 'Kader Bamba'), (79, 'ATH', 'Oihan Sancet', 'Beñat Gerenabarrena'), (80, 'GRA', 'Pedro Alemañ', 'Chinaza Marvellous Onouha Okonyia')], 'stats': {'Possession %': (41, 59), 'Shots': (4, 26), 'On target': (2, 15), 'Corners': (5, 8), 'Fouls': (13, 15), 'Saves': (9, 2)}}
RESULTS[('2026-12-17', 'RE2', 'RMA')] = ('1-3', {'ZAM': (1, 0, 0, 0, 0, 0, 0), 'BET': (2, 0, 0, 0, 0, 0, 0), 'CEE': (3, 0, 0, 0, 0, 0, 0), 'MAL': (4, 0, 0, 0, 0, 0, 0), 'ANT': (5, 0, 0, 0, 0, 0, 0), 'VIL': (6, 0, 0, 0, 0, 0, 0), 'REA': (7, 0, 0, 0, 0, 0, 0), 'BAR': (8, 0, 0, 0, 0, 0, 0), 'CAR': (9, 0, 0, 0, 0, 0, 0), 'SEV': (10, 0, 0, 0, 0, 0, 0), 'GIR': (11, 0, 0, 0, 0, 0, 0), 'ALA': (12, 0, 0, 0, 0, 0, 0), 'CDC': (13, 0, 0, 0, 0, 0, 0), 'ALB': (14, 0, 0, 0, 0, 0, 0), 'REU': (15, 0, 0, 0, 0, 0, 0), 'RSO': (16, 0, 0, 0, 0, 0, 0), 'CDM': (17, 0, 0, 0, 0, 0, 0), 'DEP': (18, 0, 0, 0, 0, 0, 0), 'ARO': (19, 0, 0, 0, 0, 0, 0), 'ATM': (20, 0, 0, 0, 0, 0, 0), 'RA1': (21, 0, 0, 0, 0, 0, 0), 'OSA': (22, 0, 0, 0, 0, 0, 0), 'UES': (23, 0, 0, 0, 0, 0, 0), 'VAL': (24, 0, 0, 0, 0, 0, 0), 'CAD': (25, 0, 0, 0, 0, 0, 0), 'RE1': (26, 0, 0, 0, 0, 0, 0), 'AND': (27, 0, 0, 0, 0, 0, 0), 'CDT': (28, 0, 0, 0, 0, 0, 0), 'GRA': (29, 0, 0, 0, 0, 0, 0), 'ATH': (30, 0, 0, 0, 0, 0, 0), 'RE2': (31, 0, 0, 0, 0, 0, 0), 'RMA': (32, 0, 0, 0, 0, 0, 0)})
DETAILS[('2026-12-17', 'RE2', 'RMA')] = {'ht': '0-1', 'goals': [(5, 'RMA', 'Denzel Dumfries', 'Brahim Díaz'), (63, 'RMA', 'Carlos Espí', 'Endrick'), (74, 'RMA', 'Vinícius Júnior', 'Álvaro Carreras'), ('90+1', 'RE2', 'Andriy Lunin (own goal)', '')], 'cards': [(30, 'RE2', 'Óscar De Frutos', 'Yellow'), (57, 'RE2', 'Boubacar Bonfing Diallo', 'Yellow')], 'subs': [(45, 'RMA', 'Antonio Rüdiger', 'Aurélien Tchouaméni'), (55, 'RE2', 'Guillermo Castrillejo Manso', 'Antonio Molina'), (64, 'RMA', 'Bernardo Silva', 'Thiago Pitarch'), (69, 'RE2', 'Luis Forcen', 'Mamadou Sarr'), (69, 'RE2', 'Darius Fustos', 'Mouhamed Ndiaye Sarr'), (77, 'RMA', 'Ángel Carvajal', 'Vinícius Júnior'), (77, 'RMA', 'Ferland Mendy', 'Álvaro Carreras'), (78, 'RE2', 'Bless Aniekan', 'Diego González'), (79, 'RE2', 'Carlos Luengo', 'Óscar De Frutos'), (86, 'RMA', 'Oscar Naasei Oppong', 'Denzel Dumfries')], 'stats': {'Possession %': (31, 69), 'Shots': (15, 26), 'On target': (6, 9), 'Corners': (4, 11), 'Fouls': (11, 6), 'Saves': (6, 6)}}


# ---- update 2026-12-21 (results, tables, head to head)
H2H[frozenset({'ANT', 'RSO'})] = []
H2H[frozenset({'ATH', 'DEP'})] = [('13 Dec 2026', 'DEP', 1, 1, 'ATH', 'LaLiga')]
H2H[frozenset({'CDC', 'BET'})] = [('22 Mar 2010', 'BET', 2, 0, 'CDC', 'LaLiga 2'), ('17 Oct 2009', 'CDC', 1, 0, 'BET', 'LaLiga 2'), ('12 Nov 2008', 'BET', 2, 0, 'CDC', 'Copa del Rey'), ('29 Oct 2008', 'CDC', 0, 2, 'BET', 'Copa del Rey')]
H2H[frozenset({'CDT', 'SEV'})] = [('03 Apr 2010', 'SEV', 3, 0, 'CDT', 'LaLiga'), ('21 Nov 2009', 'CDT', 1, 2, 'SEV', 'LaLiga')]
H2H[frozenset({'CEE', 'RMA'})] = []
H2H[frozenset({'RA1', 'ATM'})] = [('06 Jan 2022', 'RA1', 0, 5, 'ATM', 'Copa del Rey')]
H2H[frozenset({'RE1', 'BAR'})] = [('01 Mar 2017', 'BAR', 6, 1, 'RE1', 'LaLiga'), ('24 Sep 2016', 'RE1', 0, 5, 'BAR', 'LaLiga'), ('23 Apr 2016', 'BAR', 6, 0, 'RE1', 'LaLiga'), ('17 Feb 2016', 'RE1', 1, 3, 'BAR', 'LaLiga'), ('03 Mar 2012', 'BAR', 3, 1, 'RE1', 'LaLiga')]
H2H[frozenset({'VAL', 'ALA'})] = [('15 Sep 2026', 'ALA', 0, 1, 'VAL', 'LaLiga'), ('08 Mar 2026', 'VAL', 3, 2, 'ALA', 'LaLiga'), ('20 Oct 2025', 'ALA', 0, 0, 'VAL', 'LaLiga'), ('14 May 2025', 'ALA', 1, 0, 'VAL', 'LaLiga'), ('22 Dec 2024', 'VAL', 2, 2, 'ALA', 'LaLiga')]

# ---- update 2026-12-23 (older meetings added so each list has the last 5)
H2H[frozenset({'ATH', 'DEP'})] = [('13 Dec 2026', 'DEP', 1, 1, 'ATH', 'LaLiga'), ('14 Apr 2018', 'ATH', 2, 3, 'DEP', 'LaLiga'), ('26 Nov 2017', 'DEP', 2, 2, 'ATH', 'LaLiga'), ('11 Feb 2017', 'ATH', 2, 1, 'DEP', 'LaLiga'), ('11 Sep 2016', 'DEP', 0, 1, 'ATH', 'LaLiga')]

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
        return "Kick-off time to be confirmed by the RFEF. This event updates automatically."
    return ""


def title(f):
    date, ko, h, a, md = f
    return f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - CDR ({md})"


# Knockout placeholders (UTC). Replaced by real ties once drawn.
KNOCKOUT = [
    ("2027-04-24", None, "👑 CDR FINAL · La Cartuja, Seville"),
]

# ---------------------------------------------------------------- calendars
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_ics(fixtures, name, team=None):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//Copa del Rey//EN", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"), "X-WR-TIMEZONE:Europe/Madrid",
           "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
           fold("X-WR-CALDESC:" + esc(
               "Copa del Rey fixtures with standings, updated after each matchday. "
               "Add once: it keeps working every season.\nPreview: https://" + SITE + "/"))]
    for f in fixtures:
        date, ko, h, a, md = f
        out += ["BEGIN:VEVENT", f"UID:copadelrey-{SEASON}-{h}-{a}@claude", f"DTSTAMP:{STAMP}"]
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
        out += ["BEGIN:VEVENT", f"UID:copadelrey-{SEASON}-ko{i}-{d}@claude", f"DTSTAMP:{STAMP}"] + when + [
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


write("copadelrey.ics", build_ics(ALL, "Copa del Rey (all matches)"))
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics([f for f in ALL if c in (f[2], f[3])], f"Copa del Rey · {CLUBS[c]}", team=c))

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
SHARE_TEXT = ("👑 Copa del Rey calendar for your phone: pick your team(s), kit colours, standings and head to head, "
              "updated automatically after every matchday. Add it once 👉 " + SHARE_PAGE)
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)

KO_HTML = "".join(
    f'<div class="kr"><b>{es_time(d, ko).strftime("%a %d %b, %H:%M") if ko else datetime.strptime(d, "%Y-%m-%d").strftime("%a %d %b")}</b> · {_h.escape(t.replace("🏆 CDR ", ""))}</div>' for d, ko, t in KNOCKOUT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Copa del Rey {SEASON} calendar</title>
{_share.head("copadelrey")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#a50f15;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#ff7a7a;--pre:#262626}}}}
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
.tag.next{{background:#fde0e0;color:#a50f15}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 3px;text-align:right;border-bottom:1px solid var(--bd)}}td:nth-child(2),th:nth-child(2){{text-align:left}}
.hide{{display:none}}.kr{{padding:5px 0;border-bottom:1px solid var(--bd);font-size:14px}}.kr:last-child{{border-bottom:0}}.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><span class="cur">🏆 Cups</span><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>👑 Copa del Rey {SEASON} calendar</h1>
<p class="sub">All times Spanish time (CET/CEST) · Updated {updated}</p>

<div class="box">
<p class="q">Which club's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{pick}</div>
<div class="row"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>

<div class="box once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Kick-off times and next season's fixtures appear automatically.</div>
{_share.bar("copadelrey")}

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
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('CDR ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('copadelrey.ics', 'All Copa del Rey matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length > 1) html += '<p class="sub" style="margin-top:8px">Add each team you picked. Matches between your teams appear in both.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('copadelrey_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('copadelrey_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("copadelrey")}
</body></html>"""
write("index.html", _share.finish(page, "copadelrey"))
print(f"{len(ALL)} matches ({len(FIX)} timed, {len(FIX_TBC)} TBC); wrote copadelrey/copadelrey.ics, {len(CLUBS)} team feeds, index.html")
