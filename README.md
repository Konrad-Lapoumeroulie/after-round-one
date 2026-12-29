# One round up: how much is it worth?

Since June 2022 a taekwondo fight is won by taking two rounds out of three, and the score goes back to zero after each round. A round won
by a tie-break and a round won by 12 points both show as 1-0. **Should they be priced the same?**

4,292 senior fights from 15 World Championships, Grand Prix and Olympic events, June 2022 to November 2026.

## Answer: no, and the difference is the margin, not momentum

- **The score resets, the information does not.** The winner of round one wins the fight **84.7%** of the time. After a round level on points
  and settled by a tie-break it is **75.7%**, about what two coin flips would give (75%). After a round won by 12 points or more it is **94.3%**.
- **No sign of momentum.** At one round each, the fighter who has just won round two wins the third **51.1%** of the time (48.3% to 53.8%).
  The fighter with more points over the first two rounds wins it 56.8% of the time (53.9% to 59.6%).
- **A price fitted on 2022-2024 held in 2025, not in 2026.** It matched the 2025 World Championships closely. At the 2026 Grand Prix it was too
  confident about leads of 12 or more: it said 96%, and 88% won (58 of 66).

![What a round is worth, and how the price held up](results/figure.png)

## 1. What a round is worth

| Points ahead after round one | Fights | Wins round two | Wins the fight | Fair decimal odds |
|---|---|---|---|---|
| 0 (tie-break) | 358 | 57% (52 to 62) | 76% (71 to 80) | 1.32 |
| 1-2 | 1,232 | 62% (59 to 64) | 80% (77 to 82) | 1.26 |
| 3-5 | 1,245 | 69% (66 to 71) | 84% (82 to 86) | 1.19 |
| 6-11 | 1,088 | 79% (76 to 81) | 91% (89 to 93) | 1.10 |
| 12 or more | 369 | 90% (86 to 92) | 94% (91 to 96) | 1.06 |

95% intervals in brackets. Fair odds are 1 divided by the share of fights won, before any bookmaker margin. In 1,898 youth fights the
same pattern appears, from 65% to 94%.

**Is the margin only a sign of who was better on paper?** Partly. In 1,817 fights where both had at least five earlier results, adding a
rating based on those results lowers the effect of a point by 20%, and the effect remains (0.096 per point, standard error 0.023).

**A side effect of the format:** 5.6% of fights, and 18% of those that go to a third round, are won by the fighter who scored fewer points in total.

## 2. Does the price hold later?

The formula uses one number, the margin of round one, and was fitted on 2,681 fights from 2022 to 2024. The benchmark is a single price, 84.9%, for every 1-0.

| Tested on | Fights | Error saved per fight (log loss) | 95% interval |
|---|---|---|---|
| 2025 | 799 | 0.016 | 0.004 to 0.029 |
| 2026 | 812 | -0.001 | -0.018 to 0.015 |
| Both years | 1,611 | 0.008 | -0.003 to 0.018 |

Over both years the gain is not proven. Two things changed at once, and these data cannot fully separate them:

- **The rules.** One-sided rounds stop at 12 points ahead until 2025 and at 15 in the 2026 scores, and a turning kick to the head went from
  5 to 6 points ([rule changes](https://www.taekwondobond.nl/wp-content/uploads/WT-Competition-Rules-and-Interpretations-Kyorugi-changes-made-as-of-January-1-2026.pdf)). The same margin may simply mean less.
- **The field.** The 2025 test is one World Championships, open to every country. The 2026 test is four Grand Prix, reserved for top-ranked fighters.

Comparing like with like, Grand Prix with Grand Prix, the effect of one point on the fight goes from 0.150 (2022-2023, standard error 0.030) to
0.085 (2026, 0.027). That points to the rules, but a gap this size would appear by chance about one time in nine. I would refit before using the formula again.

## Limits

- **No betting prices.** This shows what 1-0 is worth, not that anyone misprices it.
- **Margin, not cause.** A wide first round may also reveal an injury or a bad match-up. The data cannot tell them apart.
- **425 of the 4,717 fights decided on points are missing:** 303 have no round scores on the site, mostly Rome and Riyadh 2022, and 122 have an incomplete record.
- **Fights stopped by injury or disqualification** are left out, which slightly favours complete fights.
- **2024 is one event**, the Olympic Games, with 143 fights.

[Kim, Choi and Oh (2025)](https://doi.org/10.1177/17479541251395639) already study how round wins relate to fight wins in this format. I could only read the title. What I add here is
the size of the margin, the test of momentum in third rounds, and a price tested on later years.

## Data and run

Scores come from [World Taekwondo's public results](https://results.worldtaekwondo.org). `data/fights.csv` holds one line per fight, without names. Choices are explained in [DECISIONS.md](DECISIONS.md).

```
pip install -r requirements.txt
python src/run.py        # rebuilds every number and the figure, a few seconds
python -m pytest -q
python src/collect.py    # optional: downloads the pages again, more than an hour
```
