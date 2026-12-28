"""Rank authorized revisions with word and character signals, then rerank."""

from functools import lru_cache
from math import log
from retrieval import tokens, visible


def grams(terms):
    return frozenset(t[i : i + 3] for t in terms for i in range(len(t) - 2))


@lru_cache(maxsize=64)
def index(tenant, role, revision_snapshot):
    # No question or answer is cached. Revocations change the input tuple.
    docs = {}
    for key, v, text in revision_snapshot:
        words = frozenset(tokens(text, True))
        docs[key] = (v, text, words, grams(words))
    return docs


def rank(rows, tenant, role, question, cached=True):
    if any(c.isdigit() for c in question):
        return [], None
    keys = tuple(sorted((k, v, t) for k, (v, t) in visible(rows, tenant, role).items()))
    q = frozenset(tokens(question, True))
    if not keys or len(q) < 2:
        return [], None
    docs = (index if cached else index.__wrapped__)(tenant, role, keys)
    g = grams(q)
    weights = {
        w: log(1 + (len(keys) + 1) / (1 + sum(w in d[2] for d in docs.values())))
        for w in q
    }
    words = {k: sum(weights[w] for w in sorted(q & d[2])) for k, d in docs.items()}
    chars = {k: len(g & d[3]) / max(1, len(g | d[3])) for k, d in docs.items()}
    fused = {}
    for signal in (words, chars):
        for pos, k in enumerate(sorted(signal, key=lambda i: (-signal[i], i)), 1):
            if signal[k] > 0:
                fused[k] = fused.get(k, 0) + 1 / (60 + pos)
    ranked = sorted(fused, key=lambda k: (-len(q & docs[k][2]), -fused[k], k))
    candidates = [(k, docs[k][0]) for k in ranked]
    valid = [k for k in ranked if q <= docs[k][2]]
    if len(valid) != 1:
        return candidates, None
    key = valid[0]
    return candidates, dict(source=key, revision=docs[key][0], quote=docs[key][1])
