# step5_test.py - re-embed both corpora with the fine-tuned model, then score the test set once.
import time

import numpy as np

import retrieval as R

base, tuned = R.load_model(), R.load_model(R.TUNED_MODEL)

start = time.time()
n = R.build_index(tuned, "runbooks", "tuned") + R.build_index(tuned, "docs", "tuned")
print(f"Re-embedded {n} passages with the fine-tuned model in {time.time() - start:.0f} seconds.\n")

rng = np.random.default_rng(0)          # seeded, so the resamples are the same every run


def interval(diff):
    """Module 7's bootstrap: resample the questions 10,000 times and take the
    middle 95% of the mean difference."""
    means = diff[rng.integers(0, len(diff), size=(10_000, len(diff)))].mean(axis=1)
    return np.percentile(means, [2.5, 97.5])


scores, changes = [], []
for label, corpus, items in R.test_groups():
    before = R.gold_ranks(R.embed_questions(base, items), items, *R.load_index(corpus, "base"))
    after = R.gold_ranks(R.embed_questions(tuned, items), items, *R.load_index(corpus, "tuned"))
    (_, hit_b, mrr_b), (_, hit_a, mrr_a) = R.metrics(before), R.metrics(after)
    diff = 1 / after - 1 / before       # per question: the change in reciprocal rank
    low, high = interval(diff)
    scores.append(f"{label:<29} {len(items):>4}   {hit_b:.2f} -> {hit_a:.2f}   {mrr_b:.2f} -> {mrr_a:.2f}")
    changes.append(f"{label:<29} {int((after < before).sum()):>5} / {int((after > before).sum()):<3}   "
                   f"{diff.mean():+.2f}  [{low:+.2f}, {high:+.2f}]")

print(f"{'test questions about':<29} {'n':>4}   {'hit@3':>12}   {'MRR':>12}")
print("\n".join(scores))
print(f"\n{'test questions about':<29} {'up / down':>11}   MRR change, 95% interval")
print("\n".join(changes))
