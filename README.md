Which countries have the most chess players, and who are the best? This dataset counts the players on FIDE's monthly standard rating list for every national chess federation (rated and active players, women, grandmasters and other titled players, average and top rating) and lists the top 100 active players, open and women.

## What stands out

- **India has the most rated players.** About 59,000 Indian players are on FIDE's list, ahead of Russia (44,000), Spain, France and Germany (about 37,000 to 41,000 each). India also has the most active players, about 20,000.
- **Russia still has the most grandmasters, but not the most active ones.** It has 183 on the list, ahead of the US (115), Germany (103) and India (98); counting only active players, India and Germany (74 each) edge Russia and the US (73).
- **Women are 1 player in 9.** About 64,000 of the 577,000 rated players are women.
- **Carlsen is still number one.** Magnus Carlsen leads the December 2026 list at 2804, ahead of Fabiano Caruana and Hikaru Nakamura (2792 each); Chinese players hold the top three places among women, led by Hou Yifan (2596).

## Data

- `data/federations.csv`: one row per federation for the latest list.
- `data/federations-history.csv`: the same figures for every list since December 2026; each monthly refresh adds a block.
- `data/top-100-open.csv` and `data/top-100-women.csv`: the top 100 active players, with FIDE ID, name, federation, title, rating and games played that month.

## Method and caveats

FIDE's list includes everyone who has ever earned a standard rating, so "players" counts many who no longer play; FIDE marks a player inactive after a year without rated games, and the active count, average rating and top rating use active players only, as FIDE's own top lists do. Players are counted under the federation FIDE lists them for; since 2022 players who moved their registration from the Russian or Belarusian federation to FIDE are counted under `FID`; most Russian players remain under Russia. Titles are counted from FIDE's title field; a player who holds both a Woman Grandmaster and a Grandmaster title counts as a grandmaster and, if FIDE records it, a Woman Grandmaster. Federation names come from DataHub's country codes dataset (FIDE mostly uses IOC codes) with a few chess-only federations added. In the top 100 lists, players on equal ratings are ordered by name, so the order within a tie can differ from FIDE's. The full list is not republished here: it holds the birth years of hundreds of thousands of players, many of them children.

## Source and licence

FIDE (International Chess Federation), [standard rating list](https://ratings.fide.com/download_lists.phtml), December 2026 list, retrieved 19 December 2026. FIDE's site says "All Rights Reserved. No part of this site may be reproduced ... without the written permission of FIDE." This dataset republishes only aggregates of the list and the top 100 ratings, which are facts rather than creative work; credit FIDE.

## Upkeep

Living, updated monthly. A GitHub Action (`.github/workflows/update.yml`) downloads the new list on the 3rd of each month (`scripts/fetch.sh`), rebuilds the CSVs (`scripts/build.py`), adds the month to the history file and commits them when they change, after a data check. The figures quoted above are for the December 2026 list.
