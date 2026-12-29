# Decisions

**Which events.** Senior World Championships, Grand Prix and Olympic Games. Earlier events (2013-2021, old format) are used only to compute ratings.
Three youth events (juniors 2024, cadets and under-21 2025) are a separate check, not mixed with the senior results.

**Rome 2022.** Its page on the site also lists fights of the 2022 World Championships. Fights with the same two names and the same phase as in the World
Championships are removed, otherwise they would count twice.

**Which fights.** Only fights decided on points, with a winner for each round and a possible sequence (two rounds won, no third round after 2-0).

**Point of view.** Every fight is seen from the winner of round one. A round lost on penalties despite more points counts as a margin of 0 (6 senior fights).

**Margin capped at 12.** Chosen because 12 points ahead ended a round when the format started. Kept at 12 in 2026 to test the same formula.

**One variable.** A logistic curve on the margin. More variables would fit better but would be harder to explain and to trust on 2,681 fights.

**Split.** Fitted before 2025, tested after. The split was written before computing any result by year. The separate view of 2025 and 2026, and the comparison between
Grand Prix events, came after seeing the result.

**Ratings.** Elo, 40 points per fight, updated after each fight. Only fights where both athletes have at least five earlier results are used in that check.

**Tie-break rounds.** The winner of a level round is chosen by the quality of the points (spinning kicks first), then by the judges. It is not a coin flip, which may explain
why those winners take round two 57% of the time rather than 50%.

**An idea that failed.** I expected the new format to make favourites lose more often. With the same ratings, the favourite wins 67.9% of fights before 2022 and 65.7% after:
too close to conclude. This check used all fights since 2013 and athletes with at least eight earlier results; it is not part of `run.py`.

**Names.** Not published here: some athletes are minors and the analysis does not need them.
