"""Rebuild every number and the figure: python src/run.py"""
import json
import random
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import model as m

OUT = Path(__file__).parents[1] / "results"
SPLIT = "2025-01-01"                        # fitted on earlier fights, tested on later ones
BINS = [("0", 0, 0), ("1-2", 1, 2), ("3-5", 3, 5), ("6-11", 6, 11), ("12 or more", 12, 12)]


def share(values):
    values = list(values)
    low, high = m.interval(sum(values), len(values))
    return {"share": round(mean(values), 3), "low": round(low, 3), "high": round(high, 3), "fights": len(values)}


def by_margin(fights):
    out = {}
    for name, lo, hi in BINS:
        x = [f for f in fights if lo <= f["margin"] <= hi]
        out[name] = {"wins_fight": share(f["won"] for f in x), "wins_round_two": share(f["won_second"] for f in x)}
    return out


def fit(fights, target, features):
    beta, error = m.logistic([[f[k] for k in features] for f in fights], [f[target] for f in fights])
    return {k: [round(b, 4), round(e, 4)] for k, b, e in zip(["constant", *features], beta, error)}


def gain_over(flat, price, fights):
    """Log loss saved per fight by the margin price, with a 95% bootstrap interval."""
    gain = [m.log_loss(flat, f["won"]) - m.log_loss(p, f["won"]) for p, f in zip(price, fights)]
    rng = random.Random(1)
    draws = sorted(mean(rng.choices(gain, k=len(gain))) for _ in range(2000))
    return [round(mean(gain), 4), round(draws[50], 4), round(draws[1949], 4)]


def forecast(fights):
    """Out of sample: one price for every 1-0, against a price that depends on the margin of round one."""
    past = [f for f in fights if f["date"] < SPLIT]
    flat = mean(f["won"] for f in past)
    beta, _ = m.logistic([[f["margin"]] for f in past], [f["won"] for f in past])
    out = {"fitted_on": len(past), "flat_price": round(flat, 3), "beta": [round(b, 4) for b in beta],
           "price": {str(k): round(m.predict(beta, [k]), 3) for k in (0, 1, 3, 6, 9, 12)}}
    for name, years in (("later", ("2025", "2026")), ("2025", ("2025",)), ("2026", ("2026",))):
        later = [f for f in fights if f["date"][:4] in years]
        price = [m.predict(beta, [f["margin"]]) for f in later]
        groups = [[(p, f["won"]) for p, f in zip(price, later) if lo <= f["margin"] <= hi] for _, lo, hi in BINS]
        out[name] = {"fights": len(later), "gain": gain_over(flat, price, later),
                     "calibration": [[round(mean(p for p, _ in g), 3), round(mean(y for _, y in g), 3), len(g)]
                                     for g in groups],
                     "refit": fit(later, "won", ["margin"])}
    return out


def deciders(fights):
    """Third rounds: does the leader on total points win, or the winner of the round just played?"""
    third = [dict(f, lead=f["margins"][0] + f["margins"][1]) for f in fights if f["rounds"] == 3]
    lead = [(f["margins"][0] + f["margins"][1], f["won"]) for f in third]
    return {"won_by_round_two_winner": share(not f["won"] for f in third),
            "won_by_leader_on_points": share((d > 0) == w for d, w in lead if d),
            "won_by_leader_of_6_or_more": share((d > 0) == w for d, w in lead if abs(d) >= 6),
            "model": fit(third, "won", ["lead"])}


def fewer_points(fights):
    lower = [(sum(f["margins"]) < 0) == f["won"] and sum(f["margins"]) != 0 for f in fights]
    return {"all_fights": share(lower), "three_rounds": share(x for x, f in zip(lower, fights) if f["rounds"] == 3)}


def figure(senior, forecasts):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    rows = by_margin(senior)
    for key, color, label in (("wins_fight", "#1f4e79", "wins the fight"), ("wins_round_two", "#c0504d", "wins round two")):
        y = [100 * rows[n][key]["share"] for n, _, _ in BINS]
        err = [[v - 100 * rows[n][key]["low"] for v, (n, _, _) in zip(y, BINS)],
               [100 * rows[n][key]["high"] - v for v, (n, _, _) in zip(y, BINS)]]
        a.errorbar(range(len(BINS)), y, yerr=err, color=color, marker="o", capsize=3, lw=1.6)
        a.text(len(BINS) - 0.88, y[-1], label, color=color, fontsize=9, va="center")
    a.axhline(50, color="grey", lw=0.8, ls=":")
    a.set_xticks(range(len(BINS)), [n for n, _, _ in BINS])
    a.set_xlim(-0.3, len(BINS) + 0.25)
    a.set_xlabel("points ahead at the end of round one")
    a.set_title("Winner of round one, % of senior fights", loc="left", fontsize=11)
    b.plot([65, 100], [65, 100], color="grey", lw=0.8, ls=":")
    for year, color, spot in (("2025", "#1f4e79", (90, 94)), ("2026", "#c0504d", (93, 84.5))):
        points = forecasts[year]["calibration"]
        b.plot([100 * p for p, _, _ in points], [100 * y for _, y, _ in points], color=color, marker="o", lw=1.6)
        b.text(*spot, year, color=color, fontsize=10)
    b.set_xlim(65, 100)
    b.set_ylim(65, 100)
    b.set_xlabel("price from the 2022-2024 fit, %")
    b.set_title("Fights then won, %, by margin of round one", loc="left", fontsize=11)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "figure.png", dpi=150)


def main():
    OUT.mkdir(exist_ok=True)
    fights = m.load()
    senior = [f for f in fights if f["group"] == "senior"]
    youth = [f for f in fights if f["group"] == "youth"]
    known = [dict(f, gap=f["gap"] / 100) for f in senior if f["known"] >= 5]
    level = [f for f in senior if f["raw_margin"] == 0]
    summary = {
        "fights": {"senior": len(senior), "youth": len(youth)},
        "winner_of_round_one": share(f["won"] for f in senior),
        "senior": by_margin(senior), "youth": by_margin(youth),
        "level_round_one": {"senior": share(f["won_second"] for f in level),
                            "youth": share(f["won_second"] for f in youth if f["raw_margin"] == 0)},
        "margin_effect": {name: fit([f for f in senior if kind in f["event"] and first <= f["date"][:4] <= last],
                                    "won", ["margin"])
                          for name, kind, first, last in (
                              ("Grand Prix 2022-2023", "prix", "2022", "2023"), ("Grand Prix 2026", "prix", "2026", "2026"),
                              ("World Championships 2022-2023", "championships", "2022", "2023"),
                              ("World Championships 2025", "championships", "2025", "2025"))},
        "round_two_model": fit(senior, "won_second", ["margin"]),
        "forecast": forecast(senior),
        "with_rating": {"fights": len(known), "margin_only": fit(known, "won", ["margin"]),
                        "margin_and_rating": fit(known, "won", ["margin", "gap"])},
        "third_round": deciders(senior), "won_with_fewer_points": fewer_points(senior)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    figure(senior, summary["forecast"])
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
