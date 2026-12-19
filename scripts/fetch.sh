#!/bin/sh
# Download FIDE's standard rating list (zip, about 14 MB; 80 MB of fixed-width text) into raw/ (not committed).
set -e
cd "$(dirname "$0")/.."
mkdir -p raw
ua="datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
curl -fsSL -A "$ua" https://ratings.fide.com/download/standard_rating_list.zip -o raw/list.zip
unzip -o -q raw/list.zip -d raw && rm raw/list.zip
# Country names come from DataHub's country-codes dataset (IOC codes, which FIDE mostly uses)
curl -fsSL -A "$ua" https://raw.githubusercontent.com/datasets/country-codes/main/data/country-codes.csv -o archive/country-codes.csv
head -1 raw/standard_rating_list.txt | grep -q '^ID Number' || { echo "unexpected file" >&2; exit 1; }
