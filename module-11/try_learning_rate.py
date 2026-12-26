# try_learning_rate.py - Step 4's training again, with a learning rate 50 times larger.
# Nothing is saved: tuned-model/ stays as Step 4 left it.
import torch

import retrieval as R
from step4_finetune import EPOCHS, train_one_epoch, validation_mrr

LEARNING_RATE = 1e-3    # Step 4 used 2e-5

torch.manual_seed(0)
pairs = R.load_json("data/runbook_pairs.json")
val = R.load_json("data/runbook_val.json")
passages = R.load_passages("runbooks")
text_of = {p["source"]: p["text"] for p in passages}
general = [q for q in R.load_json("data/eval.json") if q["relevant_docs"]]
docs = R.load_passages("docs")


def general_mrr(model):
    """MRR on Module 7's eval set, with the course docs embedded by the model as it is now."""
    vecs = R.embed(model, [p["text"] for p in docs])
    ranks = R.gold_ranks(R.embed_questions(model, general), general, vecs, [p["source"] for p in docs])
    return R.metrics(ranks)[2]


model = R.load_model()
optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE)
print(f"Learning rate {LEARNING_RATE} instead of 2e-05.\n")
print(f"{'':>5} {'training':>9} {'validation':>11} {'course docs':>12}")
print(f"{'epoch':>5} {'loss':>9} {'MRR':>11} {'MRR':>12}")
print(f"{0:>5} {'':>9} {validation_mrr(model, val, passages)[0]:11.2f} {general_mrr(model):12.2f}")
for epoch in range(1, EPOCHS + 1):
    loss = train_one_epoch(model, optimizer, pairs, text_of)
    print(f"{epoch:>5} {loss:9.2f} {validation_mrr(model, val, passages)[0]:11.2f} {general_mrr(model):12.2f}")
