"""Small, inspectable transformer and byte-pair encoding demonstrations.

The single-block causal transformer is trained from scratch on a tiny corpus.
It is an educational model, independent of the recommendation encoder.
"""
from collections import Counter
from functools import lru_cache
import re
import numpy as np

CORPUS = [
    "A light action movie with a clever spy .",
    "A light action thriller with a funny hero .",
    "A funny mystery series with clever detectives .",
    "A recent action movie with a daring mission .",
    "A light comedy movie with a funny hero .",
    "A dark mystery thriller with a clever detective .",
    "A science fiction movie with space adventures .",
    "A funny series with a clever spy .",
    "A recent thriller with a dangerous mission .",
    "A light action movie with a daring spy .",
    "A mystery movie with a clever detective .",
    "A family adventure with a friendly robot .",
]

def split_words(text):
    return re.findall(r"[A-Za-z0-9]+|[^\w\s]", text.lower())

def display_bytes(seq):
    return [bytes([n]).decode("utf-8", errors="replace") if n < 256 else f"<{n}>" for n in seq]

def bpe_demo(text):
    sequences = [list(s.encode("utf-8")) for s in CORPUS]
    token_bytes = {i: bytes([i]) for i in range(256)}
    merges, steps = [], []
    for index in range(16):
        counts = Counter(pair for seq in sequences for pair in zip(seq, seq[1:]))
        if not counts:
            break
        pair, count = counts.most_common(1)[0]
        if count < 2:
            break
        new_id = 256 + index
        token_bytes[new_id] = token_bytes[pair[0]] + token_bytes[pair[1]]
        merges.append((pair, new_id))
        steps.append({"left": token_bytes[pair[0]].decode("utf-8", "replace"),
                      "right": token_bytes[pair[1]].decode("utf-8", "replace"),
                      "merged": token_bytes[new_id].decode("utf-8", "replace"), "count": count})
        updated = []
        for seq in sequences:
            out, j = [], 0
            while j < len(seq):
                if j + 1 < len(seq) and (seq[j], seq[j+1]) == pair:
                    out.append(new_id); j += 2
                else:
                    out.append(seq[j]); j += 1
            updated.append(out)
        sequences = updated
    seq = list(text.encode("utf-8"))[:256]
    stages = [[{"id": i, "text": token_bytes[i].decode("utf-8", "replace")} for i in seq]]
    for pair, new_id in merges:
        out, j = [], 0
        while j < len(seq):
            if j + 1 < len(seq) and (seq[j], seq[j+1]) == pair:
                out.append(new_id); j += 2
            else:
                out.append(seq[j]); j += 1
        seq = out
        stages.append([{"id": i, "text": token_bytes[i].decode("utf-8", "replace")} for i in seq])
    return {"steps": steps, "tokens": [{"id": i, "text": token_bytes[i].decode("utf-8", "replace")} for i in seq],
            "bytes": len(text.encode("utf-8")[:256]), "stages": stages}

def softmax(x):
    e = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def norm(x):
    return (x - x.mean(axis=-1, keepdims=True)) / np.sqrt(x.var(axis=-1, keepdims=True) + 1e-5)

@lru_cache(maxsize=1)
def model():
    rng = np.random.default_rng(12)
    vocab = ["<unk>"] + sorted({w for line in CORPUS for w in split_words(line)})
    lookup = {w: i for i, w in enumerate(vocab)}
    d = 32
    rand = lambda a, b: (rng.standard_normal((a, b)) / np.sqrt(a)).astype(np.float32)
    weights = {"emb": rand(len(vocab), d), "q": rand(d,d), "k": rand(d,d),
               "v": rand(d,d), "o": rand(d,d), "f1": rand(d,d*2),
               "f2": rand(d*2,d), "head": rand(d,len(vocab))}
    def norm_backward(gradient, source):
        centered = source - source.mean(axis=-1, keepdims=True)
        std = np.sqrt(source.var(axis=-1, keepdims=True) + 1e-5)
        normalized = centered / std
        return (gradient - gradient.mean(axis=-1, keepdims=True)
                - normalized * (gradient * normalized).mean(axis=-1, keepdims=True)) / std
    def forward_cache(ids):
        n = len(ids)
        pos = np.arange(n)[:, None]
        freq = np.exp(np.arange(0, d, 2) * (-np.log(10000.0) / d))
        pe = np.zeros((n, d), dtype=np.float32)
        pe[:, 0::2] = np.sin(pos * freq)
        pe[:, 1::2] = np.cos(pos * freq)
        x = weights["emb"][ids] + pe
        z = norm(x)
        q, k, v = [z @ weights[name] for name in ("q","k","v")]
        scores = q @ k.T / np.sqrt(d)
        scores[np.triu_indices(n, k=1)] = -1e9
        attn = softmax(scores)
        mixed = attn @ v
        residual = x + mixed @ weights["o"]
        u = norm(residual)
        pre = u @ weights["f1"]
        activated = np.maximum(pre, 0)
        output = residual + activated @ weights["f2"]
        hidden = norm(output)
        return hidden, attn, pe, (x,z,q,k,v,mixed,residual,u,pre,activated,output)
    def forward(ids):
        hidden, attn, pe, _ = forward_cache(ids)
        return hidden, attn, pe

    # Train every weight with causal next-token cross-entropy and Adam.
    examples = [[lookup[w] for w in split_words(line)] for line in CORPUS]
    moment = {k: np.zeros_like(v) for k,v in weights.items()}
    variance = {k: np.zeros_like(v) for k,v in weights.items()}
    for step in range(1, 121):
        grads = {k: np.zeros_like(v) for k,v in weights.items()}
        count = 0
        for sequence in examples:
            ids, targets = sequence[:-1], sequence[1:]
            hidden, attn, _, cache = forward_cache(ids)
            x,z,q,k,v,mixed,residual,u,pre,activated,output = cache
            logits_grad = softmax(hidden @ weights["head"])
            logits_grad[np.arange(len(targets)), targets] -= 1
            count += len(targets)
            grads["head"] += hidden.T @ logits_grad
            dout = norm_backward(logits_grad @ weights["head"].T, output)
            dres = dout.copy()
            grads["f2"] += activated.T @ dout
            dpre = (dout @ weights["f2"].T) * (pre > 0)
            grads["f1"] += u.T @ dpre
            dres += norm_backward(dpre @ weights["f1"].T, residual)
            dx = dres.copy()
            grads["o"] += mixed.T @ dres
            dmixed = dres @ weights["o"].T
            da = dmixed @ v.T
            dv = attn.T @ dmixed
            ds = attn * (da - (da * attn).sum(axis=-1, keepdims=True))
            dq = ds @ k / np.sqrt(d)
            dk = ds.T @ q / np.sqrt(d)
            for name, grad in (("q",dq),("k",dk),("v",dv)):
                grads[name] += z.T @ grad
            dz = dq @ weights["q"].T + dk @ weights["k"].T + dv @ weights["v"].T
            dx += norm_backward(dz, x)
            np.add.at(grads["emb"], ids, dx)
        for name in weights:
            grad = grads[name] / count
            moment[name] = .9 * moment[name] + .1 * grad
            variance[name] = .999 * variance[name] + .001 * grad * grad
            weights[name] -= .008 * (moment[name] / (1 - .9**step)) / (np.sqrt(variance[name] / (1 - .999**step)) + 1e-8)
    return vocab, lookup, forward, weights["head"]

def gpt_demo(text):
    vocab, lookup, forward, head = model()
    words = split_words(text)[-24:] or ["a"]
    ids = [lookup.get(w, 0) for w in words]
    hidden, attention, positions = forward(ids)
    prob = softmax(hidden[-1] @ head)
    top = np.argsort(prob)[-5:][::-1]
    return {"tokens": [{"text": w, "id": i, "position": n} for n,(w,i) in enumerate(zip(words,ids))],
            "attention": np.round(attention, 3).tolist(),
            "position_vectors": np.round(positions[:, :6], 3).tolist(),
            "predictions": [{"token": vocab[i], "probability": float(prob[i])} for i in top],
            "vocabulary_size": len(vocab)}
