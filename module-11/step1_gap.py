# step1_gap.py - build the two indexes, then score the unchanged embedding model.
import retrieval as R

model = R.load_model()
n_runbooks = R.build_index(model, "runbooks", "base")
n_docs = R.build_index(model, "docs", "base")
print(f"Indexed {n_runbooks} runbook passages and {n_docs} passages of the course docs.\n")

sets = [
    ("course docs (Module 7)", "docs", [q for q in R.load_json("data/eval.json") if q["relevant_docs"]]),
    ("runbooks (test set)", "runbooks", R.load_json("data/runbook_test.json")),
]
print(f"{'eval set':<24} {'questions':>9} {'hit@1':>6} {'hit@3':>6} {'MRR':>6}")
for label, corpus, items in sets:
    vecs, sources = R.load_index(corpus, "base")
    q_vecs = R.embed_questions(model, items)
    ranks = R.gold_ranks(q_vecs, items, vecs, sources)
    hit1, hit3, mrr = R.metrics(ranks)
    print(f"{label:<24} {len(items):>9} {hit1:6.2f} {hit3:6.2f} {mrr:6.2f}")

# The loop ends on the runbook test set, so these names still refer to it.
print("\nThe three runbook questions whose gold runbook ranks lowest:")
for i in ranks.argsort()[::-1][:3]:
    first = sources[int((vecs @ q_vecs[i]).argmax())]
    print(f"  {items[i]['id']}: {items[i]['question']}")
    print(f"      gold {items[i]['relevant_docs'][0]} at rank {ranks[i]}; ranked first: {first}")
