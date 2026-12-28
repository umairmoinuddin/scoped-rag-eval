"""Rank an external BEIR collection. No customer policies or corpus text are exported."""

from collections import Counter, defaultdict
from hashlib import sha256
import json, math, random, sys, zipfile
from pathlib import Path
from retrieval import tokens


def benchmark(path):
    if (
        sha256(Path(path).read_bytes()).hexdigest()
        != "536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165"
    ):
        raise ValueError("Unexpected dataset revision")
    relevant = defaultdict(set)
    with zipfile.ZipFile(path) as z:
        for line in z.read("scifact/qrels/test.tsv").decode().splitlines()[1:]:
            query, doc, score = line.split()
            if int(score) > 0:
                relevant[query].add(doc)
        queries = {
            r["_id"]: r["text"]
            for r in map(json.loads, z.open("scifact/queries.jsonl"))
        }
        docs = {
            r["_id"]: Counter(tokens(r["title"] + " " + r["text"], False))
            for r in map(json.loads, z.open("scifact/corpus.jsonl"))
        }
    postings = defaultdict(list)
    lengths = {d: sum(c.values()) for d, c in docs.items()}
    avg = sum(lengths.values()) / len(lengths)
    for doc, counts in docs.items():
        for term, count in counts.items():
            postings[term].append((doc, count))
    outcomes = []
    for q, gold in sorted(relevant.items()):
        overlap = Counter()
        weighted = Counter()
        for term in sorted(set(tokens(queries[q], False))):
            matches = postings[term]
            idf = math.log((len(docs) + 1) / (len(matches) + 0.5))
            for doc, n in matches:
                overlap[doc] += 1
                weighted[doc] += (
                    idf * n * 2.2 / (n + 1.2 * (0.25 + 0.75 * lengths[doc] / avg))
                )

        def hit(scores):
            return int(
                bool(set(sorted(scores, key=lambda d: (-scores[d], d))[:10]) & gold)
            )

        outcomes.append(dict(id=q, overlap=hit(overlap), bm25=hit(weighted)))
    return dict(
        documents=len(docs),
        queries=len(outcomes),
        hits={k: sum(x[k] for x in outcomes) for k in ("overlap", "bm25")},
        paired_ci=interval(outcomes),
        rows=outcomes,
    )


def interval(rows):
    diff = [x["bm25"] - x["overlap"] for x in rows]
    rng = random.Random(11)
    samples = sorted(
        sum(rng.choices(diff, k=len(diff))) / len(diff) for _ in range(5000)
    )
    return [round(samples[i], 4) for i in (124, 4874)]


if __name__ == "__main__":
    print(json.dumps(benchmark(sys.argv[1]), indent=2))
