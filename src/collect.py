"""Download fights from World Taekwondo's public results site and build data/fights.csv.

Several thousand pages: about an hour. Not needed to rerun the analysis, the file is in the repository.
Names are used only to compute ratings and are not written to the file.
"""
import csv
import html
import json
import re
import time
import urllib.request
from pathlib import Path

import ratings

ROOT = Path(__file__).parents[1]
CACHE = ROOT / "cache"
SITE = "https://results.worldtaekwondo.org/competitions/"
COLUMNS = ["event", "date", "group", "category", "phase", "result",
           "a1", "b1", "w1", "a2", "b2", "w2", "a3", "b3", "w3", "rating_gap", "known"]


def page(address):
    for attempt in range(5):
        try:
            request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=60) as answer:
                return answer.read().decode()
        except OSError:
            time.sleep(3 + 4 * attempt)
    raise RuntimeError(f"no answer from {address}")


def text(cell):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cell))).strip()


def fights(source):
    """Fights listed on an event page. Phase and category are printed only when they change."""
    out, phase, category = [], "", ""
    for link, row in re.findall(r"<tr onclick=\"location.href='([^']+)'\"(.*?)</tr>", source, re.S):
        cells = [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) < 9:
            continue
        phase, category = cells[0] or phase, cells[1] or category
        score = [int(n) for n in re.findall(r"\d+", cells[4])]
        if len(score) == 2 and cells[3] and cells[6]:
            out.append({"id": link.split("/")[-1], "phase": phase, "category": category,
                        "a": (cells[3], cells[2]), "b": (cells[6], cells[7]), "score": score, "result": cells[5],
                        "a_won": 'class="winner"' in row.split('class="score"')[0]})
    return out


def rounds(source):
    """(points a, points b, winner) for each round; winner is 1 for a, 2 for b, 0 if none is shown."""
    found = re.findall(r'<tr class="match-detail-round-score">\s*<td class="([^"]*)">(\d+)</td>\s*<td class="round-label">'
                       r'[^<]*</td>\s*<td class="([^"]*)">(\d+)</td>', source)
    return [(int(a), int(b), 1 if "round-winner" in x else 2 if "round-winner" in y else 0) for x, a, y, b in found]


def cached_rounds(event, fight_id, store):
    if fight_id not in store:
        store[fight_id] = rounds(page(f"{SITE}{event}/results/{fight_id}"))
        time.sleep(0.3)
    return store[fight_id]


def main():
    CACHE.mkdir(exist_ok=True)
    path = CACHE / "rounds.json"
    store = json.loads(path.read_text()) if path.exists() else {}
    book, rows, seen = ratings.Book(), [], {}
    for event in csv.DictReader((ROOT / "data" / "events.csv").open()):
        saved = CACHE / (event["event"] + ".html")
        if not saved.exists():
            saved.write_text(page(SITE + event["event"] + "/results"))
        listed = fights(saved.read_text())
        if event["remove"]:                 # this event page also shows the fights of another event
            other = CACHE / (event["remove"] + ".html")
            if not other.exists():
                other.write_text(page(SITE + event["remove"] + "/results"))
            extra = {(f["a"], f["b"], f["phase"]) for f in fights(other.read_text())}
            listed = [f for f in listed if (f["a"], f["b"], f["phase"]) not in extra]
        for f in sorted(listed, key=lambda f: ratings.ORDER.get(f["phase"], 6)):
            gap, known = book.gap(f["a"], f["b"]) if event["group"] == "senior" else (0.0, 0)
            if event["group"] == "senior" and f["result"] in ratings.DECIDED:
                book.add(f["a"], f["b"], f["a_won"])
            if event["format"] != "rounds" or f["result"] == "WDR":
                continue
            played = cached_rounds(event["event"], f["id"], store) + [("", "", "")] * 3
            rows.append([event["event"], event["date"], event["group"], f["category"], f["phase"], f["result"],
                         *played[0], *played[1], *played[2], round(gap, 1), known])
        path.write_text(json.dumps(store))
        print(event["event"], len(listed), flush=True)
    with (ROOT / "data" / "fights.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([COLUMNS] + rows)


if __name__ == "__main__":
    main()
