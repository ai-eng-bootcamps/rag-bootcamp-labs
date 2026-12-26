# step3_pairs.py - look at the training pairs, then check the three slices for leaks.
import json
from collections import Counter

import ragkit


# Not imported from retrieval.py, which would load PyTorch for a step that only reads files.
def load_json(path):
    with open(path) as f:
        return json.load(f)


pairs = load_json("data/runbook_pairs.json")
val = load_json("data/runbook_val.json")
test = load_json("data/runbook_test.json")
runbooks = {d["id"]: d["title"] for d in ragkit.load_corpus("data/runbooks")}

per_runbook = Counter(p["doc"] for p in pairs)
print(f"{len(pairs)} training pairs, for {len(per_runbook)} of the {len(runbooks)} runbooks.")
for name, items in [("validation", val), ("test", test)]:
    held_out = [x for x in items if x["split"] == "held_out"]
    print(f"{len(items)} {name} questions: {len(items) - len(held_out)} about runbooks with pairs, "
          f"{len(held_out)} about {len({x['relevant_docs'][0] for x in held_out})} runbooks without.")

doc = pairs[0]["doc"]
print(f"\nThe training pairs of one runbook, {doc} ({runbooks[doc]}):")
for p in pairs:
    if p["doc"] == doc:
        print(f"  - {p['question']}")


def normalized(question):
    """Lowercase with single spaces, so a copy that differs only in spacing counts."""
    return " ".join(question.lower().split())


# Check 1: no validation or test question is also a training question.
train_questions = {normalized(p["question"]) for p in pairs}
leaked = [x["id"] for x in val + test if normalized(x["question"]) in train_questions]

# Check 2: every id names a runbook that exists.
used = {p["doc"] for p in pairs} | {d for x in val + test for d in x["relevant_docs"]}
unknown = used - set(runbooks)

# Check 3: a runbook marked held_out has no training pair.
held = {name: {d for x in items if x["split"] == "held_out" for d in x["relevant_docs"]}
        for name, items in [("val", val), ("test", test)]}
with_pairs = (held["val"] | held["test"]) & set(per_runbook)

# Check 4: no runbook is held out in both the validation and the test set.
in_both = held["val"] & held["test"]

print(f"\nLeak check: {len(leaked)} validation or test questions also in training, "
      f"{len(unknown)} unknown runbook ids,")
print(f"            {len(with_pairs)} held-out runbooks with a training pair, "
      f"{len(in_both)} held out in both validation and test.")
assert not (leaked or unknown or with_pairs or in_both)
print("All four checks passed.")
