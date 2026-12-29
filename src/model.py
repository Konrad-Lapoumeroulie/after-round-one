"""Fights seen from the winner of round one, and a small logistic regression."""
import csv
from math import exp, log, sqrt
from pathlib import Path

DATA = Path(__file__).parents[1] / "data" / "fights.csv"
CAP = 12                                    # a 12-point lead ends the round


def load(path=DATA):
    """Fights settled on points, turned so that the winner of round one is always the reference."""
    out = []
    for r in csv.DictReader(Path(path).open()):
        if r["result"] != "PTF":
            continue
        played = [(int(r[f"a{i}"]), int(r[f"b{i}"]), int(r[f"w{i}"])) for i in (1, 2, 3) if r[f"w{i}"] not in ("", "0")]
        wins = [w for _, _, w in played]
        if len(wins) < 2 or max(wins.count(1), wins.count(2)) != 2 or (len(wins) == 3 and wins[0] == wins[1]):
            continue                        # incomplete record
        first = wins[0]
        side = 1 if first == 1 else -1
        margins = [side * (a - b) for a, b, _ in played]
        out.append({"event": r["event"], "date": r["date"], "group": r["group"],
                    "margin": min(max(margins[0], 0), CAP), "raw_margin": margins[0], "margins": margins,
                    "won_second": wins[1] == first, "won": wins.count(first) == 2, "rounds": len(wins),
                    "gap": side * float(r["rating_gap"]), "known": int(r["known"])})
    return out


def sigmoid(x):
    return 1 / (1 + exp(-x))


def solve(a, b):
    """Gaussian elimination, enough for a few unknowns."""
    m = [row[:] + [v] for row, v in zip(a, b)]
    n = len(m)
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        for k in range(n):
            if k != i:
                f = m[k][i] / m[i][i]
                m[k] = [x - f * y for x, y in zip(m[k], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def logistic(xs, ys):
    """Coefficients (constant first) and their standard errors."""
    xs = [[1.0, *x] for x in xs]
    k = len(xs[0])
    beta = [0.0] * k
    for _ in range(50):
        ps = [sigmoid(sum(b * v for b, v in zip(beta, x))) for x in xs]
        slope = [sum((y - p) * x[i] for x, y, p in zip(xs, ys, ps)) for i in range(k)]
        curve = [[sum(p * (1 - p) * x[i] * x[j] for x, p in zip(xs, ps)) for j in range(k)] for i in range(k)]
        step = solve(curve, slope)
        beta = [b + s for b, s in zip(beta, step)]
        if max(map(abs, step)) < 1e-10:
            break
    errors = [sqrt(solve(curve, [float(i == j) for j in range(k)])[i]) for i in range(k)]
    return beta, errors


def predict(beta, x):
    return sigmoid(beta[0] + sum(b * v for b, v in zip(beta[1:], x)))


def interval(wins, n, z=1.96):
    """Wilson 95% interval for a share."""
    p = wins / n
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def log_loss(p, y):
    return -log(p if y else 1 - p)
