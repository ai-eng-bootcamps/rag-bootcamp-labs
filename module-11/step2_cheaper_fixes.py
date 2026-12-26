# step2_cheaper_fixes.py - Module 5's two fixes on the runbook questions, before any training.
from collections import defaultdict

import numpy as np

import ragkit
import retrieval as R
from bm25 import BM25

POOL = 20   # how many dense candidates the reranker re-scores (Module 5 used 20 hybrid ones)

test = R.load_json("data/runbook_test.json")
texts = [p["text"] for p in R.load_passages("runbooks")]
vecs, sources = R.load_index("runbooks", "base")
q_vecs = R.embed_questions(R.load_model(), test)
keyword_index = BM25(texts)
reranker = ragkit.get_reranker()


def rrf(rankings, k=60):
    """Reciprocal Rank Fusion, as in Module 5: each list votes 1/(k + rank) per item."""
    fused = defaultdict(float)
    for ranking in rankings:
        for rank, idx in enumerate(ranking, start=1):
            fused[idx] += 1.0 / (k + rank)
    return sorted(fused, key=fused.get, reverse=True)


ranks = {"dense (Step 1)": [], "BM25": [], "hybrid (RRF)": [], "dense + reranker": []}
for q_vec, item in zip(q_vecs, test):
    dense = [int(i) for i in np.argsort(-(vecs @ q_vec))]
    bm25_scores = keyword_index.scores(item["question"])
    keyword = sorted(range(len(texts)), key=lambda i: bm25_scores[i], reverse=True)
    pool = dense[:POOL]
    rerank_scores = reranker.scores(item["question"], [texts[i] for i in pool])
    reranked = [pool[i] for i in np.argsort(rerank_scores)[::-1]] + dense[POOL:]
    for name, order in zip(ranks, [dense, keyword, rrf([dense, keyword]), reranked]):
        ranks[name].append(R.gold_rank(order, item, sources))

print(f"{'runbook test set':<18} {'hit@1':>6} {'hit@3':>6} {'MRR':>6}")
for name, r in ranks.items():
    hit1, hit3, mrr = R.metrics(np.array(r))
    print(f"{name:<18} {hit1:6.2f} {hit3:6.2f} {mrr:6.2f}")
in_pool = (np.array(ranks["dense (Step 1)"]) <= POOL).mean()
print(f"\nThe gold runbook is among the {POOL} dense candidates for {in_pool:.2f} of the questions.")
