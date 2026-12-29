import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
import collect
import model as m
import ratings

HEAD = ",".join(collect.COLUMNS)
ROW = "e,2023-01-01,senior,c,F,{},{},10.0,8"


def fights(tmp_path, *lines):
    path = tmp_path / "f.csv"
    path.write_text("\n".join([HEAD, *lines]))
    return m.load(path)


def test_fight_is_seen_from_the_winner_of_round_one(tmp_path):
    f, = fights(tmp_path, ROW.format("PTF", "2,5,2,9,1,1,3,4,2"))
    assert (f["margin"], f["margins"], f["won_second"], f["won"], f["gap"]) == (3, [3, -8, 1], False, True, -10.0)


def test_unfinished_or_impossible_records_are_dropped(tmp_path):
    bad = ["2,5,2,,,,,,", "2,5,2,1,3,1,,,", "2,5,2,1,3,2,5,1,1"]
    assert fights(tmp_path, *[ROW.format("PTF", b) for b in bad], ROW.format("RSC", "5,2,1,5,2,1,,,")) == []


def test_round_lost_on_penalties_counts_as_a_zero_margin(tmp_path):
    f, = fights(tmp_path, ROW.format("PTF", "3,6,1,5,1,1,,,"))
    assert (f["margin"], f["raw_margin"]) == (0, -3)


def test_logistic_recovers_known_coefficients():
    rng = random.Random(3)
    xs = [[rng.uniform(0, 12)] for _ in range(20000)]
    ys = [rng.random() < m.sigmoid(0.2 + 0.15 * x[0]) for x in xs]
    beta, error = m.logistic(xs, ys)
    assert beta[0] == pytest.approx(0.2, abs=4 * error[0])
    assert beta[1] == pytest.approx(0.15, abs=4 * error[1])


def test_wilson_interval_known_value():
    low, high = m.interval(50, 100)
    assert (low, high) == (pytest.approx(0.4038, abs=1e-3), pytest.approx(0.5962, abs=1e-3))


def test_page_parsers():
    row = lambda phase, cat, a, b: (f"<tr onclick=\"location.href='https://x/results/id1'\" class=\"rowlink\"><td>{phase}</td><td>{cat}</td>"
        f"<td><span>KOR</span></td><td class=\"winner\">{a}</td><td class=\"score\"><span>2</span>:<span>1</span></td><td>PTF</td>"
        f"<td class=\"loser\">{b}</td><td><span>FRA</span></td><td>View</td></tr>")
    first, second = collect.fights(row("F", "Men -58kg", "A", "B") + row("", "", "C", "D"))
    assert first["a"] == ("A", "KOR") and first["b"] == ("B", "FRA") and first["a_won"]
    assert (second["phase"], second["category"], second["score"]) == ("F", "Men -58kg", [2, 1])
    source = ('<tr class="match-detail-round-score">\n<td class="">3</td>\n<td class="round-label">R1</td>\n'
              '<td class="round-winner">3</td>')
    assert collect.rounds(source) == [(3, 3, 2)]


def test_ratings_use_only_earlier_fights():
    book = ratings.Book()
    assert book.gap("a", "b") == (0.0, 0)
    book.add("a", "b", True)
    assert book.gap("a", "b") == (40.0, 1)


def test_published_file():
    data = m.load()
    assert len(data) > 5000
    assert all(f["rounds"] in (2, 3) for f in data)
    header = m.DATA.read_text().splitlines()[0]
    assert "name" not in header and "id" not in header.split(",")
