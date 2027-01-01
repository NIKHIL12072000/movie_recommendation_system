# CineSignal

CineSignal turns voice or text requests into movie and TV recommendations. The concept lab explains the retrieval pipeline and a small educational GPT.

## Run locally

In PowerShell from this directory

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/setup_models.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Copy `.env.example` to `.env` and set `OMNIX_API_KEY` for AI preference extraction. The local parser handles requests when the key or service is unavailable. Keep the key on the server.

## Live catalog

Each new combination of requested genres, title type and release year queries Wikidata through the OpenLink public SPARQL endpoint. The app retrieves titles, dates, genres, short descriptions and IMDb IDs where available. Results are cached in memory for five minutes. QLever and the official Wikidata query endpoint are tried if the first endpoint fails. Set `WIKIDATA_QUERY_URL` to use a different compatible SPARQL endpoint.

The recommendation flow uses the fetched metadata to generate MiniLM embeddings, apply filters and rank candidates. Wikidata descriptions are often short and may lack plot details. Tone estimates and semantic matches depend on the available metadata. Results link to Wikidata and, where an identifier exists, IMDb. The source is Wikidata; the app does not query IMDb directly.

## Language preferences

Enter a language name anywhere in a request, such as `Hindi`, `recent Hindi action movies` or `Japanese mystery series`. Multiple names select titles with any of those languages. Phrases such as `without English` exclude titles with English recorded.

The app recognizes language names using ISO language data and queries Wikidata's original language and language of work fields. Results show recorded languages when available. Titles without matching language metadata are excluded when a language is requested. Dub and subtitle availability is outside the scope of these fields.

If both query endpoints are unavailable, the app reports an error. There is no fixed title catalog or local data import in the recommendation flow. Wikidata structured data is available under CC0. See [Wikidata data access](https://www.wikidata.org/wiki/Wikidata:Data_access/en) and [QLever](https://qlever.dev/wikidata).

## Concept lab

- **Pipeline** shows the path from speech and FastAPI through retrieval and ranking.
- **Vectors** displays query vector components and cosine similarity.
- **BPE** steps through merges learned from a small teaching corpus and shows the encoder tokens.
- **Attention** displays causal attention and positional values from the teaching transformer.
- **GPT** lets you inspect transformer stages and append predicted tokens. The small NumPy model is trained on a teaching corpus and is separate from retrieval.
- **API** shows the request and selected response fields.

Browser speech recognition depends on browser support and may send audio to the browser vendor's service. Text input is available as a fallback.

## Deployment

See [DEPLOY.md](DEPLOY.md) for Render and preview setup. The server needs outbound HTTPS access to Wikidata, the query endpoint and Omnix when configured.
