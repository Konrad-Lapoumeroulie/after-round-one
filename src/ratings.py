"""Elo ratings computed only from earlier fights."""
from collections import Counter, defaultdict

ORDER = {"F": 9, "BMC": 8, "BRZ": 8, "SF": 7, "QF": 5, "R16": 4, "R32": 3, "R64": 2, "R128": 1}
DECIDED = {"PTF", "PTG", "GDP", "SUP", "SDP"}       # fights settled by points, not by injury or disqualification
K = 40


def expected(gap):
    return 1 / (1 + 10 ** (-gap / 400))


class Book:
    def __init__(self):
        self.rating, self.fights = defaultdict(float), Counter()

    def gap(self, a, b):
        """Rating of a minus rating of b, and the number of earlier fights of the less known of the two."""
        return self.rating[a] - self.rating[b], min(self.fights[a], self.fights[b])

    def add(self, a, b, a_won):
        change = K * (a_won - expected(self.rating[a] - self.rating[b]))
        self.rating[a] += change
        self.rating[b] -= change
        self.fights[a] += 1
        self.fights[b] += 1
