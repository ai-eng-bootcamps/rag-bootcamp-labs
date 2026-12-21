"""
ragkit.py — tiny shared helpers for the RAG Bootcamp labs.

The two pieces that depend on your setup, the embedding model and the LLM, live
here behind a small interface, so the lab code stays focused on RAG itself:
chunking, retrieval, ranking and prompts. ragkit.toml, next to this file, says
which models to use; the Setup section of each lab's instructions.md explains
the choices.

The main entry points (Module 0 uses these four):
    load_corpus()         -> list of {id, title, text} dicts
    get_embedder()        -> an object with .encode(list[str]) -> np.ndarray
    top_k(query_vec, matrix, k) -> list[(index, score)]
    get_llm()             -> an object with .generate(prompt, system=None) -> str
You write top_k() and cosine_sim() yourself in Module 1, and chunk_document() /
chunk_corpus() in Module 2. get_reranker() arrives in Module 5. Each module's
download carries the functions that module needs.

ragkit.toml
-----------
An [llm], [embedding] and/or [reranker] table, as the lab needs. Any
provider with an OpenAI-compatible API works (Gemini, OpenAI, Claude, Ollama,
...). The API key stays out of every file: it lives in an environment variable,
and api_key_env names that variable ("" when the API needs no key).
    [llm]
    type = "api"                  base_url = "...", model = "...", api_key_env = "GEMINI_API_KEY"
    type = "cli"                  command = "app --flags", prompt_arg = "-p" (or "")
                                  runs: command prompt_arg "<system + prompt>"
    [embedding]
    type = "api"                  model = "..."; base_url and api_key_env default to [llm]'s
    type = "fastembed"            model = "...", runs on your machine
    [reranker]                    optional; left out means the MS MARCO MiniLM cross-encoder
    type = "fastembed"            model = "...", runs on your machine
"""

from __future__ import annotations

import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
from typing import Iterable

import numpy as np


# ---------------------------------------------------------------------------
# ragkit.toml
# ---------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))  # the lab folder
CONFIG_FILE = "ragkit.toml"


def _config() -> dict:
    """The validated settings in the ragkit.toml next to this file (whatever folder you run from)."""
    try:
        with open(os.path.join(HERE, CONFIG_FILE), "rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError:
        raise SystemExit(f"[ragkit] no {CONFIG_FILE} next to {os.path.join(HERE, 'ragkit.py')}; see the lab's Setup") from None
    except tomllib.TOMLDecodeError as e:
        raise SystemExit(f"[ragkit] {CONFIG_FILE} is not valid TOML ({e})") from e
    return _model_config(data)


MODEL_TYPES = {"llm": ("api", "cli"), "embedding": ("api", "fastembed"), "reranker": ("fastembed",)}
MODEL_KEYS = {
    ("llm", "api"): ("base_url", "model", "api_key_env"),
    ("llm", "cli"): ("command", "prompt_arg"),
    ("embedding", "api"): ("model", "base_url", "api_key_env"),
    ("embedding", "fastembed"): ("model",),
    ("reranker", "fastembed"): ("model",),
}
# prompt_arg and api_key_env may be ""; embedding base_url and api_key_env default to [llm]'s
OPTIONAL_KEYS = {"prompt_arg", "base_url", "api_key_env"}


def _model_config(data: dict) -> dict:
    """
    Validate the [llm] / [embedding] / [reranker] layout; returns {"llm": {...},
    "embedding": {...}} with only the sections the file has (a lab may need one).
    """
    if "api_key" in data or any(isinstance(t, dict) and "api_key" in t for t in data.values()):
        raise SystemExit(f"[ragkit] your key must not be in {CONFIG_FILE}: put it in an environment variable and name "
                         "that variable in api_key_env (see the lab's Setup)")
    unknown = set(data) - set(MODEL_TYPES)
    if unknown:
        raise SystemExit(f"[ragkit] {CONFIG_FILE}: unknown setting {sorted(unknown)[0]!r}; use the [llm], [embedding] and [reranker] sections")
    cfg = {}
    for section, types in MODEL_TYPES.items():
        table = data.get(section)
        if table is None:
            continue
        if not isinstance(table, dict):
            raise SystemExit(f"[ragkit] {CONFIG_FILE}: {section} must be a [{section}] section; see the lab's Setup")
        kind = table.get("type")
        if kind not in types:
            choices = " or ".join(f'"{t}"' for t in types)
            raise SystemExit(f"[ragkit] {CONFIG_FILE}: [{section}] type must be {choices}, not {kind!r}")
        allowed = MODEL_KEYS[section, kind]
        for key, value in table.items():
            if key != "type" and key not in allowed:
                raise SystemExit(f"[ragkit] {CONFIG_FILE}: [{section}] {key} does not apply to type = \"{kind}\"")
            if key != "type" and not isinstance(value, str):
                raise SystemExit(f"[ragkit] {CONFIG_FILE}: [{section}] {key} must be a string in quotes")
        for key in allowed:
            if key not in OPTIONAL_KEYS and not table.get(key, "").strip():
                raise SystemExit(f"[ragkit] {CONFIG_FILE}: [{section}] needs {key} = \"...\"")
        cfg[section] = {k: v.strip() for k, v in table.items()}
        env = cfg[section].get("api_key_env", "")
        if env and (not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", env) or env.startswith("AIza") or len(env) > 40):
            raise SystemExit(f"[ragkit] {CONFIG_FILE}: [{section}] api_key_env takes the NAME of the environment variable "
                             "that holds your key, such as GEMINI_API_KEY, not the key itself")
    emb, llm = cfg.get("embedding", {}), cfg.get("llm", {})
    if emb.get("type") == "api" and not emb.get("base_url"):
        if llm.get("type") != "api":
            raise SystemExit(f'[ragkit] {CONFIG_FILE}: [embedding] type = "api" needs base_url = "..." when the LLM is not an API')
        emb["base_url"] = llm["base_url"]
    # Same address as the LLM: same key, unless [embedding] names its own.
    if emb.get("type") == "api" and "api_key_env" not in emb and emb["base_url"] == llm.get("base_url"):
        emb["api_key_env"] = llm.get("api_key_env", "")
    return cfg


def _section(cfg: dict, section: str) -> dict:
    if section not in cfg:
        raise SystemExit(f"[ragkit] {CONFIG_FILE} has no [{section}] section; see the lab's Setup")
    return cfg[section]


def _api_key(env: str) -> str:
    """The API key from the environment variable that api_key_env names ("" means no key)."""
    if not env:
        return "none"  # the OpenAI client needs some string; a server on this machine (Ollama) ignores it
    key = os.environ.get(env, "").strip()
    if not key:
        raise SystemExit(f"[ragkit] {env} is not set: set it to your API key as the lab's Setup shows, "
                         "then close your terminal and open a new one")
    if key == "paste-your-key-here":
        raise SystemExit(f"[ragkit] {env} still holds the placeholder: set it to your real API key as the lab's Setup "
                         "shows, then close your terminal and open a new one")
    return key


def _key_hint(env: str) -> str:
    if env:
        return f"check that {env} holds a valid key (after changing it, close your terminal and open a new one)"
    return f"set api_key_env in {CONFIG_FILE} to the environment variable that holds your key"


def _openai_client(base_url: str, env: str):
    try:
        from openai import OpenAI  # lazy import
    except ImportError as e:
        raise SystemExit("[ragkit] the openai package is missing: run `uv sync` in the lab folder") from e
    return OpenAI(base_url=base_url, api_key=_api_key(env), timeout=60, max_retries=2)


def _error_detail(e) -> str:
    """The server's own error message. Gemini sends a list ([{"error": {...}}]), which
    the openai package leaves out of its message, so dig it out of the body."""
    body = e.body[0] if isinstance(e.body, list) and e.body else e.body
    if isinstance(body, dict):
        body = body.get("error", body)
    if isinstance(body, dict) and body.get("message"):
        return str(body["message"])
    return (e.response.text or "").strip() or str(e)


def _api_call(fn, model: str, base_url: str, env: str):
    """Run one API request; turn the usual failures into a one-line fix."""
    import openai

    try:
        return fn()
    except (openai.AuthenticationError, openai.PermissionDeniedError) as e:
        raise SystemExit(f"[ragkit] the API rejected your key ({e.status_code}): {_key_hint(env)}") from e
    except openai.RateLimitError as e:
        raise SystemExit(
            f"[ragkit] rate limit reached for {model}. On a free tier, wait a minute and run again; "
            "if it persists, the daily limit is used up until it resets"
        ) from e
    except openai.NotFoundError as e:
        raise SystemExit(f"[ragkit] model {model!r} not found at {base_url}: check its name in {CONFIG_FILE}") from e
    except openai.APIConnectionError as e:  # includes timeouts
        raise SystemExit(f"[ragkit] could not reach {base_url} ({e}): check base_url in {CONFIG_FILE} and your connection") from e
    except openai.APIStatusError as e:
        detail = _error_detail(e)
        if "api key" in detail.lower():  # Gemini answers a bad key with 400
            raise SystemExit(f"[ragkit] the API rejected your key ({detail}): {_key_hint(env)}") from e
        raise SystemExit(f"[ragkit] {model} request failed ({e.status_code}): {detail[:300]}") from e


# ---------------------------------------------------------------------------
# Embedders
# ---------------------------------------------------------------------------

def _l2_normalize(mat: np.ndarray) -> np.ndarray:
    """Scale each row to unit length so dot product == cosine similarity."""
    mat = np.asarray(mat, dtype=np.float32)
    if mat.ndim == 1:
        mat = mat[None, :]
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return mat / norms


class FastEmbedEmbedder:
    """
    Embeddings from a model on your machine via `fastembed` (Qdrant). Uses ONNX
    rather than PyTorch, so it installs small and runs fast.
    """

    def __init__(self, model_name: str):
        from fastembed import TextEmbedding  # lazy import

        self.model_name = model_name
        self._model = TextEmbedding(model_name=model_name)
        # embed one probe to learn the dimension
        probe = next(iter(self._model.embed(["probe"])))
        self.dim = int(np.asarray(probe).shape[-1])

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        vecs = list(self._model.embed(list(texts)))
        return _l2_normalize(np.asarray(vecs, dtype=np.float32))


class APIEmbedder:
    """
    Embeddings from any OpenAI-compatible API (Gemini, OpenAI, Ollama, ...).
    Every vector is saved in .ragkit_cache/ (next to this file) as soon as it
    arrives, so a re-run only sends texts it has not embedded before: free tiers
    limit how many texts you embed per minute.
    """

    BATCH = 50  # texts per request
    CACHE_DIR = os.path.join(HERE, ".ragkit_cache")

    def __init__(self, base_url: str, model: str, key_env: str = ""):
        self.base_url, self.model_name, self.key_env = base_url, model, key_env
        self.client = _openai_client(base_url, key_env)
        self.dim = None  # known after the first encode()
        tag = hashlib.sha256(f"{base_url}|{model}".encode()).hexdigest()[:12]
        self._cache_file = os.path.join(self.CACHE_DIR, f"{re.sub(r'[^A-Za-z0-9.-]', '_', model)}-{tag}.npz")
        self._cache = {}
        if os.path.exists(self._cache_file):
            with np.load(self._cache_file) as data:
                self._cache = dict(zip(data["texts"].tolist(), data["vecs"]))

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        texts = list(texts)
        new = [t for t in dict.fromkeys(texts) if t not in self._cache]
        for i in range(0, len(new), self.BATCH):
            part = new[i : i + self.BATCH]
            resp = _api_call(lambda: self.client.embeddings.create(model=self.model_name, input=part),
                             self.model_name, self.base_url, self.key_env)
            if len(resp.data) != len(part):
                raise SystemExit(f"[ragkit] {self.model_name} returned {len(resp.data)} vectors for {len(part)} texts")
            self._cache.update(zip(part, _l2_normalize(np.asarray([d.embedding for d in resp.data], np.float32))))
            self._save()  # after every batch: a rate limit later in the run loses nothing
        if not texts:
            return np.zeros((0, self.dim or 0), np.float32)
        out = np.vstack([self._cache[t] for t in texts])
        self.dim = out.shape[1]
        return out

    def _save(self):
        os.makedirs(self.CACHE_DIR, exist_ok=True)
        tmp = self._cache_file[: -len(".npz")] + ".tmp.npz"
        np.savez(tmp, texts=np.array(list(self._cache)), vecs=np.vstack(list(self._cache.values())))
        os.replace(tmp, self._cache_file)


_EMBEDDER = None


def get_embedder(verbose: bool = True):
    """Return the embedding model ragkit.toml names (made once, then reused)."""
    global _EMBEDDER
    if _EMBEDDER is not None:
        return _EMBEDDER

    e = _section(_config(), "embedding")
    if e["type"] == "api":
        emb, how = APIEmbedder(e["base_url"], e["model"], e.get("api_key_env", "")), "API"
    else:
        try:
            emb = FastEmbedEmbedder(e["model"])
        except Exception as err:
            raise SystemExit(
                f"[ragkit] fastembed could not load {e['model']!r} ({err}). Run `uv add fastembed`, "
                f"and check the model name in {CONFIG_FILE}"
            ) from err
        how = "fastembed, on this machine"
    if verbose:
        print(f"[ragkit] embedder: {emb.model_name} ({how}, from {CONFIG_FILE})", file=sys.stderr)
    _EMBEDDER = emb
    return emb


# ---------------------------------------------------------------------------
# Similarity helpers
# ---------------------------------------------------------------------------

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity of two 1-D vectors."""
    a = np.asarray(a, dtype=np.float32)
    b = np.asarray(b, dtype=np.float32)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def top_k(query_vec: np.ndarray, matrix: np.ndarray, k: int = 5) -> list[tuple[int, float]]:
    """
    Brute-force nearest neighbours. Returns [(row_index, score), ...] sorted by
    descending score. Assumes rows of `matrix` and `query_vec` are normalized
    (so a dot product is cosine similarity).
    """
    query_vec = np.asarray(query_vec, dtype=np.float32).ravel()
    scores = matrix @ query_vec
    k = min(k, len(scores))
    idx = np.argpartition(-scores, k - 1)[:k]
    idx = idx[np.argsort(-scores[idx])]
    return [(int(i), float(scores[i])) for i in idx]


# ---------------------------------------------------------------------------
# LLMs (for the generation half of RAG)
# ---------------------------------------------------------------------------

class APILLM:
    """Any chat model behind an OpenAI-compatible API (Gemini, OpenAI, Claude, Ollama, ...)."""

    def __init__(self, base_url: str, model: str, key_env: str = ""):
        self.base_url, self.model, self.key_env = base_url, model, key_env
        self.client = _openai_client(base_url, key_env)
        self.name = model

    def generate(self, prompt: str, system: str | None = None) -> str:
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        resp = _api_call(lambda: self.client.chat.completions.create(model=self.model, messages=messages),
                         self.model, self.base_url, self.key_env)
        return (resp.choices[0].message.content or "").strip()


class CLILLM:
    """
    Any command-line app that answers one prompt and exits, e.g. `claude -p "..."`.
    Runs: command [prompt_arg] "<system>\n\n<prompt>" and returns what it prints.
    It runs in an empty temporary folder, so an app with file tools cannot read
    the lab's documents and answer from them instead of from the prompt.
    """

    def __init__(self, command: str, prompt_arg: str = ""):
        self.argv = shlex.split(command)
        exe = shutil.which(self.argv[0]) if self.argv else None
        if not exe:
            raise SystemExit(f"[ragkit] `{command}` not found: install the app, or fix command in {CONFIG_FILE}")
        self.argv[0] = exe  # the full path also finds Windows .cmd launchers
        self.prompt_arg, self.name = prompt_arg, command

    def generate(self, prompt: str, system: str | None = None) -> str:
        text = f"{system}\n\n{prompt}" if system else prompt
        cmd = self.argv + ([self.prompt_arg] if self.prompt_arg else []) + [text]
        try:
            with tempfile.TemporaryDirectory() as empty:
                out = subprocess.run(cmd, capture_output=True, encoding="utf-8", timeout=300,
                                     stdin=subprocess.DEVNULL, cwd=empty)
        except subprocess.TimeoutExpired as e:
            raise SystemExit(f"[ragkit] `{self.name}` timed out after {e.timeout}s") from e
        if out.returncode != 0:
            detail = (out.stderr or out.stdout).strip()[-300:] or f"exit code {out.returncode}"
            raise SystemExit(f"[ragkit] `{self.name}` failed ({detail}). Run it once on its own to sign in")
        return out.stdout.strip()


_LLM = None


def get_llm(verbose: bool = True):
    """Return the LLM ragkit.toml names (made once, then reused)."""
    global _LLM
    if _LLM is not None:
        return _LLM

    c = _section(_config(), "llm")
    if c["type"] == "api":
        _LLM, how = APILLM(c["base_url"], c["model"], c.get("api_key_env", "")), "API"
    else:
        _LLM, how = CLILLM(c["command"], c.get("prompt_arg", "")), "command-line app"
    if verbose:
        print(f"[ragkit] llm: {_LLM.name} ({how}, from {CONFIG_FILE})", file=sys.stderr)
    return _LLM


# ---------------------------------------------------------------------------
# Reranker (used in the "better retrieval" lab)
# ---------------------------------------------------------------------------

class FastEmbedReranker:
    """Cross-encoder reranker via fastembed (ONNX, no PyTorch)."""

    def __init__(self, model_name: str | None = None):
        from fastembed.rerank.cross_encoder import TextCrossEncoder  # lazy import

        self.model_name = model_name or "Xenova/ms-marco-MiniLM-L-6-v2"
        self._model = TextCrossEncoder(model_name=self.model_name)

    def scores(self, query: str, documents: list[str]) -> list[float]:
        return [float(s) for s in self._model.rerank(query, documents)]


def get_reranker(model_name: str | None = None, verbose: bool = True):
    """
    Return a cross-encoder reranker running on your machine via fastembed:
    model_name if given, else the model in ragkit.toml's [reranker] section,
    else the MS MARCO MiniLM cross-encoder.
    """
    cfg = _config()
    from_file = not model_name and "reranker" in cfg
    try:
        rr = FastEmbedReranker(model_name or cfg.get("reranker", {}).get("model"))
    except Exception as e:
        raise SystemExit(
            f"[ragkit] fastembed could not load the reranker ({e}). Run `uv add fastembed`"
            + (f", and check the model name in {CONFIG_FILE}" if from_file else "")
        ) from e
    if verbose:
        source = f", from {CONFIG_FILE}" if from_file else ""
        print(f"[ragkit] reranker: {rr.model_name} (fastembed, on this machine{source})", file=sys.stderr)
    return rr


# ---------------------------------------------------------------------------
# Chunking (Module 2 builds these by hand; later labs reuse this helper)
# ---------------------------------------------------------------------------

def chunk_document(text: str, size: int = 1200, overlap: int = 180) -> list[str]:
    """
    Recursive-character chunking: split on the largest natural boundary that
    keeps pieces under `size` (paragraphs -> lines -> sentences -> words), then
    add `overlap` characters from the previous chunk. Sizes are in characters
    (~4 chars per token).

    The default size (1200 chars ~= 300 tokens) is intentionally SMALLER than
    the ~1600-2000 chars (~400-512 tokens) recommended for real documents,
    because the sample-corpus documents are short and we want each to split
    into a few chunks for the demos. On real documents, prefer the larger size.
    """
    separators = ["\n\n", "\n", ". ", " "]

    def split(t: str, seps: list[str]) -> list[str]:
        if len(t) <= size or not seps:
            return [t]
        sep, rest = seps[0], seps[1:]
        parts = t.split(sep)
        out, buf = [], []
        buflen = 0
        for part in parts:
            add = len(part) + (len(sep) if buf else 0)
            if buf and buflen + add > size:
                out.append(sep.join(buf))       # rejoin with sep, no trailing sep
                buf, buflen = [], 0
            if len(part) > size:                # a single part too big: go finer
                if buf:
                    out.append(sep.join(buf))
                    buf, buflen = [], 0
                out.extend(split(part, rest))
            else:
                buf.append(part)
                buflen += add
        if buf:
            out.append(sep.join(buf))
        return out

    raw = [c.strip() for c in split(text, separators) if c.strip()]
    chunks = []
    for i, c in enumerate(raw):
        if i > 0 and overlap:
            c = raw[i - 1][-overlap:] + " " + c
        chunks.append(c)
    return chunks


def chunk_corpus(docs: list[dict] | None = None, size: int = 1200, overlap: int = 180) -> list[dict]:
    """
    Chunk every document in the corpus. Returns a list of chunk dicts:
    {id, source, title, pos, text} — carrying metadata for citations/filtering.
    """
    docs = docs if docs is not None else load_corpus()
    out = []
    for d in docs:
        pieces = chunk_document(d["text"], size=size, overlap=overlap)
        for pos, text in enumerate(pieces):
            out.append(
                {
                    "id": f"{d['id']}#{pos}",
                    "source": d["id"],
                    "title": d["title"],
                    "pos": pos,
                    "text": text,
                }
            )
    return out


# ---------------------------------------------------------------------------
# Tiny corpus loader used by several labs
# ---------------------------------------------------------------------------

def load_corpus(path: str | None = None) -> list[dict]:
    """
    Load the sample corpus (one dict per document: {id, title, text}).
    Defaults to data/corpus/*.md relative to this file.
    """
    import glob

    if path is None:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "data", "corpus")
    docs = []
    for fp in sorted(glob.glob(os.path.join(path, "*.md"))):
        with open(fp, encoding="utf-8") as fh:
            text = fh.read()
        title = os.path.splitext(os.path.basename(fp))[0]
        first = text.strip().splitlines()[0] if text.strip() else title
        docs.append(
            {
                "id": os.path.basename(fp),
                "title": first.lstrip("# ").strip() or title,
                "text": text,
            }
        )
    return docs


if __name__ == "__main__":
    # Quick self-test: `uv run python ragkit.py`
    emb = get_embedder()
    m = emb.encode(["the cat sat on the mat", "a kitten rests on a rug", "quantum field theory"])
    print("embedding matrix shape:", m.shape)
    print("cat vs kitten :", round(cosine_sim(m[0], m[1]), 3))
    print("cat vs quantum:", round(cosine_sim(m[0], m[2]), 3))
    print("llm backend   :", get_llm().name)
