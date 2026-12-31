"""Sentence embeddings with an explicit, deterministic offline fallback."""
from pathlib import Path
import hashlib
import re
import numpy as np

CACHE = Path(".cache/minilm")
_session = None
_tokenizer = None
_attempted = False

def load_encoder():
    global _session, _tokenizer, _attempted
    if not _attempted:
        _attempted = True
        try:
            import onnxruntime as ort
            from tokenizers import Tokenizer
            options = ort.SessionOptions()
            options.intra_op_num_threads = 2
            _session = ort.InferenceSession(str(CACHE / "model.onnx"), sess_options=options, providers=["CPUExecutionProvider"])
            _tokenizer = Tokenizer.from_file(str(CACHE / "tokenizer.json"))
            _tokenizer.enable_truncation(max_length=256)
            _tokenizer.enable_padding()
        except Exception:
            _session = _tokenizer = None
    return _session, _tokenizer

def encoder_name():
    return "MiniLM · ONNX" if load_encoder()[0] is not None else "Concept hash fallback"

def normalize(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)

GROUPS = [
    "light lighthearted fun funny comedy comedic playful humorous breezy",
    "action adventure chase fight spy mission explosive thriller suspense",
    "mystery detective crime investigation murder puzzle secrets",
    "science fiction sci-fi space futuristic alien technology",
    "horror scary frightening supernatural creepy dark",
    "romance romantic love relationship dating",
    "family animated animation children kids heartwarming",
    "drama emotional serious grief character",
    "recent new modern contemporary latest",
]
CONCEPT = {word: f"concept_{i}" for i, group in enumerate(GROUPS) for word in group.split()}

def fallback(texts):
    vectors = np.zeros((len(texts), 384), dtype=np.float32)
    for row, text in enumerate(texts):
        words = re.findall(r"[a-z0-9]+", text.lower())
        features = words + [CONCEPT[w] for w in words if w in CONCEPT] * 2
        for word in features:
            digest = hashlib.blake2b(word.encode(), digest_size=4).digest()
            index = int.from_bytes(digest, "little") % 384
            vectors[row, index] += 1
    return normalize(vectors)

def embed(texts):
    session, tokenizer = load_encoder()
    if session is None:
        return fallback(texts)
    batches = []
    for start in range(0, len(texts), 32):
        enc = tokenizer.encode_batch(texts[start:start + 32])
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        inputs = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        outputs = session.run(None, {x.name: inputs[x.name] for x in session.get_inputs()})
        hidden = outputs[0]
        if hidden.ndim == 3:
            expanded = mask[..., None]
            pooled = (hidden * expanded).sum(axis=1) / np.maximum(expanded.sum(axis=1), 1)
        else:
            pooled = hidden
        batches.append(normalize(pooled))
    return np.concatenate(batches)

def tokenize(text):
    _, tokenizer = load_encoder()
    if tokenizer:
        result = tokenizer.encode(text)
        return [{"text": t, "id": i, "position": n} for n, (t, i, m) in enumerate(zip(result.tokens, result.ids, result.attention_mask)) if m]
    return [{"text": t, "id": None, "position": n} for n, t in enumerate(re.findall(r"\w+|[^\w\s]", text)[:32])]
