# step4_finetune.py - fine-tune the embedding model on the training pairs.
import copy
import shutil
import time
from pathlib import Path

import numpy as np
import torch

import retrieval as R

EPOCHS = 4              # passes over the training pairs
BATCH = 16              # pairs per training step
LEARNING_RATE = 2e-5    # how far each step moves the weights
TEMPERATURE = 0.05      # the lesson's tau: scales the similarities inside the loss


def contrastive_loss(model, batch, text_of):
    """
    The lesson's contrastive loss for one batch of training pairs. Each
    question should be more similar to its own runbook than to the other
    runbooks of the batch, which serve as its negatives.
    """
    # TODO 1: list the batch's runbooks, each once, and for every pair
    #         the position of its own runbook in that list (a torch tensor).
    # TODO 2: embed the questions and the runbooks with
    #         R.embed_for_training.
    # TODO 3: similarities = q @ d.T / TEMPERATURE, one row per question.
    # TODO 4: return torch.nn.functional.cross_entropy(similarities, own).
    raise NotImplementedError("Module 11: implement contrastive_loss - see the lab")


def train_one_epoch(model, optimizer, pairs, text_of):
    """One pass over the training pairs in a new random order.
    Returns the average loss."""
    # TODO 1: model.train(), then shuffle the pair numbers with
    #         torch.randperm.
    # TODO 2: for each batch of BATCH pairs: compute contrastive_loss, then
    #         optimizer.zero_grad(), loss.backward(), optimizer.step().
    # TODO 3: model.eval(), and return the average loss over the pairs.
    raise NotImplementedError("Module 11: implement train_one_epoch - see the lab")


def validation_mrr(model, val, passages):
    """MRR on the validation questions with the model as it is now: questions
    and runbooks are both embedded again. Returns (all, with pairs, without pairs)."""
    vecs = R.embed(model, [p["text"] for p in passages])
    ranks = R.gold_ranks(R.embed_questions(model, val), val, vecs, [p["source"] for p in passages])
    has_pairs = np.array([v["split"] == "trained" for v in val])
    return R.metrics(ranks)[2], R.metrics(ranks[has_pairs])[2], R.metrics(ranks[~has_pairs])[2]


def main():
    torch.manual_seed(0)                           # the same shuffles on every run
    pairs = R.load_json("data/runbook_pairs.json")
    val = R.load_json("data/runbook_val.json")
    passages = R.load_passages("runbooks")
    text_of = {p["source"]: p["text"] for p in passages}

    model = R.load_model()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE)
    print(f"Fine-tuning {R.BASE_MODEL}: {sum(w.numel() for w in model.parameters()):,} weights, "
          f"{len(pairs)} training pairs, {len(val)} validation questions.\n")

    print(f"{'':>5} {'training':>9}   validation MRR")
    print(f"{'epoch':>5} {'loss':>9} {'all':>6} {'with pairs':>11} {'without pairs':>14}   seconds")
    scores = validation_mrr(model, val, passages)
    print(f"{0:>5} {'':>9} {scores[0]:6.2f} {scores[1]:11.2f} {scores[2]:14.2f}")
    best = (scores[0], 0, copy.deepcopy(model.state_dict()))
    start = time.time()
    for epoch in range(1, EPOCHS + 1):
        loss = train_one_epoch(model, optimizer, pairs, text_of)
        seconds = time.time() - start
        scores = validation_mrr(model, val, passages)
        print(f"{epoch:>5} {loss:9.2f} {scores[0]:6.2f} {scores[1]:11.2f} {scores[2]:14.2f}   {seconds:7.0f}")
        if scores[0] > best[0]:
            best = (scores[0], epoch, copy.deepcopy(model.state_dict()))

    # Keep the epoch that validation liked best, and save it as a model folder.
    model.load_state_dict(best[2])
    shutil.rmtree(R.TUNED_MODEL, ignore_errors=True)
    model.save(R.TUNED_MODEL)
    size = sum(f.stat().st_size for f in Path(R.TUNED_MODEL).rglob("*") if f.is_file()) / 1e6
    print(f"\nBest validation MRR after epoch {best[1]}. Saved those weights in {R.TUNED_MODEL}/ ({size:.0f} MB).")


if __name__ == "__main__":
    main()
