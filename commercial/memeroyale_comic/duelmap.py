"""Which drawing of Episode 1's duel c5b each film frame shows. In-betweens that fail the fight review are replaced by their clean neighbour (a hold of one more frame).
Shared by battle.py and the review (../memetrix3/fights/imagine_war.py), so what is reviewed is what is shown."""
LAST = 38
HOLD = {9: 8, 16: 17}


def drawing(n):
    return HOLD.get(n, n)
