# CineSignal

A local teaching website for voice-to-movie recommendations. Speak or type a request, inspect its interpretation, and explore the recommendation pipeline in the interactive concept lab.

See [DEPLOY.md](DEPLOY.md) for the protected preview, local startup, and permanent Render deployment.

## Run locally

Python 3.11 or newer is recommended. In PowerShell, from this directory

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/setup_models.py
.\.venv\Scripts\python.exe scripts/import_imdb.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The model download is about 23 MB. The optional IMDb verification streams a much larger official dataset and may take several minutes. Without it, the site uses its curated teaching catalog and labels the verification status accordingly. Without the encoder files, it uses a clearly labeled concept-hash fallback.

The supplied Omnix key is in the local `.env` file, which is excluded by `.gitignore`. For a fresh checkout, copy `.env.example` to `.env` and set `OMNIX_API_KEY`. The backend calls the configured Omnix agent through the OpenAI-compatible chat completions endpoint. If the service is unavailable, the UI reports that the local parser was used. Keep the key private and rotate it if it has been exposed.

## How it works

1. Browser speech recognition produces an editable transcript. Typed input works in any modern browser.
2. FastAPI accepts the request. Omnix extracts title type, genres, exclusions, release window, and tone. A local parser handles service failures.
3. MiniLM runs locally through ONNX Runtime. It encodes the query and catalog descriptions into normalized 384-dimensional vectors.
4. The backend applies explicit filters and ranks titles using cosine similarity, genre overlap, and a small heuristic tone adjustment.
5. The page displays catalog-backed results with IMDb links and explanations.

The catalog contains 33 curated titles. The verification script checks title metadata against IMDb's official non-commercial dataset and stores the result under `data/local/`. Descriptions are original teaching summaries. The site is intended for private classroom demonstrations. Review [IMDb's usage terms](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX) before sharing or deploying it. Commercial use or broader publication requires appropriate licensing.

## Present the concept lab

- **Pipeline** shows the path from speech and FastAPI through retrieval and ranking.
- **Vectors** displays actual query-vector components and cosine similarities from the encoder.
- **BPE** steps through byte-pair merges learned from a small teaching corpus and displays the encoder's own tokenisation separately.
- **Attention** shows the causal attention matrix and sinusoidal positional values from the educational transformer.
- **GPT** lets you inspect transformer stages, load a teaching prompt, and append predicted tokens. The small, single-block GPT is trained from scratch in NumPy on a tiny corpus. Its predictions are educational and it does not rank the movie catalog.
- **API** shows a sample of the actual FastAPI request and response.

The educational model trains on the first lab request, which can take a few seconds. Its vocabulary is limited to the teaching corpus. Source code lives in `app/lab.py`.

## Privacy and browser support

Microphone support depends on the browser's Web Speech API. Chrome and Edge are good starting points. The browser may send audio to its speech recognition service. The app does not store raw audio. Text submitted for recommendations is sent to Omnix when configured. Use the text field if microphone access is unavailable or you prefer typing.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests cover request interpretation, filtering, vector shape, BPE merges, and causal attention. They run locally without calling Omnix.
