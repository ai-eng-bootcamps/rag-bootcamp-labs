# try_question.py - one test question's top 3, from the base model and from the fine-tuned model.
import sys

import numpy as np

import retrieval as R

qid = sys.argv[1] if len(sys.argv) > 1 else "t177"
item = next(t for t in R.load_json("data/runbook_test.json") if t["id"] == qid)
print(f"{qid}: {item['question']}")
print(f"gold: {item['relevant_docs'][0]}")
for tag, name in [("base", R.BASE_MODEL), ("tuned", R.TUNED_MODEL)]:
    vecs, sources = R.load_index("runbooks", tag)
    q_vec = R.embed_questions(R.load_model(name), [item])
    scores = vecs @ q_vec[0]
    print(f"\n{tag} model and {tag} index: gold at rank {R.gold_ranks(q_vec, [item], vecs, sources)[0]}")
    for i in np.argsort(-scores)[:3]:
        print(f"  {scores[i]:.2f}  {sources[i]}")
