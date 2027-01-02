"""The sounds of the starter film. cut.py reads EVENTS and MUSIC.

One line = shot, second in that shot, sound, loudness in dB (0 is very loud, -12 normal, -24 quiet), left -1 to right 1.
All sounds are in tools/sounds.py. Listen to one:  python tools/sounds.py boom
"""

from sounds import *

EVENTS = [
    # the walk home: steps, a few birds, evening air
    ("s01", 0.0, wind(4.5, 200, 900), -26, 0),
    ("s01", 0.0, steps(2.7, 1.9, "stone"), -13, 0),
    ("s01", 0.2, birds(2.6), -30, 0.4),
    # the shadow at the door
    ("s02", -0.10, whoosh(0.35), -15, 0),
    ("s02", 0.35, bell("D5", 2.0), -20, 0.2),
    ("s02", 0.0, drone(3.9, 49), -20, 0),
    # the key
    ("s03", -0.06, whoosh(0.22, 700, 5200), -18, 0),
    ("s03", 0.30, jingle(), -17, 0.1),
    ("s03", 0.85, jingle(), -23, 0.1),
    # the joke: everything stops, only a cricket of a clock
    ("s04", 0.0, pop(), -20, 0),
    ("s04", 0.2, clock(1.6, 0.5), -24, 0.3),
    # look down
    ("s05", 0.22, whoosh(0.45, 300, 5200, 0.4), -9, 0),
    ("s05", 0.60, thump(), -10, 0),
    ("s05", 0.95, heart(), -7, 0),
    # far too close: the riser ends exactly on the blow
    ("s06", -0.78, riser(0.9), -12, 0),
    ("s06", 0.12, slam(), -5, 0),
    ("s06", 0.5, drone(1.8, 41), -14, 0),
    # the first shot again
    ("s07", 0.0, steps(2.7, 1.9, "stone"), -14, 0),
    ("s07", 0.0, wind(3.5, 200, 900, seed=2), -25, 0),
    ("s07", 0.3, drone(3.0, 49), -17, 0),
]

# the tune: beat, note, loudness. It is the same four bars again and again, like a music box that winds down.
BAR = [
    [(0, "D2", 0.8), (0, "A4", 0.6), (1, "F5", 0.5), (2, "E5", 0.5), (3, "D5", 0.6)],
    [(0, "A#1", 0.8), (0, "D5", 0.6), (1, "F5", 0.4), (2, "A4", 0.6)],
    [(0, "G1", 0.8), (0, "G4", 0.6), (1, "A#4", 0.5), (2, "D5", 0.6), (3, "C#5", 0.5)],
    [(0, "A1", 0.8), (0, "E5", 0.6), (2, "C#5", 0.5), (3, "A4", 0.4)],
]
MUSIC = (music_box([(4 * i + b, n, g) for i in range(8) for b, n, g in BAR[i % 4]], bpm=112, length=24), -15)
