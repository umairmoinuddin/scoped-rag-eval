# Does length normalization and term weighting improve retrieval?

[Reproduction script](external.py) · [Per-query hit indicators](external.json) · [BEIR project](https://github.com/beir-cellar/beir) · [SciFact](https://github.com/allenai/scifact)

On the BEIR SciFact test split, a BM25 variant retrieved at least one judged relevant document in the top ten for **245/300 queries**. Unique word overlap found one for **194/300**. That is a 17 percentage point improvement. A paired bootstrap with 5,000 resamples of the 300 query IDs gives a descriptive 95% interval of +12.33 to +21.67 points. It assumes independent queries. Related claims can share evidence.

Both methods index the title and abstract of the same 5,183 documents. Both use the existing tokenizer with aliases off, ignore repeated query terms and order ties by document ID. The tokenizer removes numbers, a limitation for scientific text. BM25 uses k1=1.2 and b=0.75. Its 55 misses warrant error analysis before changing the retriever. The independent judgments measure document ranking only. Tenant policy, refusal and answer correctness remain separate tests. No claims about clinical decisions follow from this experiment.

Download the original archive separately. The script validates its checksum, reads it without extracting paths and exports only IDs, hit indicators and aggregates.

```sh
curl -fsSL https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip -o scifact.zip
python external.py scifact.zip > observed.json
python -m unittest test_external
```
