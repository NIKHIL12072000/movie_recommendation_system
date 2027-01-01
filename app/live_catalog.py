"""Live film and television discovery from Wikidata via SPARQL."""
from collections import OrderedDict
from datetime import date
import os
import re
import time
import httpx

# Wikidata genre identifiers. These describe genres, not individual titles.
GENRE_IDS = {
    "Action": ("Q188473", "Q343782"),
    "Adventure": ("Q319221", "Q56064758"),
    "Comedy": ("Q157443", "Q9335576"),
    "Crime": ("Q959790", "Q9335577"),
    "Drama": ("Q130232", "Q1366112"),
    "Fantasy": ("Q157394", "Q98526245"),
    "Horror": ("Q200092", "Q20220309"),
    "Mystery": ("Q1200678", "Q101898470"),
    "Sci-Fi": ("Q471839", "Q140472311"),
    "Thriller": ("Q2484376", "Q67175872"),
    "Animation": ("Q202866", "Q117467246"),
    "Family": ("Q1361932", "Q178840"),
    "Romance": ("Q1054574", "Q84270297"),
    "History": ("Q17013749",),
}
_cache = OrderedDict()
TTL = 300

def build_query(intent):
    genres = intent["genres"] or list(GENRE_IDS)
    ids = [qid for genre in genres for qid in GENRE_IDS.get(genre, ())]
    kinds = {"Movie": ("Q11424",), "TV series": ("Q5398426",)}.get(
        intent["type"], ("Q11424", "Q5398426"))
    values = " ".join("wd:" + qid for qid in ids)
    kind_values = " ".join("wd:" + qid for qid in kinds)
    min_year = intent.get("min_year")
    lower = f'FILTER(?date >= "{int(min_year):04d}-01-01T00:00:00Z"^^xsd:dateTime)' if min_year else ""
    upper = date.today().isoformat()
    return f"""
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT ?item ?kind ?genre ?label ?description ?date ?imdb WHERE {{
  {{ SELECT DISTINCT ?item ?kind ?genre ?date WHERE {{
    VALUES ?kind {{ {kind_values} }}
    VALUES ?genre {{ {values} }}
    ?item wdt:P136 ?genre; wdt:P31 ?kind.
    {{ ?item wdt:P577 ?date }} UNION {{ ?item wdt:P580 ?date. FILTER(?kind = wd:Q5398426) }}
    FILTER(?date <= "{upper}T23:59:59Z"^^xsd:dateTime)
    {lower}
  }} LIMIT 100 }}
  ?item rdfs:label ?label.
  FILTER(LANG(?label) = "en")
  OPTIONAL {{ ?item schema:description ?description. FILTER(LANG(?description) = "en") }}
  OPTIONAL {{ ?item wdt:P345 ?imdb }}
}}
"""

def parse_rows(rows):
    genre_names = {qid: name for name, qids in GENRE_IDS.items() for qid in qids}
    found = {}
    for row in rows:
        def value(key):
            return row.get(key, {}).get("value", "")
        qid = value("item").rsplit("/", 1)[-1]
        label, published = value("label"), value("date")
        if not re.fullmatch(r"Q\d+", qid) or not label or not re.match(r"\d{4}", published):
            continue
        year = int(published[:4])
        kind = value("kind").rsplit("/", 1)[-1]
        imdb = value("imdb")
        if not re.fullmatch(r"tt\d+", imdb):
            imdb = ""
        if qid not in found:
            found[qid] = {
                "id": qid, "title": label, "year": year,
                "type": "Movie" if kind == "Q11424" else "TV series",
                "genres": [], "description": value("description") or label,
                "imdb_id": imdb, "source_url": "https://www.wikidata.org/wiki/" + qid,
            }
        item = found[qid]
        item["year"] = min(item["year"], year)
        genre = genre_names.get(value("genre").rsplit("/", 1)[-1])
        if genre and genre not in item["genres"]:
            item["genres"].append(genre)
    return list(found.values())

async def fetch_catalog(intent):
    query = build_query(intent)
    key = query
    now = time.monotonic()
    entry = _cache.get(key)
    if entry and now - entry[0] < TTL:
        _cache.move_to_end(key)
        return entry[1]
    endpoints = [os.getenv("WIKIDATA_QUERY_URL", "https://wikidata.demo.openlinksw.com/sparql"),
                 "https://qlever.dev/api/wikidata",
                 "https://query.wikidata.org/sparql"]
    headers = {"Accept": "application/sparql-results+json",
               "User-Agent": "CineSignal/1.0 (educational movie discovery)"}
    async with httpx.AsyncClient(timeout=25, follow_redirects=True, headers=headers) as client:
        for endpoint in dict.fromkeys(endpoints):
            try:
                response = await client.get(endpoint, params={"query": query, "format": "json"})
                response.raise_for_status()
                rows = response.json()["results"]["bindings"]
                items = parse_rows(rows)
                if items:
                    # Retrieve other known genres too, so exclusions and ranking
                    # use the title's metadata beyond the discovery genre.
                    titles = " ".join("wd:" + item["id"] for item in items)
                    genres = " ".join("wd:" + qid for ids in GENRE_IDS.values() for qid in ids)
                    detail_query = f"""
                    PREFIX wd: <http://www.wikidata.org/entity/>
                    PREFIX wdt: <http://www.wikidata.org/prop/direct/>
                    SELECT DISTINCT ?item ?genre WHERE {{
                      VALUES ?item {{ {titles} }}
                      VALUES ?genre {{ {genres} }}
                      ?item wdt:P136 ?genre.
                    }}
                    """
                    details = await client.get(endpoint, params={"query": detail_query, "format": "json"})
                    details.raise_for_status()
                    names = {qid: name for name, ids in GENRE_IDS.items() for qid in ids}
                    by_id = {item["id"]: item for item in items}
                    for row in details.json()["results"]["bindings"]:
                        qid = row["item"]["value"].rsplit("/", 1)[-1]
                        genre = names.get(row["genre"]["value"].rsplit("/", 1)[-1])
                        if qid in by_id and genre and genre not in by_id[qid]["genres"]:
                            by_id[qid]["genres"].append(genre)
                _cache[key] = (time.monotonic(), items)
                _cache.move_to_end(key)
                while len(_cache) > 128:
                    _cache.popitem(last=False)
                return items
            except (httpx.HTTPError, ValueError, KeyError, TypeError):
                continue
    raise RuntimeError("Live Wikidata search is unavailable. Please try again shortly.")
