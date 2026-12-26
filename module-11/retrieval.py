# retrieval.py - what the steps of this lab share: the embedding model, the
# two corpora, their indexes, the test questions and Module 7's metrics.
import json
import logging

import huggingface_hub
import numpy as np
import transformers

# On macOS, PyTorch logs a note about output redirection when
# sentence-transformers loads. It does not concern this lab, so keep it out
# of the output. This line has to run before that import.
logging.getLogger("torch.distributed.elastic.multiprocessing.redirects").setLevel(logging.ERROR)
from sentence_transformers import SentenceTransformer

import ragkit

BASE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
BASE_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"     # the exact published version
TUNED_MODEL = "tuned-model"         # the folder Step 4 saves the fine-tuned model in
K = 3
FOLDERS = {"runbooks": "data/runbooks", "docs": "data/corpus"}

# Keep each run's output to the lines the scripts print: no "Loading weights"
# bar and no note about a Hugging Face token (none is needed). The first run's
# download still shows its progress.
transformers.utils.logging.disable_progress_bar()
huggingface_hub.utils.enable_progress_bars()
huggingface_hub.utils.logging.set_verbosity_error()


def load_model(name=BASE_MODEL):
    """An embedding model by name, or from a folder such as tuned-model. It runs
    on the CPU whatever the machine has, so that results vary as little as
    possible from one machine to another."""
    revision = BASE_REVISION if name == BASE_MODEL else None
    try:    # already on this machine: load it without contacting the Hugging Face Hub
        return SentenceTransformer(name, revision=revision, device="cpu", local_files_only=True)
    except OSError:     # the first run: download it
        return SentenceTransformer(name, revision=revision, device="cpu")


def embed(model, texts):
    """One vector per text, normalized to length 1, as a NumPy array."""
    return model.encode(texts, normalize_embeddings=True)


def embed_for_training(model, texts):
    """The same vectors as PyTorch tensors that remember how they were computed,
    so that a loss computed from them can be traced back to the model's weights."""
    return model(model.preprocess(texts))["sentence_embedding"]


def load_json(path):
    with open(path) as f:
        return json.load(f)


def load_passages(corpus):
    """One corpus, chunked the way every lab since Module 2 chunks it."""
    return ragkit.chunk_corpus(ragkit.load_corpus(FOLDERS[corpus]))


def build_index(model, corpus, tag):
    """Embed a corpus's passages and save the vectors. That file is the index:
    index_runbooks_base.npy holds the runbooks as the base model embeds them."""
    passages = load_passages(corpus)
    np.save(f"index_{corpus}_{tag}.npy", embed(model, [p["text"] for p in passages]))
    return len(passages)


def load_index(corpus, tag):
    """The saved passage vectors, and the source document of each one."""
    return np.load(f"index_{corpus}_{tag}.npy"), [p["source"] for p in load_passages(corpus)]


def embed_questions(model, items):
    return embed(model, [it["question"] for it in items])


def gold_rank(order, item, sources):
    """The rank of the first gold document in one ranking of passage numbers,
    collapsed to documents as in Module 7's Step 3."""
    docs = list(dict.fromkeys(sources[i] for i in order))
    return next(r for r, d in enumerate(docs, start=1) if d in item["relevant_docs"])


def gold_ranks(q_vecs, items, vecs, sources):
    """One gold rank per question, with passages ranked by dot product."""
    return np.array([gold_rank(np.argsort(-(vecs @ q_vec)), item, sources)
                     for q_vec, item in zip(q_vecs, items)])


def metrics(ranks):
    """(hit@1, hit@3, MRR): Module 7's formulas, computed from the gold ranks."""
    return (ranks == 1).mean(), (ranks <= K).mean(), (1 / ranks).mean()


def system(runbook):
    """The system a runbook belongs to: kestrel-cursor-stall.md -> kestrel."""
    return runbook.split("-")[0]


def test_groups():
    """The runbook test questions in three groups and all together, then
    Module 7's eval set on the course docs. Each entry is (label, corpus, questions)."""
    test = load_json("data/runbook_test.json")
    trained_systems = {system(p["doc"]) for p in load_json("data/runbook_pairs.json")}
    held_out = [t for t in test if t["split"] == "held_out"]
    return [
        ("runbooks with training pairs", "runbooks", [t for t in test if t["split"] == "trained"]),
        ("other runbooks, same systems", "runbooks",
         [t for t in held_out if system(t["relevant_docs"][0]) in trained_systems]),
        ("systems with no pairs at all", "runbooks",
         [t for t in held_out if system(t["relevant_docs"][0]) not in trained_systems]),
        ("all runbook questions", "runbooks", test),
        ("course docs (Module 7)", "docs", [q for q in load_json("data/eval.json") if q["relevant_docs"]]),
    ]
