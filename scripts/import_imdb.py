"""Verify the teaching catalog against IMDb's non-commercial data.

Streams the official title basics file without storing the full dataset.
Use only for personal/non-commercial classroom use, subject to IMDb terms.
"""
import csv
import gzip
import io
import json
import sys
from pathlib import Path
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.catalog import SEED

def main():
    aliases = {"Glass Onion: A Knives Out Mystery": "Glass Onion"}
    wanted = {(aliases.get(title, title).casefold(), str(year), "movie" if kind == "Movie" else "tvSeries"): title
              for _, title, year, kind, _, _ in SEED}
    found = {}
    print("Streaming IMDb title.basics.tsv.gz. This can take several minutes.", flush=True)
    with urlopen("https://datasets.imdbws.com/title.basics.tsv.gz", timeout=180) as response:
        with gzip.GzipFile(fileobj=response) as zipped:
            rows = csv.DictReader(io.TextIOWrapper(zipped, encoding="utf-8"), delimiter="\t")
            for row in rows:
                key = (row["primaryTitle"].casefold(), row["startYear"], row["titleType"])
                if key not in wanted:
                    continue
                title = wanted[key]
                found[title + "|" + row["startYear"]] = {
                    "id": row["tconst"], "title": row["primaryTitle"], "year": int(row["startYear"]),
                    "type": "Movie" if row["titleType"] == "movie" else "TV series",
                    "genres": [] if row["genres"] == "\\N" else row["genres"].split(","),
                }
                if len(found) == len(wanted):
                    break
    target = Path("data/local/verified.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(found, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Verified {len(found)} of {len(wanted)} titles. Saved {target}.")

if __name__ == "__main__":
    main()
