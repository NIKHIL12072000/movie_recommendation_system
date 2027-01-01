# CineSignal presentation guide

## 1. Prepare your demo

Open the protected preview URL in `.preview-url`, or run the local app using the command in `DEPLOY.md`. The preview username is `cinesignal` and its password is in `.preview-password`. A temporary tunnel can expire. Check it before presenting and keep the local version ready.

Rehearse with typed input first. Test the microphone in Chrome or Edge and allow it when prompted. Browser speech recognition may send audio to the browser vendor's service. If the microphone fails, type the same request and continue.

Have these requests ready

1. `Light action thriller that is recent, not old.`
2. `A funny crime mystery TV series`
3. For the GPT lab, click **Load teaching prompt**.

## 2. Understand the whole system

The website turns speech into text, extracts viewing preferences, fetches movie and TV metadata from Wikidata, and ranks matching titles. Results link to Wikidata and to IMDb when an identifier is available.

```text
Voice or typed request
  → browser speech recognition, if using voice
  → Python / FastAPI
  → Omnix agent extracts preferences
  → MiniLM creates a request embedding
  → compare with catalog embeddings
  → filter and rank
  → recommendation cards with IMDb links
```

The Omnix agent has a local parser fallback. The MiniLM encoder runs locally when its model files are installed. The separate teaching GPT demonstrates language-model mechanics and does not generate the recommendations.

## 3. Suggested 9-minute presentation

| Time | What to show | What to say |
| --- | --- | --- |
| 0:00–0:45 | Home page | “People often know the mood they want without knowing a title. CineSignal turns that description into movie and TV suggestions.” |
| 0:45–2:00 | Microphone or typed request, then Find recommendations | “Speech becomes editable text. The backend extracts preferences such as action, thriller, light tone and a recent release window.” Point to the interpreted tags and results. |
| 2:00–3:00 | Pipeline and API tabs | “FastAPI validates the request and returns JSON. Python calls the configured Omnix agent for intent extraction, then searches the catalog.” Show the request and response fields. |
| 3:00–4:15 | Vectors tab | “An embedding is a list of numbers representing text. We encode the request and descriptions with the same model and compare their directions using cosine similarity.” Point at the dimension grid and similarity bars. |
| 4:15–5:30 | BPE tab, press the right arrow a few times | “BPE starts with bytes and repeatedly merges frequent adjacent pairs. The token IDs change as merges are applied.” Point to encoder tokens below and explain that MiniLM uses its own pretrained tokenizer. |
| 5:30–6:45 | Attention tab, select different tokens | “A transformer mixes information across token positions. In this causal GPT, a token can only attend to itself and earlier tokens.” Show the masked upper triangle and the positional values. |
| 6:45–8:00 | GPT tab, Load teaching prompt, click architecture stages and a prediction | “The model turns tokens into vectors, adds positional information, runs attention and a feed-forward network, then predicts the next token. Choosing a token extends the context.” |
| 8:00–9:00 | Search the second request, return to results | “The same pipeline fetches a new set of candidates from Wikidata. Metadata coverage varies and tone is an estimate. The teaching GPT is separate from the retrieval model.” |

If you have only five minutes, show the voice request, Vectors, one BPE merge, Attention and GPT. Mention FastAPI while showing Pipeline.

## 4. Learn each concept

### Tokenisation

Text is split into pieces and each piece is represented by an integer ID. Pieces can be words, subwords or punctuation. The BPE tab shows a teaching tokenizer and the actual encoder token IDs separately.

Try explaining why a tokenizer might split an uncommon word into several pieces.

### Byte pair encoding (BPE)

Start with byte tokens. Count adjacent pairs in a training corpus, merge the most frequent pair, and repeat. At inference time, apply the learned merges in order. In the lab, use the arrows to move from byte tokens to merged tokens. A merge can include a space.

The lab learns 16 merges on a tiny corpus. The MiniLM encoder uses its own pretrained tokenizer, so its token splits can differ.

### Embeddings

An embedding is a numeric vector. The recommendation encoder produces a 384-dimensional vector for each request and catalog description. The Vectors tab shows the first 48 components of the request vector. Similar meanings can produce nearby vectors.

Token embeddings inside GPT represent individual token IDs. Sentence embeddings used for retrieval represent whole text passages.

### Semantic search

Semantic search compares meaning using embeddings. Cosine similarity compares the direction of two vectors. The website also filters by explicit constraints and adjusts ranking for genre and estimated tone. Similarity scores are not probabilities or IMDb ratings.

Try comparing “fun spy movie” with a description containing “playful espionage adventure.”

### Positional encoding

Attention needs a way to distinguish token order. The teaching GPT adds sinusoidal position vectors to token embeddings. In the Attention tab, select a token to see six components of its positional vector. Other transformers can use different positional methods.

### Self-attention

Each token forms query, key and value vectors. Query–key scores determine how strongly it mixes the values of other allowed tokens. In the heatmap, rows are the tokens doing the attending and columns are the tokens being attended to. Brighter cells have greater weight. Future positions are masked in the causal GPT.

Attention weights show the model's internal mixing, and they are not a complete explanation of a prediction.

### Transformers

A transformer block combines attention with a feed-forward network. Residual connections carry information across sublayers. The teaching implementation also uses normalization. The GPT tab lets you inspect the stages.

### Next-token prediction

The output head produces a score for each vocabulary token. Softmax converts those scores into probabilities. During training, the model learns from the actual next token. During generation, a selected token is appended and the model predicts again.

Click a prediction in the GPT tab. The displayed percentages are model probabilities, not recommendation scores.

### Building your own GPT

`app/lab.py` implements a small causal transformer in NumPy with 32 dimensions and one attention block. It trains its embeddings, attention projections, feed-forward weights and output head on a tiny teaching corpus. It uses next-token cross-entropy and Adam. The lab uses a simple word and punctuation vocabulary for this GPT; the BPE demonstration is separate. Unknown words map to an unknown token.

This model is useful for teaching mechanics. It is too small to be a general-purpose assistant and does not power the movie search.

### Python and FastAPI

Python implements the catalog, interpretation, embedding and ranking logic. FastAPI exposes HTTP endpoints and validates request bodies. The API tab displays a sample request and selected response fields. The main endpoints are `POST /api/recommend` and `POST /api/lab`.

## 5. Practice questions

**Why use embeddings?** They let us compare related descriptions even when the wording differs.

**Is BPE the same as an embedding?** No. BPE produces token IDs; an embedding maps inputs into numeric vectors.

**Why mask future tokens?** A next-token model must predict from the context available so far.

**Is your tiny GPT recommending the titles?** No. MiniLM embeddings and catalog ranking do that. The small GPT demonstrates training and generation.

**Where does the catalog come from?** The app queries Wikidata through a public SPARQL endpoint. IMDb links are included when Wikidata supplies an identifier. Results depend on the available metadata.

**What if Omnix is unavailable?** The backend falls back to a local parser and reports that mode.

## 6. Final rehearsal checklist

- Open the website and sign in.
- Try both the microphone and typed input.
- Verify the model status shows MiniLM rather than the fallback.
- Click every lab tab and rehearse the BPE arrows and GPT prediction buttons.
- Keep the local startup command and a typed example ready.
- Avoid showing API keys, environment files or passwords on screen.
- Practice once with a timer and explain each concept in your own words.
