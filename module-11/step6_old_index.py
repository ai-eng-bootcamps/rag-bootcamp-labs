# step6_old_index.py - the fine-tuned model's questions against the index the base model built.
import retrieval as R

base, tuned = R.load_model(), R.load_model(R.TUNED_MODEL)

print(f"{'':<29} {'':>4} {'base model,':>12} {'tuned model,':>13} {'tuned model,':>13}")
print(f"{'MRR on test questions about':<29} {'n':>4} {'base index':>12} {'base index':>13} {'tuned index':>13}")
for label, corpus, items in R.test_groups():
    old_index, new_index = R.load_index(corpus, "base"), R.load_index(corpus, "tuned")
    base_q, tuned_q = R.embed_questions(base, items), R.embed_questions(tuned, items)
    cells = [R.metrics(R.gold_ranks(q, items, *index))[2]
             for q, index in [(base_q, old_index), (tuned_q, old_index), (tuned_q, new_index)]]
    print(f"{label:<29} {len(items):>4} {cells[0]:12.2f} {cells[1]:13.2f} {cells[2]:13.2f}")
