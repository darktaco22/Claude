"""Which drawing of Episode 1's duels each film frame shows. In-betweens that fail the fight review are replaced by their clean neighbour (a hold of one more frame).
Shared by battle.py / long.py and the reviews (../memetrix3/fights/imagine_war.py, imagine_moon.py), so what is reviewed is what is shown."""
LAST = 38
HOLD = {9: 8, 16: 17}
FILM = dict(c5b=38, c7c=43, c9a=46, c16=53)                          # last film frame of each duel
HOLDS = dict(c5b=HOLD, c7c={6: 7, 8: 7, 11: 10, 32: 31, 33: 34}, c9a={}, c16={})


def drawing(n, duel='c5b'):
    return HOLDS[duel].get(n, n)
