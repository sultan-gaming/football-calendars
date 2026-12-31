"""Build ISL fixtures .ics with a 2-team standings table in each event."""
from datetime import datetime, timedelta, timezone

AS_OF = "20 Dec 2026, after OFC 0-0 KBFC (MCFC v IKFC on 21 Dec)"

# Pos, P, W, D, L, GD, Pts  (official ISL standings)
TABLE = {
    "BFC": (1, 8, 6, 2, 0, 8, 20),
    "MBSG": (2, 10, 6, 2, 2, 4, 20),
    "NEUFC": (3, 10, 5, 3, 2, 10, 18),
    "CFC": (4, 10, 5, 3, 2, 9, 18),
    "FCG": (5, 9, 4, 3, 2, 4, 15),
    "KBFC": (6, 9, 3, 5, 1, 3, 14),
    "SCD": (7, 10, 3, 4, 3, 2, 13),
    "PFC": (8, 8, 3, 3, 2, -1, 12),
    "EBFC": (9, 8, 3, 2, 3, 6, 11),
    "CHB": (10, 10, 3, 1, 6, -12, 10),
    "OFC": (11, 8, 0, 3, 5, -6, 3),
    "MCFC": (12, 9, 0, 3, 6, -10, 3),
    "IKFC": (13, 9, 0, 2, 7, -17, 2),
}

CLUBS = {
    "BFC": "Bengaluru FC", "CFC": "Chennaiyin FC", "CHB": "Churchill Brothers",
    "EBFC": "East Bengal", "FCG": "FC Goa", "IKFC": "Inter Kashi",
    "KBFC": "Kerala Blasters", "MBSG": "Mohun Bagan Super Giant", "MCFC": "Mumbai City",
    "NEUFC": "NorthEast United", "OFC": "Odisha FC", "PFC": "Punjab FC",
    "SCD": "Sporting Club Delhi",
}

COLOUR = {  # 2026-27 home shirts, as heart emoji (closest exact colours)
    "KBFC": "💛💙",    # yellow & blue
    "PFC": "🧡🖤",     # orange & black
    "BFC": "💙💙",     # blue & blue
    "MBSG": "💚❤️",    # green & maroon
    "EBFC": "❤️💛",    # red & gold
    "CFC": "💙🤍",     # blue & white
    "NEUFC": "❤️🖤",   # red & black
    "FCG": "🧡💙",     # orange & blue
    "OFC": "💜🤍",     # purple & white
    "MCFC": "🩵🤍",    # sky blue & white stripes
    "SCD": "❤️🖤",     # red & black
    "CHB": "❤️🤍",     # red & white
    "IKFC": "🧡🤍",    # orange & white
}

# (date, GMT kickoff, home, away, matchweek, venue)
FIX = [
    ("2026-12-14", "14:00", "KBFC", "PFC", 10, "JLN Stadium, Kochi"),
    ("2026-12-16", "11:30", "CFC", "IKFC", 10, "JLN Stadium, Chennai"),
    ("2026-12-16", "14:00", "OFC", "SCD", 11, "Kalinga Stadium, Bhubaneswar"),
    ("2026-12-17", "11:30", "MCFC", "MBSG", 11, "Mumbai Football Arena, Mumbai"),
    ("2026-12-17", "14:00", "BFC", "EBFC", 11, "Sree Kanteerava Stadium, Bengaluru"),
    ("2026-12-20", "11:30", "SCD", "CHB", 11, "JLN Stadium, New Delhi"),
    ("2026-12-20", "14:00", "OFC", "KBFC", 11, "Kalinga Stadium, Bhubaneswar"),
    ("2026-12-21", "14:00", "MCFC", "IKFC", 11, "Mumbai Football Arena, Mumbai"),
    ("2026-12-22", "11:30", "BFC", "PFC", 12, "Sree Kanteerava Stadium, Bengaluru"),
    ("2026-12-22", "14:00", "FCG", "MBSG", 12, "Fatorda Stadium, Goa"),
    ("2027-01-03", "11:30", "EBFC", "OFC", 12, "Kishore Bharati Krirangan, Kolkata"),  # moved from Salt Lake
    ("2027-01-03", "14:00", "BFC", "KBFC", 12, "Sree Kanteerava Stadium, Bengaluru"),
    ("2027-01-07", "14:00", "PFC", "IKFC", 12, "JLN Stadium, New Delhi"),
    ("2027-01-08", "14:00", "CFC", "OFC", 13, "JLN Stadium, Chennai"),
    ("2027-01-09", "11:30", "EBFC", "FCG", 13, "VYBK (Salt Lake), Kolkata"),
    ("2027-01-09", "14:00", "CHB", "BFC", 13, "Fatorda Stadium, Goa"),
    # Phase 1 (rest)
    ('2027-01-10', '14:00', 'SCD', 'PFC', 13, 'JLN Stadium, New Delhi'),
    ('2027-01-12', '11:30', 'EBFC', 'NEUFC', 12, 'VYBK (Salt Lake), Kolkata'),  # postponed from 21 Dec 2026
    ('2027-01-12', '14:00', 'MCFC', 'OFC', 13, 'Mumbai Football Arena, Mumbai'),
    ('2027-01-15', '11:30', 'PFC', 'FCG', 14, 'JLN Stadium, New Delhi'),
    ('2027-01-15', '14:00', 'OFC', 'CHB', 14, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-01-16', '11:30', 'BFC', 'IKFC', 14, 'Sree Kanteerava Stadium, Bengaluru'),
    ('2027-01-16', '14:00', 'KBFC', 'EBFC', 14, 'JLN Stadium, Kochi'),
    ('2027-01-17', '11:30', 'SCD', 'CFC', 14, 'JLN Stadium, New Delhi'),
    ('2027-01-17', '14:00', 'MCFC', 'NEUFC', 14, 'Mumbai Football Arena, Mumbai'),
    # Phase 2 (match no. 79-150; week = approx. round of 6)
    ('2027-01-22', '14:00', 'PFC', 'NEUFC', 15, 'JLN Stadium, New Delhi'),
    ('2027-01-23', '11:30', 'IKFC', 'BFC', 15, 'Shiv Chhatrapati Sports Complex, Pune'),
    ('2027-01-23', '14:00', 'KBFC', 'MBSG', 15, 'JLN Stadium, Kochi'),
    ('2027-01-24', '11:30', 'EBFC', 'CFC', 15, 'VYBK (Salt Lake), Kolkata'),
    ('2027-01-24', '14:00', 'SCD', 'MCFC', 15, 'JLN Stadium, New Delhi'),
    ('2027-01-26', '14:00', 'FCG', 'CHB', 19, 'Fatorda Stadium, Goa'),  # moved from 21 Feb (announced 28 Dec 2026)
    ('2027-01-30', '11:30', 'CFC', 'MBSG', 15, 'JLN Stadium, Chennai'),
    ('2027-01-30', '14:00', 'EBFC', 'BFC', 16, 'VYBK (Salt Lake), Kolkata'),
    ('2027-01-31', '11:30', 'OFC', 'MCFC', 16, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-01-31', '14:00', 'CHB', 'IKFC', 16, 'Fatorda Stadium, Goa'),
    ('2027-02-03', '14:00', 'MBSG', 'KBFC', 13, 'VYBK (Salt Lake), Kolkata'),  # moved from 10 Jan (announced 28 Dec 2026)
    ('2027-02-04', '14:00', 'FCG', 'OFC', 16, 'Bambolim Stadium, Goa'),
    ('2027-02-05', '11:30', 'PFC', 'EBFC', 16, 'JLN Stadium, New Delhi'),
    ('2027-02-05', '14:00', 'BFC', 'CHB', 16, 'Sree Kanteerava Stadium, Bengaluru'),
    ('2027-02-06', '11:30', 'MBSG', 'SCD', 17, 'VYBK (Salt Lake), Kolkata'),
    ('2027-02-06', '11:30', 'MCFC', 'CFC', 17, 'Mumbai Football Arena, Mumbai'),
    ('2027-02-07', '11:30', 'KBFC', 'IKFC', 17, 'JLN Stadium, Kochi'),
    ('2027-02-07', '14:00', 'FCG', 'NEUFC', 17, 'Bambolim Stadium, Goa'),
    ('2027-02-09', '14:00', 'SCD', 'EBFC', 17, 'JLN Stadium, New Delhi'),
    ('2027-02-12', '14:00', 'MBSG', 'FCG', 17, 'VYBK (Salt Lake), Kolkata'),
    ('2027-02-12', '11:30', 'NEUFC', 'IKFC', 18, 'Indira Gandhi Athletic Stadium, Guwahati'),
    ('2027-02-13', '14:00', 'CHB', 'CFC', 18, 'Fatorda Stadium, Goa'),
    ('2027-02-14', '11:30', 'KBFC', 'OFC', 18, 'JLN Stadium, Kochi'),
    ('2027-02-14', '14:00', 'MCFC', 'BFC', 18, 'Mumbai Football Arena, Mumbai'),
    ('2027-02-16', '14:00', 'NEUFC', 'CHB', 18, 'Indira Gandhi Athletic Stadium, Guwahati'),
    ('2027-02-17', '14:00', 'MCFC', 'FCG', 18, 'Mumbai Football Arena, Mumbai'),
    ('2027-02-18', '14:00', 'EBFC', 'IKFC', 19, 'VYBK (Salt Lake), Kolkata'),
    ('2027-02-20', '11:30', 'MBSG', 'NEUFC', 19, 'VYBK (Salt Lake), Kolkata'),
    ('2027-02-20', '14:00', 'PFC', 'SCD', 19, 'JLN Stadium, New Delhi'),
    ('2027-02-21', '14:00', 'CFC', 'BFC', 19, 'JLN Stadium, Chennai'),
    ('2027-02-22', '14:00', 'OFC', 'IKFC', 19, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-02-25', '14:00', 'MCFC', 'CHB', 20, 'Mumbai Football Arena, Mumbai'),
    ('2027-02-27', '11:30', 'OFC', 'PFC', 20, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-02-27', '14:00', 'MBSG', 'EBFC', 20, 'VYBK (Salt Lake), Kolkata'),  # moved from 28 Feb
    ('2027-02-28', '11:30', 'KBFC', 'CFC', 20, 'JLN Stadium, Kochi'),
    ('2027-02-28', '14:00', 'BFC', 'FCG', 20, 'Sree Kanteerava Stadium, Bengaluru'),  # moved from 27 Feb
    ('2027-03-01', '11:30', 'CHB', 'SCD', 20, 'Fatorda Stadium, Goa'),
    ('2027-03-01', '14:00', 'NEUFC', 'MCFC', 21, 'Indira Gandhi Athletic Stadium, Guwahati'),
    ('2027-03-03', '14:00', 'PFC', 'KBFC', 21, 'JLN Stadium, New Delhi'),
    ('2027-03-05', '11:30', 'MBSG', 'IKFC', 21, 'VYBK (Salt Lake), Kolkata'),
    ('2027-03-05', '14:00', 'SCD', 'FCG', 21, 'JLN Stadium, New Delhi'),
    ('2027-03-06', '11:30', 'BFC', 'OFC', 21, 'Sree Kanteerava Stadium, Bengaluru'),
    ('2027-03-06', '14:00', 'CFC', 'NEUFC', 21, 'JLN Stadium, Chennai'),
    ('2027-03-07', '11:30', 'PFC', 'CHB', 22, 'JLN Stadium, New Delhi'),
    ('2027-03-07', '14:00', 'EBFC', 'KBFC', 22, 'VYBK (Salt Lake), Kolkata'),
    ('2027-03-09', '14:00', 'FCG', 'IKFC', 22, 'Bambolim Stadium, Goa'),
    ('2027-03-12', '11:30', 'EBFC', 'CHB', 22, 'VYBK (Salt Lake), Kolkata'),
    ('2027-03-12', '14:00', 'IKFC', 'PFC', 22, 'Shiv Chhatrapati Sports Complex, Pune'),
    ('2027-03-13', '11:30', 'CFC', 'FCG', 22, 'JLN Stadium, Chennai'),
    ('2027-03-13', '14:00', 'MCFC', 'KBFC', 23, 'Mumbai Football Arena, Mumbai'),
    ('2027-03-14', '11:30', 'NEUFC', 'OFC', 23, 'Indira Gandhi Athletic Stadium, Guwahati'),
    ('2027-03-14', '14:00', 'BFC', 'MBSG', 23, 'Sree Kanteerava Stadium, Bengaluru'),
    ('2027-03-16', '14:00', 'PFC', 'CFC', 23, 'JLN Stadium, New Delhi'),
    ('2027-03-18', '11:30', 'SCD', 'NEUFC', 23, 'JLN Stadium, New Delhi'),
    ('2027-03-18', '14:00', 'KBFC', 'BFC', 23, 'JLN Stadium, Kochi'),
    ('2027-03-19', '14:00', 'OFC', 'EBFC', 24, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-03-20', '11:30', 'MBSG', 'CHB', 24, 'VYBK (Salt Lake), Kolkata'),
    ('2027-03-20', '14:00', 'MCFC', 'PFC', 24, 'Mumbai Football Arena, Mumbai'),
    ('2027-04-03', '11:30', 'CFC', 'SCD', 24, 'JLN Stadium, Chennai'),
    ('2027-04-03', '14:00', 'KBFC', 'FCG', 24, 'JLN Stadium, Kochi'),
    ('2027-04-04', '11:30', 'PFC', 'MBSG', 24, 'JLN Stadium, New Delhi'),
    ('2027-04-04', '14:00', 'BFC', 'NEUFC', 25, 'Sree Kanteerava Stadium, Bengaluru'),
    ('2027-04-05', '11:30', 'CHB', 'OFC', 25, 'Fatorda Stadium, Goa'),
    ('2027-04-05', '14:00', 'IKFC', 'MCFC', 25, 'Shiv Chhatrapati Sports Complex, Pune'),
    ('2027-04-07', '11:30', 'SCD', 'KBFC', 25, 'JLN Stadium, New Delhi'),
    ('2027-04-07', '14:00', 'FCG', 'EBFC', 25, 'Bambolim Stadium, Goa'),
    ('2027-04-09', '11:30', 'OFC', 'CFC', 25, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-04-09', '14:00', 'PFC', 'BFC', 26, 'JLN Stadium, New Delhi'),
    ('2027-04-10', '11:30', 'NEUFC', 'EBFC', 26, 'Indira Gandhi Athletic Stadium, Guwahati'),
    ('2027-04-10', '14:00', 'MBSG', 'MCFC', 26, 'VYBK (Salt Lake), Kolkata'),
    ('2027-04-11', '11:30', 'SCD', 'IKFC', 26, 'JLN Stadium, New Delhi'),
    ('2027-04-11', '14:00', 'CHB', 'KBFC', 26, 'Fatorda Stadium, Goa'),
    ('2027-04-15', '14:00', 'SCD', 'OFC', 26, 'JLN Stadium, New Delhi'),
    # Final round (match no. 151-156): ISL says kick-off times to be confirmed; times from ESPN
    ('2027-04-17', '14:00', 'EBFC', 'MCFC', 27, 'VYBK (Salt Lake), Kolkata'),
    ('2027-04-17', '14:00', 'KBFC', 'NEUFC', 27, 'JLN Stadium, Kochi'),
    ('2027-04-17', '14:00', 'OFC', 'MBSG', 27, 'Kalinga Stadium, Bhubaneswar'),
    ('2027-04-18', '14:00', 'FCG', 'PFC', 27, 'Bambolim Stadium, Goa'),
    ('2027-04-18', '14:00', 'IKFC', 'CFC', 27, 'Shiv Chhatrapati Sports Complex, Pune'),
    ('2027-04-18', '14:00', 'SCD', 'BFC', 27, 'JLN Stadium, New Delhi'),
]


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """Fold to 75 octets per RFC 5545 without splitting UTF-8 characters."""
    out, cur = [], b""
    for ch in line:
        b = ch.encode()
        if len(cur) + len(b) > 73:
            out.append(cur.decode())
            cur = b""
        cur += b
    out.append(cur.decode())
    return "\r\n ".join(out)


# Finished matches: (date, home, away) -> (score "2-1", full table snapshot after that match)
# Each finished event shows the result + the full 13-team table as it stood after that match.
RESULTS = {}
RESULTS[("2026-12-14", "KBFC", "PFC")] = ("0-0", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 9, 4, 3, 2, 7, 15), "FCG": (5, 9, 4, 3, 2, 4, 15), "KBFC": (6, 8, 3, 4, 1, 3, 13), "PFC": (7, 8, 3, 3, 2, -1, 12), "EBFC": (8, 7, 3, 1, 3, 6, 10), "SCD": (9, 8, 2, 4, 2, 2, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 6, 0, 2, 4, -5, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 8, 0, 2, 6, -15, 2)})
RESULTS[("2026-12-16", "CFC", "IKFC")] = ("2-0", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "KBFC": (6, 8, 3, 4, 1, 3, 13), "PFC": (7, 8, 3, 3, 2, -1, 12), "EBFC": (8, 7, 3, 1, 3, 6, 10), "SCD": (9, 8, 2, 4, 2, 2, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 6, 0, 2, 4, -5, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})
RESULTS[("2026-12-16", "OFC", "SCD")] = ("0-1", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "SCD": (6, 9, 3, 4, 2, 3, 13), "KBFC": (7, 8, 3, 4, 1, 3, 13), "PFC": (8, 8, 3, 3, 2, -1, 12), "EBFC": (9, 7, 3, 1, 3, 6, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 7, 0, 2, 5, -6, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})
RESULTS[("2026-12-17", "MCFC", "MBSG")] = ("2-2", {"MBSG": (1, 10, 6, 2, 2, 4, 20), "BFC": (2, 7, 6, 1, 0, 8, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "SCD": (6, 9, 3, 4, 2, 3, 13), "KBFC": (7, 8, 3, 4, 1, 3, 13), "PFC": (8, 8, 3, 3, 2, -1, 12), "EBFC": (9, 7, 3, 1, 3, 6, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "MCFC": (11, 9, 0, 3, 6, -10, 3), "OFC": (12, 7, 0, 2, 5, -6, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})
RESULTS[("2026-12-17", "BFC", "EBFC")] = ("3-3", {"BFC": (1, 8, 6, 2, 0, 8, 20), "MBSG": (2, 10, 6, 2, 2, 4, 20), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "SCD": (6, 9, 3, 4, 2, 3, 13), "KBFC": (7, 8, 3, 4, 1, 3, 13), "PFC": (8, 8, 3, 3, 2, -1, 12), "EBFC": (9, 8, 3, 2, 3, 6, 11), "CHB": (10, 9, 2, 1, 6, -13, 7), "MCFC": (11, 9, 0, 3, 6, -10, 3), "OFC": (12, 7, 0, 2, 5, -6, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})

# Pre-match standings for finished matches (shown as "Before match" on the preview page).
# When adding a result: copy TABLE here BEFORE updating TABLE.
BEFORE = {}
BEFORE[("2026-12-14", "KBFC", "PFC")] = ("14 Dec 2026, before KBFC vs PFC", {
    "BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18),
    "CFC": (4, 9, 4, 3, 2, 7, 15), "FCG": (5, 9, 4, 3, 2, 4, 15), "KBFC": (6, 7, 3, 3, 1, 3, 12),
    "PFC": (7, 7, 3, 2, 2, -1, 11), "EBFC": (8, 7, 3, 1, 3, 6, 10), "SCD": (9, 8, 2, 4, 2, 2, 10),
    "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 6, 0, 2, 4, -5, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2),
    "IKFC": (13, 8, 0, 2, 6, -15, 2)})
BEFORE[("2026-12-16", "CFC", "IKFC")] = ("16 Dec 2026, before CFC vs IKFC", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 9, 4, 3, 2, 7, 15), "FCG": (5, 9, 4, 3, 2, 4, 15), "KBFC": (6, 8, 3, 4, 1, 3, 13), "PFC": (7, 8, 3, 3, 2, -1, 12), "EBFC": (8, 7, 3, 1, 3, 6, 10), "SCD": (9, 8, 2, 4, 2, 2, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 6, 0, 2, 4, -5, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 8, 0, 2, 6, -15, 2)})
BEFORE[("2026-12-16", "OFC", "SCD")] = ("16 Dec 2026, before OFC vs SCD", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "KBFC": (6, 8, 3, 4, 1, 3, 13), "PFC": (7, 8, 3, 3, 2, -1, 12), "EBFC": (8, 7, 3, 1, 3, 6, 10), "SCD": (9, 8, 2, 4, 2, 2, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 6, 0, 2, 4, -5, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})
BEFORE[("2026-12-17", "MCFC", "MBSG")] = ("17 Dec 2026, before MCFC vs MBSG", {"BFC": (1, 7, 6, 1, 0, 8, 19), "MBSG": (2, 9, 6, 1, 2, 4, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "SCD": (6, 9, 3, 4, 2, 3, 13), "KBFC": (7, 8, 3, 4, 1, 3, 13), "PFC": (8, 8, 3, 3, 2, -1, 12), "EBFC": (9, 7, 3, 1, 3, 6, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "OFC": (11, 7, 0, 2, 5, -6, 2), "MCFC": (12, 8, 0, 2, 6, -10, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})
BEFORE[("2026-12-17", "BFC", "EBFC")] = ("17 Dec 2026, before BFC vs EBFC", {"MBSG": (1, 10, 6, 2, 2, 4, 20), "BFC": (2, 7, 6, 1, 0, 8, 19), "NEUFC": (3, 10, 5, 3, 2, 10, 18), "CFC": (4, 10, 5, 3, 2, 9, 18), "FCG": (5, 9, 4, 3, 2, 4, 15), "SCD": (6, 9, 3, 4, 2, 3, 13), "KBFC": (7, 8, 3, 4, 1, 3, 13), "PFC": (8, 8, 3, 3, 2, -1, 12), "EBFC": (9, 7, 3, 1, 3, 6, 10), "CHB": (10, 9, 2, 1, 6, -13, 7), "MCFC": (11, 9, 0, 3, 6, -10, 3), "OFC": (12, 7, 0, 2, 5, -6, 2), "IKFC": (13, 9, 0, 2, 7, -17, 2)})


def full_table(table, note):
    lines = ["Pos  Team    P  W  D  L   GD  Pts", "-" * 33]
    for t in sorted(table, key=lambda t: table[t][0]):
        pos, p, w, d, l, gd, pts = table[t]
        lines.append(f"{pos:>3}  {t:<6} {p:>2} {w:>2} {d:>2} {l:>2}  {gd:>+3}  {pts:>3}")
    lines += ["", note]
    return "\n".join(lines)


# Head-to-head: last meetings (most recent first), keyed by frozenset of the two clubs.
# Each entry: (date "DD Mon YYYY", home, home_goals, away_goals, away, competition)
H2H = {
    frozenset({"BFC", "PFC"}): [
        ("27 Feb 2026", "BFC", 0, 2, "PFC", "ISL"),
        ("05 Nov 2025", "BFC", 0, 0, "PFC", "Super Cup, PFC won on penalties"),
        ("01 Feb 2025", "PFC", 3, 2, "BFC", "ISL"),
    ],
    frozenset({"CFC", "OFC"}): [
        ("01 Mar 2026", "OFC", 1, 1, "CFC", "ISL"),
        ("09 Jan 2025", "CFC", 2, 2, "OFC", "ISL"),
        ("14 Sep 2024", "OFC", 2, 3, "CFC", "ISL"),
        ("03 Mar 2024", "CFC", 2, 1, "OFC", "ISL"),
        ("23 Sep 2023", "OFC", 2, 0, "CFC", "ISL"),
    ],
    frozenset({"MCFC", "IKFC"}): [
        ("15 Mar 2026", "IKFC", 1, 2, "MCFC", "ISL"),
        ("27 Apr 2025", "IKFC", 0, 1, "MCFC", "Super Cup"),
    ],
    frozenset({"FCG", "MBSG"}): [("09 May 2026", "FCG", 1, 1, "MBSG", "ISL")],
    frozenset({"CFC", "IKFC"}): [("16 Dec 2026", "CFC", 2, 0, "IKFC", "ISL"), ("07 Apr 2026", "CFC", 1, 2, "IKFC", "ISL")],
    frozenset({"OFC", "KBFC"}): [
        ("23 Apr 2026", "KBFC", 2, 1, "OFC", "ISL"),
        ("13 Jan 2025", "KBFC", 3, 2, "OFC", "ISL"),
        ("03 Oct 2024", "OFC", 2, 2, "KBFC", "ISL"),
        ("19 Apr 2024", "OFC", 2, 1, "KBFC", "ISL playoff, aet"),
        ("02 Feb 2024", "OFC", 2, 1, "KBFC", "ISL"),
    ],
    frozenset({"EBFC", "NEUFC"}): [
        ("16 Feb 2026", "EBFC", 3, 0, "NEUFC", "ISL"),
        ("08 Mar 2025", "NEUFC", 4, 0, "EBFC", "ISL"),
        ("29 Nov 2024", "EBFC", 1, 0, "NEUFC", "ISL"),
        ("10 Feb 2024", "NEUFC", 3, 2, "EBFC", "ISL"),
        ("04 Dec 2023", "EBFC", 5, 0, "NEUFC", "ISL"),
    ],
    frozenset({"MCFC", "MBSG"}): [
        ("20 Mar 2026", "MBSG", 0, 1, "MCFC", "ISL"),
        ("01 Mar 2025", "MCFC", 2, 2, "MBSG", "ISL"),
        ("13 Sep 2024", "MBSG", 2, 2, "MCFC", "ISL"),
        ("04 May 2024", "MBSG", 1, 3, "MCFC", "ISL final"),
        ("15 Apr 2024", "MBSG", 2, 1, "MCFC", "ISL"),
    ],
    frozenset({"OFC", "SCD"}): [("16 Dec 2026", "OFC", 0, 1, "SCD", "ISL"), ("08 May 2026", "SCD", 1, 2, "OFC", "ISL")],
}


def h2h_text(a, b):
    games = H2H.get(frozenset({a, b}))
    if games is None:
        return ""
    games = games[:5]
    wa = sum(1 for _, h, hg, ag, aw, _c in games if (h == a and hg > ag) or (aw == a and ag > hg))
    wb = sum(1 for _, h, hg, ag, aw, _c in games if (h == b and hg > ag) or (aw == b and ag > hg))
    dr = len(games) - wa - wb
    n = len(games)
    lines = [f"HEAD TO HEAD (last {n} meeting{'s' if n != 1 else ''})"]
    for d, h, hg, ag, aw, c in games:
        lines.append(f"  {d}  {h} {hg}-{ag} {aw}  ({c})")
    pl = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    lines.append(f"  {a} {pl(wa, 'win')} · {pl(dr, 'draw')} · {b} {pl(wb, 'win')}")
    if n < 5:
        lines.append(f"  Only {n} competitive meeting{'s' if n != 1 else ''} so far.")
    return "\n".join(lines)


def two_team(home, away, table=None, asof=None, h2h=False):
    table = table or TABLE
    rows = sorted([home, away], key=lambda t: table[t][0])
    lines = ["Pos  Team    P  W  D  L   GD  Pts", "-" * 33]
    for t in rows:
        pos, p, w, d, l, gd, pts = table[t]
        lines.append(f"{pos:>3}  {t:<6} {p:>2} {w:>2} {d:>2} {l:>2}  {gd:>+3}  {pts:>3}")
    lines += ["", f"Standings as of {asof or AS_OF}."]
    if h2h:  # head to head is shown on the NEXT match only
        text = h2h_text(home, away)
        if text:
            lines += ["", text]
    return "\n".join(lines)


# Optional match details per finished match: (date, home, away) -> dict with keys
#   ht, goals [(min, team, scorer, assist)], cards [(min, team, player, "Yellow"/"Red")],
#   subs [(min, team, on, off)], stats {label: (home, away)}, potm, attendance, referee
DETAILS = {}
DETAILS[("2026-12-14", "KBFC", "PFC")] = dict(
    ht="0-0",
    cards=[(29, "", "A. Dohling", "Yellow"), (69, "", "N. Kosovic", "Yellow")],
    subs=[(34, "", "V. Mohanan", "A. Luna"), (46, "", "K. Sanathoi Singh", "M. Kipgen"),
          (66, "", "A. Singh", "A. Planas"), (66, "", "N. Shaiza", "K. Lhungdim"),
          (80, "", "L. Augustine", "Diego Raposo")],
    referee="A. Purkayastha")
DETAILS[("2026-12-16", "CFC", "IKFC")] = dict(
    ht="2-0",
    goals=[(34, "CFC", "Irfan Yadwad", "S. Prakadeswaran"), (45, "CFC", "Brison Fernandes", "S. Prakadeswaran")],
    subs=[(59, "IKFC", "T. Singh Huidrom", "R. Gabriel"), (60, "CFC", "B. Miranda", "B. Fernandes"),
          (71, "CFC", "L. Chawngthu", "N. Stojanovic"), (71, "CFC", "K. Pereira", "S. Prakadeswaran"),
          (82, "CFC", "D. Biswas", "M. Saheef"), (82, "CFC", "S. Rawat", "I. Yadwad"),
          (89, "IKFC", "L. Castanha", "L. Renthlei"), (89, "IKFC", "S. Das", "H. Sharma"), (89, "IKFC", "V. Sreekuttan", "S. Passi")],
    stats={"Possession %": (68, 32), "Shots": (22, 3), "On target": (7, 1), "Corners": (1, 3), "Fouls": (13, 12), "Saves": (1, 5)})
DETAILS[("2026-12-16", "OFC", "SCD")] = dict(
    ht="0-1",
    goals=[(45, "SCD", "Mohammed Aimen", "")])
DETAILS[("2026-12-17", "MCFC", "MBSG")] = dict(
    ht="2-1",
    goals=[(7, "MBSG", "Mehtab Singh", ""), (9, "MCFC", "Mehtab Singh (own goal)", ""),
           (24, "MCFC", "Wilmar Jordan Gil", "L. Majcen"), (61, "MBSG", "Miguel Figueira", "L. Colaco")])
DETAILS[("2026-12-17", "BFC", "EBFC")] = dict(
    ht="2-3",
    goals=[(15, "BFC", "Mihailo Perovic", ""), (23, "EBFC", "Dani Ramirez", ""), (29, "EBFC", "Raynier Fernandes", ""),
           (37, "EBFC", "Mohammed Asif Khan", ""), (45, "BFC", "Vinith Venkatesh", ""), (71, "BFC", "Mihailo Perovic", "")],
    stats={"Possession %": (68, 32), "Shots": (17, 5), "On target": (7, 4), "Corners": (10, 4)})




# ---- update 2026-12-21 (results, tables, head to head)
BEFORE[('2026-12-20', 'SCD', 'CHB')] = ('20 Dec 2026, before SCD vs CHB', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'SCD': (6, 9, 3, 4, 2, 3, 13), 'KBFC': (7, 8, 3, 4, 1, 3, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 9, 2, 1, 6, -13, 7), 'MCFC': (11, 9, 0, 3, 6, -10, 3), 'OFC': (12, 7, 0, 2, 5, -6, 2), 'IKFC': (13, 9, 0, 2, 7, -17, 2)})
RESULTS[('2026-12-20', 'SCD', 'CHB')] = ('1-2', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 8, 3, 4, 1, 3, 13), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 9, 0, 3, 6, -10, 3), 'OFC': (12, 7, 0, 2, 5, -6, 2), 'IKFC': (13, 9, 0, 2, 7, -17, 2)})
DETAILS[('2026-12-20', 'SCD', 'CHB')] = {'ht': '0-1', 'goals': [(23, 'CHB', 'Bogdan Mandić', ''), (74, 'SCD', 'Rodriguinho', ''), ('90+6', 'CHB', 'Sebastián Gutiérrez (pen)', '')], 'cards': [(5, 'CHB', 'Dramane Salou', 'Yellow'), (68, 'CHB', 'Trijoy Dias', 'Yellow'), (80, 'CHB', 'Lalremruata Ralte', 'Yellow'), (84, 'SCD', 'Rodriguinho', 'Yellow'), ('90+5', 'SCD', 'Nora Fernandes', 'Yellow')], 'subs': [(45, 'SCD', 'Clarence Savio', 'Lamgoulen Gou Hangshing'), (66, 'CHB', 'Wahengbam Angousana Luwang', 'Kingslee Fernandes'), (71, 'SCD', 'Akshat Mehra', 'Lalrinliana Hnamte'), (78, 'CHB', 'Wayde Lekay', 'Bogdan Mandić'), (78, 'CHB', 'Phijam Sanathoi Meetei', 'Trijoy Dias'), (88, 'CHB', 'Stendly Teotonio Fernandes', 'Vincy Barretto')], 'stats': {'Possession %': (55, 45), 'Shots': (12, 20), 'On target': (3, 8), 'Corners': (2, 7), 'Fouls': (18, 14), 'Saves': (6, 2)}}
BEFORE[('2026-12-20', 'OFC', 'KBFC')] = ('20 Dec 2026, before OFC vs KBFC', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 8, 3, 4, 1, 3, 13), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 9, 0, 3, 6, -10, 3), 'OFC': (12, 7, 0, 2, 5, -6, 2), 'IKFC': (13, 9, 0, 2, 7, -17, 2)})
RESULTS[('2026-12-20', 'OFC', 'KBFC')] = ('0-0', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'OFC': (11, 8, 0, 3, 5, -6, 3), 'MCFC': (12, 9, 0, 3, 6, -10, 3), 'IKFC': (13, 9, 0, 2, 7, -17, 2)})
DETAILS[('2026-12-20', 'OFC', 'KBFC')] = {'cards': [(58, 'KBFC', 'Amey Ranawade', 'Yellow'), (68, 'OFC', 'Nandha Kumar Sekar', 'Yellow'), (73, 'OFC', 'Thoiba Singh Moirangthem', 'Yellow'), (90, 'OFC', 'Stephen Eze', 'Yellow'), ('90+5', 'OFC', 'Jeremy Zohminghlua', 'Yellow'), ('90+6', 'KBFC', 'Fallou Ndiaye', 'Yellow')], 'subs': [(55, 'KBFC', 'Vibin Mohanan', 'Ms Sreekuttan'), (67, 'OFC', 'Mahmoud Eid', 'Éverton Nascimento De Mendonça'), (67, 'OFC', 'Nandha Kumar Sekar', 'Nihal Sudeesh'), (72, 'KBFC', 'Ebindas Yesudasan', 'Mohammed Sanan K'), (84, 'KBFC', 'Korou Singh', 'Andre Green'), (88, 'OFC', 'Lalrinfela Khiangte', 'Rahul Kannoly'), ('90+6', 'OFC', 'Ritwik Das', 'Rahim Ali')], 'stats': {'Possession %': (49, 51), 'Shots': (15, 10), 'On target': (6, 3), 'Corners': (6, 5), 'Fouls': (17, 14), 'Saves': (3, 6)}, 'attendance': '3,480'}
H2H[frozenset({'BFC', 'KBFC'})] = [('11 Apr 2026', 'BFC', 1, 2, 'KBFC', 'Indian Super League'), ('07 Dec 2024', 'BFC', 4, 2, 'KBFC', 'Indian Super League'), ('25 Oct 2024', 'KBFC', 1, 3, 'BFC', 'Indian Super League'), ('02 Mar 2024', 'BFC', 1, 0, 'KBFC', 'Indian Super League'), ('21 Sep 2023', 'KBFC', 2, 1, 'BFC', 'Indian Super League')]
H2H[frozenset({'CHB', 'BFC'})] = []
H2H[frozenset({'EBFC', 'OFC'})] = [('28 Apr 2026', 'EBFC', 3, 0, 'OFC', 'Indian Super League'), ('12 Dec 2024', 'EBFC', 1, 2, 'OFC', 'Indian Super League'), ('22 Oct 2024', 'OFC', 2, 1, 'EBFC', 'Indian Super League'), ('29 Feb 2024', 'OFC', 2, 1, 'EBFC', 'Indian Super League'), ('22 Dec 2023', 'EBFC', 0, 0, 'OFC', 'Indian Super League')]
H2H[frozenset({'MCFC', 'NEUFC'})] = [('01 Mar 2026', 'MCFC', 1, 1, 'NEUFC', 'Indian Super League'), ('07 Feb 2025', 'NEUFC', 0, 2, 'MCFC', 'Indian Super League'), ('30 Dec 2024', 'MCFC', 0, 3, 'NEUFC', 'Indian Super League'), ('12 Mar 2024', 'MCFC', 4, 1, 'NEUFC', 'Indian Super League'), ('24 Sep 2023', 'NEUFC', 1, 2, 'MCFC', 'Indian Super League')]
H2H[frozenset({'SCD', 'PFC'})] = [('02 May 2026', 'SCD', 0, 0, 'PFC', 'Indian Super League')]

# ---- update 2026-12-21 evening (MCFC v IKFC)
BEFORE[('2026-12-21', 'MCFC', 'IKFC')] = ('21 Dec 2026, before MCFC vs IKFC', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'OFC': (11, 8, 0, 3, 5, -6, 3), 'MCFC': (12, 9, 0, 3, 6, -10, 3), 'IKFC': (13, 9, 0, 2, 7, -17, 2)})
RESULTS[('2026-12-21', 'MCFC', 'IKFC')] = ('1-0', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)})
DETAILS[('2026-12-21', 'MCFC', 'IKFC')] = {'ht': '1-0', 'goals': [(38, 'MCFC', 'Noufal', '')], 'cards': [(14, 'IKFC', 'Ayush Chhikara', 'Yellow'), (16, 'MCFC', 'Noufal', 'Yellow'), (19, 'IKFC', 'Nishchal Chandan', 'Yellow'), (29, 'MCFC', 'Farukh Choudhary', 'Yellow'), (36, 'IKFC', 'Wayne Vaz', 'Yellow'), ('45+2', 'MCFC', 'Zothanpuia', 'Yellow'), (68, 'MCFC', 'Luka Majcen', 'Yellow'), (86, 'MCFC', 'Noufal', 'Red'), (88, 'IKFC', 'Sourav Das', 'Yellow')], 'subs': [(57, 'MCFC', 'Bijay Chhetri', 'Sahil Panwar'), (57, 'MCFC', 'Carlos Javier Delgado Rodríguez', 'Lazar Cirkovic'), (66, 'MCFC', 'Brandon Fernandes', 'Lalnuntluanga Bawitlung'), (66, 'IKFC', 'Sourav Das', 'Wayne Vaz'), (66, 'IKFC', 'Rosenberg Gabriel', 'Sumeet Passi'), (77, 'IKFC', 'Leewan Castanha', 'Laldinliana Renthlei'), (77, 'IKFC', 'Manvir Singh Saini', 'Nishchal Chandan'), (85, 'IKFC', 'Aphaoba Singh Ashangbam', 'Thoi Singh Huidrom'), (86, 'MCFC', 'Nathan Asher Rodrigues', 'Luka Majcen')], 'stats': {'Possession %': (51, 49), 'Shots': (12, 5), 'On target': (4, 1), 'Corners': (2, 1), 'Fouls': (13, 23), 'Saves': (1, 3)}}
H2H[frozenset({'MCFC', 'OFC'})] = [('05 Apr 2026', 'MCFC', 1, 0, 'OFC', 'Indian Super League'), ('05 Dec 2024', 'OFC', 0, 0, 'MCFC', 'Indian Super League'), ('27 Oct 2024', 'MCFC', 1, 1, 'OFC', 'Indian Super League'), ('08 Apr 2024', 'MCFC', 2, 1, 'OFC', 'Indian Super League'), ('28 Sep 2023', 'OFC', 2, 2, 'MCFC', 'Indian Super League')]
H2H[frozenset({'PFC', 'IKFC'})] = [('20 Apr 2026', 'PFC', 3, 0, 'IKFC', 'Indian Super League')]
TABLE = {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)}
AS_OF = '21 Dec 2026, after MCFC 1-0 IKFC'

# ---- update 2026-12-22 (BFC v PFC, FCG v MBSG)
BEFORE[('2026-12-22', 'BFC', 'PFC')] = ('22 Dec 2026, before BFC vs PFC', {'BFC': (1, 8, 6, 2, 0, 8, 20), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 8, 3, 3, 2, -1, 12), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)})
RESULTS[('2026-12-22', 'BFC', 'PFC')] = ('0-0', {'BFC': (1, 9, 6, 3, 0, 8, 21), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 9, 3, 4, 2, -1, 13), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)})
DETAILS[('2026-12-22', 'BFC', 'PFC')] = {'ht': '0-0', 'cards': [(30, 'BFC', 'Naorem Roshan Singh', 'Yellow'), (37, 'BFC', 'Menno Koch', 'Yellow'), (45, 'BFC', 'Soham Naveen Varshneya', 'Yellow'), (53, 'BFC', 'Vinith Venkatesh', 'Yellow'), (79, 'PFC', 'Gurkirat Singh', 'Yellow'), (86, 'BFC', 'Ashique Kuruniyan', 'Yellow'), (90, 'PFC', 'Bijoy Varghese', 'Yellow')], 'subs': [(57, 'BFC', 'Ashique Kuruniyan', 'Soham Naveen Varshneya'), (57, 'BFC', 'Lalremtluanga Fanai', 'Vinith Venkatesh'), (64, 'PFC', 'Khaiminthang Lhungdim', 'Ngarin Shaiza'), (70, 'PFC', 'Vishal Yadav', 'Diego Henrique Oliveira Raposo'), (70, 'PFC', 'Gurkirat Singh', 'Alfred Planas'), (70, 'PFC', 'Bishu Sharma', 'Raphaël Éric Messi Bouli'), (72, 'BFC', 'Sunil Chhetri', 'Suresh Singh Wangjam'), (72, 'BFC', 'Ricky Meetei', 'Naorem Roshan Singh'), (82, 'PFC', 'Manglenthang Kipgen', 'Konsam Sanathoi Singh'), (85, 'BFC', 'Monirul Molla', 'Shivaldo Singh Chingangbam')], 'stats': {'Possession %': (62, 38), 'Shots': (20, 10), 'On target': (3, 2), 'Corners': (5, 4), 'Fouls': (12, 4), 'Saves': (2, 2)}}
BEFORE[('2026-12-22', 'FCG', 'MBSG')] = ('22 Dec 2026, before FCG vs MBSG', {'BFC': (1, 9, 6, 3, 0, 8, 21), 'MBSG': (2, 10, 6, 2, 2, 4, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 9, 4, 3, 2, 4, 15), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 9, 3, 4, 2, -1, 13), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)})
RESULTS[('2026-12-22', 'FCG', 'MBSG')] = ('2-1', {'BFC': (1, 9, 6, 3, 0, 8, 21), 'MBSG': (2, 11, 6, 2, 3, 3, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 10, 5, 3, 2, 5, 18), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 9, 3, 4, 2, -1, 13), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)})
DETAILS[('2026-12-22', 'FCG', 'MBSG')] = {'ht': '2-0', 'goals': [(7, 'FCG', 'Christian Borrego', 'Sitroy Carvalho'), ('45+4', 'FCG', 'Muhammed Nemil', 'Alejandro Vallejo'), (51, 'MBSG', 'Dejan Drazic', '')], 'cards': [(36, 'FCG', 'Haobam Tomba Singh', 'Yellow'), (56, 'FCG', 'Alejandro Vallejo', 'Yellow'), (89, 'MBSG', 'Deepak Tangri', 'Yellow'), ('90+1', 'MBSG', 'Subashish Bose', 'Red')], 'subs': [(34, 'MBSG', 'Deepak Tangri', 'Manvir Singh'), (45, 'MBSG', 'Alex Saji', 'Alberto Rodríguez Martín'), (58, 'FCG', 'Kc Malsawmsanga', 'Isak Vanlalruatfela'), (58, 'FCG', 'Ronney Kharbudon', 'Muhammed Nemil'), (67, 'FCG', 'Prachit Vishwas', 'Haobam Tomba Singh'), (72, 'MBSG', 'Jamie Maclaren', 'Apuia'), (79, 'MBSG', 'Suhail Bhat', 'Lee Harry Erwin'), (84, 'FCG', 'Akash Sangwan', 'Franchu'), (85, 'FCG', 'Álex Zalaya', 'Saveme Tariang')], 'stats': {'Possession %': (48, 52), 'Shots': (16, 21), 'On target': (7, 5), 'Corners': (6, 9), 'Fouls': (9, 4), 'Saves': (4, 4)}}
H2H[frozenset({'EBFC', 'FCG'})] = [('05 Mar 2026', 'EBFC', 0, 0, 'FCG', 'Indian Super League'), ('07 Dec 2025', 'FCG', 0, 0, 'EBFC', 'Super Cup final, FCG won 6-5 on penalties'), ('19 Jan 2025', 'FCG', 1, 0, 'EBFC', 'Indian Super League'), ('27 Sep 2024', 'EBFC', 2, 3, 'FCG', 'Indian Super League'), ('06 Mar 2024', 'FCG', 1, 0, 'EBFC', 'Indian Super League')]
H2H[frozenset({'MBSG', 'KBFC'})] = [('14 Feb 2026', 'MBSG', 2, 0, 'KBFC', 'Indian Super League'), ('26 Apr 2025', 'KBFC', 1, 2, 'MBSG', 'Super Cup quarter-final'), ('15 Feb 2025', 'KBFC', 0, 3, 'MBSG', 'Indian Super League'), ('14 Dec 2024', 'MBSG', 3, 2, 'KBFC', 'Indian Super League'), ('13 Mar 2024', 'KBFC', 3, 4, 'MBSG', 'Indian Super League')]
H2H[frozenset({'CHB', 'BFC'})] = [('29 Apr 2017', 'BFC', 3, 0, 'CHB', 'I-League'), ('27 Jan 2017', 'CHB', 2, 1, 'BFC', 'I-League'), ('08 Mar 2014', 'BFC', 3, 0, 'CHB', 'I-League'), ('06 Dec 2013', 'CHB', 1, 3, 'BFC', 'I-League')]
H2H[frozenset({'BFC', 'KBFC'})] = [('11 Apr 2026', 'BFC', 1, 2, 'KBFC', 'Indian Super League'), ('07 Dec 2024', 'BFC', 4, 2, 'KBFC', 'Indian Super League'), ('25 Oct 2024', 'KBFC', 1, 3, 'BFC', 'Indian Super League'), ('23 Aug 2024', 'BFC', 1, 0, 'KBFC', 'Durand Cup quarter-final'), ('02 Mar 2024', 'BFC', 1, 0, 'KBFC', 'Indian Super League')]
H2H[frozenset({'EBFC', 'OFC'})] = [('28 Apr 2026', 'EBFC', 3, 0, 'OFC', 'Indian Super League'), ('12 Dec 2024', 'EBFC', 1, 2, 'OFC', 'Indian Super League'), ('22 Oct 2024', 'OFC', 2, 1, 'EBFC', 'Indian Super League'), ('29 Feb 2024', 'OFC', 2, 1, 'EBFC', 'Indian Super League'), ('28 Jan 2024', 'EBFC', 3, 2, 'OFC', 'Super Cup final, aet')]
H2H[frozenset({'MCFC', 'OFC'})] = [('05 Apr 2026', 'MCFC', 1, 0, 'OFC', 'Indian Super League'), ('05 Dec 2024', 'OFC', 0, 0, 'MCFC', 'Indian Super League'), ('27 Oct 2024', 'MCFC', 1, 1, 'OFC', 'Indian Super League'), ('08 Apr 2024', 'MCFC', 2, 1, 'OFC', 'Indian Super League'), ('25 Jan 2024', 'OFC', 1, 0, 'MCFC', 'Super Cup semi-final')]
H2H[frozenset({'FCG', 'MBSG'})] = [('22 Dec 2026', 'FCG', 2, 1, 'MBSG', 'Indian Super League'), ('09 May 2026', 'FCG', 1, 1, 'MBSG', 'Indian Super League'), ('30 Apr 2025', 'FCG', 3, 1, 'MBSG', 'Super Cup semi-final'), ('08 Mar 2025', 'MBSG', 2, 0, 'FCG', 'Indian Super League'), ('20 Dec 2024', 'FCG', 2, 1, 'MBSG', 'Indian Super League')]
H2H[frozenset({'BFC', 'PFC'})] = [('22 Dec 2026', 'BFC', 0, 0, 'PFC', 'Indian Super League'), ('27 Feb 2026', 'BFC', 0, 2, 'PFC', 'Indian Super League'), ('05 Nov 2025', 'BFC', 0, 0, 'PFC', 'Super Cup, PFC won on penalties'), ('01 Feb 2025', 'PFC', 3, 2, 'BFC', 'Indian Super League'), ('18 Oct 2024', 'BFC', 1, 0, 'PFC', 'Indian Super League')]
TABLE = {'BFC': (1, 9, 6, 3, 0, 8, 21), 'MBSG': (2, 11, 6, 2, 3, 3, 20), 'NEUFC': (3, 10, 5, 3, 2, 10, 18), 'CFC': (4, 10, 5, 3, 2, 9, 18), 'FCG': (5, 10, 5, 3, 2, 5, 18), 'KBFC': (6, 9, 3, 5, 1, 3, 14), 'SCD': (7, 10, 3, 4, 3, 2, 13), 'PFC': (8, 9, 3, 4, 2, -1, 13), 'EBFC': (9, 8, 3, 2, 3, 6, 11), 'CHB': (10, 10, 3, 1, 6, -12, 10), 'MCFC': (11, 10, 1, 3, 6, -9, 6), 'OFC': (12, 8, 0, 3, 5, -6, 3), 'IKFC': (13, 10, 0, 2, 8, -18, 2)}
AS_OF = '22 Dec 2026, after FCG 2-1 MBSG'

def report(date, h, a, score):
    d = DETAILS.get((date, h, a), {})
    out = [f"FT: {h} {score} {a}" + (f"  (HT {d['ht']})" if d.get("ht") else "")]
    if d.get("goals"):
        out += ["", "GOALS"]
        for m, t, p, ast in d["goals"]:
            out.append(f"{m:>4}'  {t:<5} {p}" + (f" (assist: {ast})" if ast else ""))
    if d.get("cards"):
        out += ["", "CARDS"]
        for m, t, p, c in d["cards"]:
            out.append(f"{m:>4}'  {t:<5} {p} - {c}")
    if d.get("subs"):
        out += ["", "SUBSTITUTIONS"]
        for m, t, on, off in d["subs"]:
            out.append(f"{m:>4}'  {t:<5} {on} on, {off} off")
    if d.get("stats"):
        out += ["", f"STATS            {h:>5} {a:>5}"]
        for k, (x, y) in d["stats"].items():
            out.append(f"{k:<16} {x:>5} {y:>5}")
    extra = [f"Player of the match: {d['potm']}" if d.get("potm") else "",
             f"Attendance: {d['attendance']}" if d.get("attendance") else "",
             f"Referee: {d['referee']}" if d.get("referee") else ""]
    extra = [e for e in extra if e]
    if extra:
        out += [""] + extra
    return "\n".join(out)


def describe(date, h, a, team=None):
    """Finished: report + full table. Next match only: 2-team table. Later matches: nothing.
    In a team's own calendar, 'next match' means that team's next match."""
    if (date, h, a) in RESULTS:
        score, snap = RESULTS[(date, h, a)]
        return (report(date, h, a, score) + "\n\nFULL TABLE\n"
                + full_table(snap, f"Full ISL table after {h} {score} {a}."))
    nxt = next((f for f in FIX if (f[0], f[2], f[3]) not in RESULTS
                and (team is None or team in (f[2], f[3]))), None)
    if nxt and (date, h, a) == (nxt[0], nxt[2], nxt[3]):
        return two_team(h, a, h2h=True)
    return ""


stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
KEY_TEXT = "CLUB COLOURS (home shirts)\n" + "\n".join(
    f"{COLOUR[c]}  {c}  {CLUBS[c]}" for c in sorted(CLUBS))
# Playoffs & final: placeholders until the teams are known (all 19:30 IST = 14:00 UTC)
PLAYOFFS = [
    ("2027-04-24", "🏆 ISL Playoff 1: 4th vs 5th"),
    ("2027-04-25", "🏆 ISL Playoff 2: 3rd vs 6th"),
    ("2027-04-28", "🏆 ISL Semi-final 1 (1st leg): Playoff 1 winner vs 1st"),
    ("2027-04-29", "🏆 ISL Semi-final 2 (1st leg): Playoff 2 winner vs 2nd"),
    ("2027-05-02", "🏆 ISL Semi-final 1 (2nd leg): 1st vs Playoff 1 winner"),
    ("2027-05-03", "🏆 ISL Semi-final 2 (2nd leg): 2nd vs Playoff 2 winner"),
    ("2027-05-08", "🏆 ISL FINAL"),
]


def build_ics(name, team=None):
    """Whole league (team=None) or one club's matches (+ playoff placeholders)."""
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Claude//ISL 2026-27//EN",
           "CALSCALE:GREGORIAN", "METHOD:PUBLISH", fold(f"X-WR-CALNAME:{esc(name)}"),
           "X-WR-TIMEZONE:UTC", "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    cal_desc = ("ISL fixtures with standings, updated after each match day.\n"
                "Add once: it keeps working every season, no need to add it again next year.\n"
                "Preview: https://sultan-gaming.github.io/football-calendars/isl/\n\n" + KEY_TEXT)
    out.append(fold(f"X-WR-CALDESC:{esc(cal_desc)}"))
    for date, ko, h, a, wk, venue in FIX:
        if team and team not in (h, a):
            continue
        start = datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M")
        end = start + timedelta(hours=2)
        title = f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - ISL (Wk {wk})"
        out += [
            "BEGIN:VEVENT",
            f"UID:isl2627-{date}-{h}-{a}@claude",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{start:%Y%m%dT%H%M%S}Z",
            f"DTEND:{end:%Y%m%dT%H%M%S}Z",
            fold(f"SUMMARY:{esc(title)}"),
            fold(f"LOCATION:{esc(venue)}"),
        ]
        desc = describe(date, h, a, team)
        if desc:
            out.append(fold(f"DESCRIPTION:{esc(desc)}"))
        out.append("END:VEVENT")
    for date, title in PLAYOFFS:
        start = datetime.strptime(f"{date} 14:00", "%Y-%m-%d %H:%M")
        out += ["BEGIN:VEVENT", f"UID:isl2627-po-{date}@claude", f"DTSTAMP:{stamp}",
                f"DTSTART:{start:%Y%m%dT%H%M%S}Z", f"DTEND:{start + timedelta(hours=2):%Y%m%dT%H%M%S}Z",
                fold(f"SUMMARY:{esc(title)}"),
                fold(f"DESCRIPTION:{esc('Teams and venue to be confirmed. Updated automatically when announced.')}"),
                "END:VEVENT"]
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"


import os
import share as _share
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "isl")


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


write("isl.ics", build_ics("ISL 2026-27"))   # main link: keep the name, existing subscribers use it
for c in CLUBS:
    write(f"teams/{c}.ics", build_ics(f"ISL · {CLUBS[c]}", team=c))

# ---------- Preview page (index.html): the calendar as it looks on a phone ----------
import html as _h

FEED = "sultan-gaming.github.io/football-calendars/isl/isl.ics"
cards, last_month, last_day = [], None, None
nxt = next((f for f in FIX if (f[0], f[2], f[3]) not in RESULTS), None)
TEAM_NEXT = {}
for _c in CLUBS:
    _f = next((f for f in FIX if (f[0], f[2], f[3]) not in RESULTS and _c in (f[2], f[3])), None)
    if _f:
        TEAM_NEXT[_c] = (_f[0], _f[2], _f[3])
for date, ko, h, a, wk, venue in FIX:
    d = datetime.strptime(date, "%Y-%m-%d")
    month = d.strftime("%B %Y")
    if month != last_month:
        cards.append(f'<h2 class="mo">{month}</h2>')
        last_month = month
    if date != last_day:
        cards.append(f'<div class="day">{d.strftime("%a %d %b")}</div>')
        last_day = date
    IST = timedelta(hours=5, minutes=30)  # preview page shows Indian Standard Time
    ko_ist_dt = datetime.strptime(f"{date} {ko}", "%Y-%m-%d %H:%M") + IST
    ko_ist = ko_ist_dt.strftime("%H:%M")
    end = (ko_ist_dt + timedelta(hours=2)).strftime("%H:%M")
    title = f"{COLOUR[h]} {h} vs {a} {COLOUR[a]} - ISL (Wk {wk})"
    desc = describe(date, h, a)
    key = (date, h, a)
    nx_for = [c for c, k in TEAM_NEXT.items() if k == key]
    if nxt and key == (nxt[0], nxt[2], nxt[3]):
        nx_for.append("ALL")
    if key in RESULTS:
        tag = '<span class="tag done">Finished</span>'
    elif nx_for:
        tag = '<span class="tag next nxt">Next match</span>'
    else:
        tag = ""
    if key in RESULTS and key in BEFORE:
        b_asof, b_tab = BEFORE[key]
        notes = (f'<details open><summary>Before match</summary>'
                 f'<pre>{_h.escape(two_team(h, a, b_tab, b_asof))}</pre></details>'
                 f'<details open><summary>After match</summary>'
                 f'<pre>{_h.escape(desc)}</pre></details>')
    elif key in RESULTS:
        notes = f'<details open><summary>Notes</summary><pre>{_h.escape(desc)}</pre></details>'
    elif nx_for:
        notes = (f'<details class="nxd" open><summary>Table · head to head</summary>'
                 f'<pre>{_h.escape(two_team(h, a, h2h=True))}</pre></details>')
    else:
        notes = ""
    cards.append(
        f'<div class="ev" data-t="{h} {a}" data-when="{date} {ko}" data-next="{" ".join(nx_for)}"><div class="t">{ko_ist}<br><span>{end}</span></div>'
        f'<div class="b">{tag}<div class="n">{_h.escape(title)}</div>'
        f'<div class="v">📍 {_h.escape(venue)}</div>{notes}</div></div>')

KEY_HTML = "".join(
    f'<div class="kr"><span class="ke">{COLOUR[c]}</span><b>{c}</b><span>{_h.escape(CLUBS[c])}</span></div>'
    for c in sorted(CLUBS))
import urllib.parse as _up
FEED_ENC = _up.quote(FEED, safe="")
SHARE_PAGE = "https://sultan-gaming.github.io/football-calendars/isl/"
SHARE_TEXT = ("⚽ ISL calendar for your phone: every match, kit colours, standings and head to head, "
              "updated automatically after every match day. Add it once and it works every season 👉 " + SHARE_PAGE)
SHARE_TEXT_URL = _up.quote(SHARE_TEXT)
import json as _json
SHARE_TEXT_JS = _json.dumps(SHARE_TEXT.replace(" 👉 " + SHARE_PAGE, ""))
updated = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).strftime("%d %b %Y, %H:%M IST")
PICK = "".join(
    f'<label class="ck"><input type="checkbox" value="{c}"><span>{COLOUR[c]} {_h.escape(CLUBS[c])}</span></label>'
    for c in sorted(CLUBS, key=lambda c: CLUBS[c]))
CLUBS_JS = _json.dumps({c: f"{COLOUR[c]} {CLUBS[c]}" for c in CLUBS}, ensure_ascii=False)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ISL 2026-27 calendar</title>
{_share.head("isl")}
<style>
:root{{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0b6e4f;--pre:#f1f1ee}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#4cc79a;--pre:#262626}}}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 -apple-system,system-ui,sans-serif;background:var(--bg);color:var(--tx)}}
main{{max-width:560px;margin:auto;padding:20px 14px 40px}}
h1{{font-size:22px;margin:0 0 4px}}h2{{font-size:17px;margin:26px 0 4px}}
.sub{{color:var(--mu);font-size:13px;margin:0 0 14px}}
.btns{{display:flex;gap:8px;flex-wrap:wrap}}
.btn{{display:inline-block;padding:9px 14px;border-radius:10px;background:var(--ac);color:#fff;text-decoration:none;font-weight:600;font-size:14px}}
button.btn{{font:inherit;cursor:pointer}}
.btn.alt{{background:transparent;color:var(--ac);border:1px solid var(--ac)}}
.day{{font-size:12px;color:var(--mu);font-weight:600;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em}}
.ev{{display:flex;gap:12px;background:var(--card);border:1px solid var(--bd);border-left:4px solid var(--bd);border-radius:10px;padding:10px 12px;margin-bottom:8px}}
.ev.hl{{border-left-color:var(--ac)}}
.t{{font-size:13px;font-weight:600;min-width:44px}}.t span{{color:var(--mu);font-weight:400}}
.b{{flex:1;min-width:0}}.n{{font-weight:600}}.v{{font-size:13px;color:var(--mu)}}
.tag{{font-size:11px;font-weight:700;padding:2px 8px;border-radius:6px;display:inline-block;margin-bottom:4px}}
.tag.next{{background:#dff3ea;color:#0b6e4f}}.tag.done{{background:#e6e6e3;color:#444}}
summary{{cursor:pointer;font-size:13px;color:var(--ac);margin-top:6px}}
pre{{font:11.5px/1.5 ui-monospace,Menlo,monospace;background:var(--pre);padding:10px;border-radius:8px;overflow-x:auto;margin:6px 0 0}}
.once{{background:var(--card);border:1px solid var(--ac);border-radius:10px;padding:10px 12px;margin:14px 0 8px;font-size:14px}}
.why{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:8px 12px;margin-bottom:6px}}
.why ul{{margin:6px 0 2px;padding-left:4px;list-style:none;font-size:14px}}.why li{{padding:3px 0}}
.key{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:6px 12px}}
.kr{{display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid var(--bd);font-size:14px}}
.kr:last-child{{border-bottom:0}}.ke{{width:44px}}.kr b{{width:52px}}.kr span:last-child{{color:var(--mu)}}
footer{{color:var(--mu);font-size:12px;margin-top:28px}}
.box{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px;margin:12px 0}}
.q{{font-weight:700;margin:0 0 8px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:6px}}
.ck{{display:flex;gap:8px;align-items:center;font-size:14px;padding:6px 8px;border:1px solid var(--bd);border-radius:8px;cursor:pointer}}
.ck input{{width:18px;height:18px;accent-color:var(--ac)}}
.subrow{{border-top:1px solid var(--bd);padding:10px 0 2px;margin-top:10px}}.subrow b{{display:block;margin-bottom:6px}}
.hide{{display:none}}
.ev .nxt,.ev .nxd{{display:none}}.ev.on .nxt{{display:inline-block}}.ev.on .nxd{{display:block}}.ev.on{{border-left-color:var(--ac)}}
.lg{{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}}.lg a,.lg span{{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}}.lg .cur{{background:var(--ac);border-color:var(--ac);color:#fff}}
.srch{{width:100%;padding:10px 12px;font:inherit;font-size:15px;border:1px solid var(--bd);border-radius:10px;background:var(--bg);color:var(--tx);margin:0 0 8px}}.ck.off{{display:none}}
</style></head><body><main>
<nav class="lg"><span class="cur">🇮🇳 ISL</span><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><a href="https://sultan-gaming.github.io/football-calendars/clubs/">🔍 Clubs</a></nav>
<h1>⚽ ISL 2026-27 calendar</h1>
<p class="sub">All times IST (Indian Standard Time) · Updated {updated}</p>
<div class="box">
<p class="q">Which team's calendar do you want?</p>
<input id="q" class="srch" type="search" placeholder="🔍 Search clubs…" autocomplete="off">
<div class="grid">{PICK}</div>
<div class="btns" style="margin-top:10px"><button class="btn alt" type="button" id="all">Show all matches</button></div>
<div id="subs"></div>
</div>
{_share.bar("isl")}
<div class="once">✅ <b>Add it once, and that's it.</b> The same link keeps working every season. Next year's fixtures appear automatically.</div>
<details class="why"><summary>💡 Why use it</summary><ul>
<li>🆓 <b>Free:</b> no app, no ads, no sign-up</li>
<li>🔒 <b>Private:</b> no login, no personal data collected</li>
<li>📱 <b>Works with your calendar:</b> iPhone, Mac, Google, Samsung, Outlook</li>
<li>⏰ <b>Never miss kick-off:</b> set one alert on the ISL calendar</li>
<li>🗓️ <b>Plan around matches:</b> next to your other plans</li>
<li>🏠 <b>Widgets and lock screen:</b> upcoming matches show automatically</li>
<li>✈️ <b>Works offline:</b> once synced, it's on your phone</li>
<li>🌍 <b>Right time anywhere:</b> your phone's own time zone</li>
<li>🤝 <b>Easy to share:</b> one link for your friends</li>
<li>♻️ <b>Set and forget:</b> works every season</li>
</ul></details>
<h2 id="fxh">Fixtures</h2>
{''.join(cards)}
<h2 id="end">Club colours</h2>
<div class="key">{KEY_HTML}</div>
<footer>Finished matches show the before-match table, then the match report and full table · the next match shows its two-team table. Tick clubs to see each one's own next match.</footer>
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
const SITE = "sultan-gaming.github.io/football-calendars/isl";
const boxes = [...document.querySelectorAll('.ck input')];
function feedUrls(path, label) {{
  const https = "https://" + SITE + "/" + path;
  return '<div class="subrow"><b>' + label + '</b><div class="btns">'
    + '<a class="btn" href="webcal://' + SITE + '/' + path + '">Subscribe (iPhone / Mac)</a>'
    + '<a class="btn alt" href="https://calendar.google.com/calendar/r?cid=' + encodeURIComponent('webcal://' + SITE + '/' + path) + '">Google</a>'
    + '<a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=' + encodeURIComponent(https) + '&name=' + encodeURIComponent('ISL ' + label) + '">Outlook</a>'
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
  let html = showAll ? feedUrls('isl.ics', 'All ISL matches')
    : sel.map(c => feedUrls('teams/' + c + '.ics', CLUBS[c])).join('');
  if (sel.length) html += '<p class="sub" style="margin-top:8px">' + (sel.length > 1 ? 'Add each team you picked. Matches between your teams appear in both. ' : '') + 'Playoff and final dates are included.</p>';
  document.getElementById('subs').innerHTML = html;
  try {{ localStorage.setItem('isl_teams', sel.join(',')); }} catch (e) {{}}
  history.replaceState(null, '', sel.length ? '#' + sel.join(',') : location.pathname);
}}
let start = (location.hash.slice(1) || '').split(',').filter(Boolean);
if (!start.length) {{ try {{ start = (localStorage.getItem('isl_teams') || '').split(',').filter(Boolean); }} catch (e) {{}} }}
boxes.forEach(b => {{ b.checked = start.includes(b.value); b.addEventListener('change', render); }});
document.getElementById('all').onclick = () => {{ boxes.forEach(b => b.checked = false); render(); }};
render();
</script>
{_share.script("isl")}
</body></html>"""
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(_share.finish(page, "isl"))
print(len(FIX), "matches; wrote isl.ics,", len(CLUBS), "team feeds, index.html")
