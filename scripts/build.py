"""Build data/*.csv from FIDE's standard rating list in raw/ (run scripts/fetch.sh first).

Publishes aggregates by federation and the top 100 players (open and women), not the full list:
it holds the birth years of hundreds of thousands of players, many of them children.
data/federations-history.csv keeps one block per monthly list, so the series grows with each refresh.
"""
import csv, os, re
from collections import defaultdict

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, D = os.path.join(ROOT, "raw", "standard_rating_list.txt"), os.path.join(ROOT, "data")
MONTHS = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}

with open(RAW, encoding="latin-1") as f:
    header = f.readline().rstrip("\n")
    lines = f.read().splitlines()
m = re.search(r"\b([A-Z]{3})(\d{2})\b", header)
assert m and m[1] in MONTHS, header
rating_col = m[0]
month = f"20{m[2]}-{MONTHS[m[1]]:02d}"
names = ["ID Number", "Name", "Fed", "Sex", "Tit", "WTit", "OTit", "FOA", rating_col, "Gms", "K", "B-day", "Flag"]
starts = [header.index(n) for n in names]
assert starts == sorted(starts), starts
bounds = list(zip(starts, starts[1:] + [None]))


def parse(line):
    return {n: line[a:b].strip() if b else line[a:].strip() for n, (a, b) in zip(names, bounds)}


players = [parse(l) for l in lines if l.strip()]

# Federation names: IOC codes from DataHub's country-codes, plus FIDE codes that are not IOC codes
NAMES = {"ENG": "England", "SCO": "Scotland", "WLS": "Wales", "JCI": "Jersey", "GCI": "Guernsey", "IOM": "Isle of Man", "FAI": "Faroe Islands",
         "SGP": "Singapore", "MNE": "Montenegro", "LBN": "Lebanon", "KOS": "Kosovo", "SSD": "South Sudan", "MNC": "Monaco", "CUR": "Curaçao",
         "NCL": "New Caledonia", "FID": "FIDE (no national federation)", "NON": "No federation",
         # clearer than CLDR's short forms
         "USA": "United States", "BIH": "Bosnia and Herzegovina", "COD": "DR Congo", "CGO": "Congo", "CIV": "Côte d'Ivoire"}
with open(os.path.join(ROOT, "archive", "country-codes.csv"), newline="", encoding="utf-8") as f:
    for c in csv.DictReader(f):
        if c["IOC"] and c["IOC"] not in NAMES:
            NAMES[c["IOC"]] = c["CLDR display name"]
assert len(players) > 400000, len(players)

fed = defaultdict(lambda: {"players": 0, "active": 0, "women": 0, "gm": 0, "im": 0, "wgm": 0, "gm_active": 0, "ratings": [], "top": 0})
for p in players:
    r = int(p[rating_col])
    active = "i" not in p["Flag"]
    s = fed[p["Fed"]]
    s["players"] += 1
    s["active"] += active
    s["women"] += p["Sex"] == "F"
    s["gm"] += p["Tit"] == "GM"
    s["im"] += p["Tit"] == "IM"
    s["wgm"] += p["Tit"] == "WGM" or p["WTit"] == "WGM"
    if active:
        s["gm_active"] += p["Tit"] == "GM"
        s["ratings"].append(r)
        s["top"] = max(s["top"], r)

cols = ["month", "federation", "federation_name", "players", "active_players", "women", "grandmasters", "active_grandmasters", "international_masters", "woman_grandmasters", "mean_rating_active", "top_rating"]
rows = []
for code, s in sorted(fed.items(), key=lambda kv: -kv[1]["players"]):
    mean = round(sum(s["ratings"]) / len(s["ratings"])) if s["ratings"] else ""
    rows.append([month, code, NAMES.get(code, ""), s["players"], s["active"], s["women"], s["gm"], s["gm_active"], s["im"], s["wgm"], mean, s["top"]])
with open(os.path.join(D, "federations.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cols)
    w.writerows(rows)

hist_path = os.path.join(D, "federations-history.csv")
history = []
if os.path.exists(hist_path):
    with open(hist_path, newline="") as f:
        history = [r for r in csv.reader(f)][1:]
history = [r for r in history if r[0] != month] + [[str(c) for c in r] for r in rows]
history.sort(key=lambda r: (r[0], -int(r[3]), r[1]))
with open(hist_path, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cols)
    w.writerows(history)

active = [p for p in players if "i" not in p["Flag"]]
for name, pool in [("top-100-open", active), ("top-100-women", [p for p in active if p["Sex"] == "F"])]:
    top = sorted(pool, key=lambda p: (-int(p[rating_col]), p["Name"]))[:100]
    with open(os.path.join(D, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["month", "rank", "fide_id", "name", "federation", "title", "rating", "games"])
        for i, p in enumerate(top, 1):
            w.writerow([month, i, p["ID Number"], p["Name"], p["Fed"], p["Tit"] or p["WTit"], p[rating_col], p["Gms"]])
print(len(players), "players,", len(active), "active; list", month)
