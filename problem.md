# Audio to Movie Recommendation

## 1. Problem statement

Build a website that lets a user describe what they want to watch by speaking naturally. For example, the user might say, “Light action thriller that is recent, not old.” The system should understand the request, check relevant movie or TV information from IMDb through an authorized source, and return a ranked set of recommendations with brief explanations.

The central challenge is turning an informal voice request into useful, verifiable recommendations. Users may describe a mood, genre, release period, or type of entertainment without knowing a title or using exact search terms. The website should bridge the gap between spoken language and structured catalog data.

## 2. Goal and expected outcome

The finished project should demonstrate an end-to-end flow from microphone input to recommendations on a web page. It should also provide a clear example of how language processing and semantic retrieval can work together.

For a successful request, the user should be able to:

- Record or otherwise submit a spoken request.
- See the recognized text and correct it if necessary.
- Receive relevant movie or TV recommendations grounded in catalog information.
- Understand why each result matches and open its IMDb page when an identifier or verified link is available.
- Refine the request in a follow-up, such as “Only TV shows” or “Something even lighter.”

## 3. Intended users and use cases

The primary user is someone deciding what to watch who prefers speaking to typing. Typical requests include:

| Spoken request | Information to interpret |
| --- | --- |
| “Light action thriller that is recent, not old.” | Action and thriller, a lighter tone, preference for newer releases |
| “A funny mystery series I can finish quickly.” | TV series, comedy and mystery, short viewing commitment |
| “Something like a space adventure, but not too scary.” | Science fiction or adventure, low horror intensity |
| “Only show movies from the last three years.” | Movie type and a date range calculated from the current date |

These examples illustrate intent. Terms such as “light,” “recent,” and “quickly” are subjective or context dependent. The system should use reasonable, visible assumptions or ask a short clarifying question when the ambiguity materially affects the results.

## 4. Scope

### Core scope

- A usable website with microphone recording, a text fallback, and a recommendation results view.
- Speech-to-text conversion for the submitted audio.
- Extraction of preferences such as title type, genre, mood, release period, and exclusions.
- Retrieval of movie and TV metadata from an authorized IMDb data source or permitted integration.
- Ranking of retrieved candidates against the interpreted request.
- Short, evidence-based explanations and links to available IMDb title pages.
- Basic handling of follow-up requests, errors, and empty results.
- A presentation that explains the implementation and the relevant concepts through a live or recorded demonstration.

### Outside the initial scope

Streaming playback, subscription management, user accounts, and long-term personalization are not required for the first version. A custom speech recognizer or a fully trained GPT model is also not required to deliver the core website. A small educational GPT implementation can be demonstrated separately to explain transformer mechanics.

## 5. User journey

1. The user opens the website and sees a microphone control and a text input option.
2. The user grants microphone permission and records a request.
3. The application submits the audio for transcription and displays the recognized text.
4. The user can edit the transcript or submit it for recommendations.
5. The backend interprets the request, retrieves candidate titles, and ranks them.
6. The website displays a list of recommendations with available metadata and reasons for the match.
7. The user can open a title on IMDb or refine the request in a follow-up.

For the example request, the system might interpret “recent” as a configurable release window and “light” as a preference for a less grim tone. The interface should show the applied interpretation so the user can adjust it. If reliable tone information is unavailable, the system should describe that limitation rather than assert a precise tone match.

## 6. Functional requirements

### Audio and input

- Start and stop recording with clear recording status.
- Request microphone permission through the browser and explain when access is denied.
- Accept typed input when recording is unavailable or the transcript needs correction.
- Validate empty input and unsupported or oversized audio before processing.

### Understanding the request

- Convert the audio into text using a speech-to-text component.
- Identify explicit constraints, such as movies only, a release year, or an excluded genre.
- Identify softer preferences, such as lighthearted, intense, or similar to a type of story.
- Preserve the original transcript and the interpreted preferences for display and follow-up handling.
- Ask for clarification when an essential requirement cannot be resolved confidently.

### Catalog retrieval and ranking

- Use an authorized IMDb data source or integration with appropriate access and usage rights. Confirm available fields, usage limits, and permitted storage before implementation.
- Retrieve candidate movie or TV titles using available metadata and search capabilities.
- Apply explicit constraints where data is available, then rank candidates by relevance to the remaining preferences.
- Use semantic similarity where useful to match natural-language descriptions with catalog descriptions.
- Return only titles supported by retrieved data. Never invent titles, release dates, ratings, or links.
- Handle missing metadata and no-match cases without presenting uncertain information as fact.

### Results and follow-ups

- Display a ranked list with title, type, release year, and other available fields such as genre or rating.
- Provide a concise reason for each recommendation based on retrieved information.
- Link to the corresponding IMDb title page when a verified IMDb identifier or URL is available.
- Allow a follow-up to update the current preferences and request a new ranking.
- Show loading, error, and empty-result states in the interface.

## 7. Proposed system flow

```text
Browser microphone or text input
          |
          v
Speech-to-text (for audio input)
          |
          v
Request interpretation and embedding generation
          |
          v
Authorized IMDb catalog access and semantic search
          |
          v
Filtering, ranking, and explanation
          |
          v
Website results and optional follow-up input
```

This is a suggested architecture. Components can be combined for a small prototype. Keep transcription, embedding generation, retrieval, and ranking clear enough to test independently.

### Website and API

The frontend handles recording, transcript editing, status messages, and result cards. A Python backend using FastAPI can expose endpoints for transcription and recommendations. For example, `POST /transcribe` could accept audio, while `POST /recommendations` could accept text and optional filters. These endpoint names are proposals and may change during implementation.

### Semantic retrieval

Prepare catalog descriptions and encode them with a suitable embedding model. Encode each user request with the same model and compare the vectors using a similarity measure such as cosine similarity. Apply explicit filters and rank the remaining candidates. Where permitted, precompute catalog embeddings to reduce request latency.

### Follow-up requests

A follow-up such as "Only TV shows" can update the current filters while preserving compatible preferences. A simple session state is sufficient for this behavior. Avoid storing raw audio longer than needed for processing.

## 8. Priority concepts to demonstrate

### Concepts used in the recommendation website

| Concept | What to demonstrate |
| --- | --- |
| Embeddings | Encode the user request and catalog descriptions as vectors with the same embedding model. Show how vector similarity helps identify related titles. |
| Semantic search | Compare request and catalog embeddings, retrieve similar candidates, and combine similarity scores with explicit filters such as release year and title type. |
| Python | Implement transcription integration, request processing, catalog access, filtering, and ranking in the backend. |
| FastAPI | Expose the backend through HTTP endpoints and show how the website submits audio or text and receives structured recommendations. |

### Language model concepts to explain and demonstrate

| Concept | What to demonstrate |
| --- | --- |
| Tokenisation | Show how a sentence is split into tokens and converted to token IDs. The model's tokenizer determines the exact split. |
| Byte pair encoding (BPE) | Demonstrate how frequent adjacent token pairs are merged to learn a subword vocabulary, then show how the learned merges tokenize a new sentence. BPE is used in many modern language model tokenizers. |
| Positional encoding | Explain how a transformer incorporates token positions so word order can affect its representations. Demonstrate the positional method used by the educational model. |
| Self-attention | Show how each token can attend to other permitted tokens in the sequence. In a causal GPT model, a token cannot attend to future tokens. |
| Next-token prediction | Show how a GPT-style model predicts a probability distribution for the next token from the preceding context and generates text one token at a time. |
| Transformers | Explain how token embeddings, positional information, attention, feed-forward layers, and residual connections work together in a transformer block. |
| Building your own GPT | Walk through a small educational GPT implementation in Python, including tokenisation, embeddings, causal attention, training on next-token targets, and text generation. Explain its limitations. |

The website can use a pretrained embedding model for retrieval. The educational GPT can be a separate demonstration because a small model trained for teaching may not produce useful recommendations. Explain the distinction between retrieval embeddings and the token embeddings inside a generative transformer.

### Supporting concepts

Harness engineering, the agentic loop, agentic memory, and compaction are lower priorities for this presentation. Mention them only if the implementation uses them or when describing possible extensions. A straightforward search workflow and lightweight session state are sufficient for the initial project.

## 9. Recommendation quality and constraints

Explicit filters should take priority over soft preferences when supported by the data. For example, “only TV shows” excludes movies, while “light” may influence ranking. Define a consistent meaning for relative dates, such as a configurable number of years before the current date, and show that interpretation to the user.

The system should distinguish catalog facts from inferred judgments. A release year may be a catalog field, while a title’s perceived tone may be inferred from descriptions. Reasons should reflect the evidence available. If a request has no exact matches, explain the limitation and offer to relax a constraint with the user’s agreement.

## 10. Reliability, privacy, and security

- Keep API credentials on the server and restrict tool access to approved operations.
- Treat transcripts and retrieved text as untrusted input. Validate tool parameters and prevent retrieved content from overriding system instructions.
- Set request timeouts and handle unavailable services and rate limits gracefully.
- Request microphone access only when needed. Explain how audio and transcripts are processed and retained.
- Avoid logging sensitive audio or full transcripts by default. Use minimal diagnostic information for troubleshooting.
- Provide accessible controls, readable status messages, and a keyboard-friendly text alternative.

## 11. Acceptance criteria and testing

The initial version is successful when the following scenarios work:

| Scenario | Expected behavior |
| --- | --- |
| Spoken request for a recent light action thriller | Transcribe the request, show the interpreted preferences, and return relevant catalog-backed recommendations. |
| Typed request | Produce recommendations without requiring microphone access. |
| Follow-up requesting only TV shows | Preserve compatible preferences and return only TV titles where type data is available. |
| Microphone permission denied | Explain the issue and offer text input. |
| Unclear or empty request | Request clarification or valid input without making up results. |
| Catalog service unavailable | Show a helpful error and avoid fabricating recommendations. |
| No titles satisfy an explicit constraint | Explain that no matches were found and offer a way to revise the request. |
| Missing rating or other optional field | Omit or label the missing field without inventing a value. |

Test components independently with sample transcripts and catalog fixtures, then test the full browser-to-backend flow. Evaluate relevance using several requests and inspect whether the top results satisfy explicit constraints and match the stated preferences.

## 12. Presentation and demonstration

The presentation should explain the problem, show the architecture, and demonstrate the priority concepts through concrete examples.

1. Speak the example request and show the transcript.
2. Show how the backend interprets the preferences and searches the catalog.
3. Display ranked results and explain one recommendation using its retrieved metadata.
4. Show the request embedding, catalog embeddings, and how similarity helps rank results.
5. Walk through the Python backend and a FastAPI request and response.
6. Demonstrate BPE tokenisation with a small text corpus, then use a small GPT demonstration to show positional encoding, causal self-attention, and next-token prediction.
7. Explain how the transformer block fits into the GPT model and show a short generation example.
8. Close with limitations, test results, and possible improvements.

Clearly identify which concepts run in the website and which are demonstrated in the educational GPT.

## 13. Open implementation decisions

Before building, select a speech-to-text approach, an authorized IMDb data access method, and an embedding or ranking approach. Confirm what the chosen catalog source permits and which fields it provides. Decide where to keep any optional session state and define retention for stored data. Choose the size, training data, and scope of the educational GPT demonstration. These choices affect the implementation while keeping the user-facing goal the same.
