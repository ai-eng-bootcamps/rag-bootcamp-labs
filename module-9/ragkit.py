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
Modules 0-8: an [llm], [embedding] and/or [reranker] table, as the lab needs. Any
provider with an OpenAI-compatible API works (Gemini, OpenAI, Claude, Ollama,
...). The API key goes in ragkit.local.toml (api_key = "..."), which git
ignores: next to this file, or once in the folder above it (your
rag-bootcamp-labs folder), shared by every module.
    [llm]
    type = "api"                  base_url = "...", model = "..."
    type = "cli"                  command = "app --flags", prompt_arg = "-p" (or "")
                                  runs: command prompt_arg "<system + prompt>"
    [embedding]
    type = "api"                  model = "..."; base_url defaults to [llm]'s
    type = "fastembed"            model = "...", runs on your machine
    [reranker]                    optional; left out means the MS MARCO MiniLM cross-encoder
    type = "fastembed"            model = "...", runs on your machine

Modules 9-10 (until they move to the setup above): plain settings, where a
setting left out means the built-in stand-in.
    embedder   = "offline" | "fastembed"
    llm        = "mock" | "ollama" | "claude" | "claude-cli" | "bedrock"
    reranker   = "offline" | "fastembed"
    cli_app    = "..."      command for a CLI llm option, if not its default
                            (llm = "claude-cli" runs "claude")
"""


from __future__ import annotations

import hashlib
import json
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
LOCAL_FILE = "ragkit.local.toml"  # holds api_key; listed in the labs' .gitignore
CONFIG_CHOICES = {
    "embedder": ("offline", "fastembed"),
    "llm": ("mock", "ollama", "claude", "claude-cli", "bedrock"),
    "reranker": ("offline", "fastembed"),
}
CONFIG_STRINGS = ("cli_app",)  # free-text settings


def _config() -> dict | None:
    """
    The settings in the ragkit.toml next to this file (whatever folder you run
    from), with offline/mock for any legacy key it leaves out, or None when
    there is no such file (then ragkit auto-detects as before).
    """
    try:
        with open(os.path.join(HERE, CONFIG_FILE), "rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError:
        return None
    except tomllib.TOMLDecodeError as e:
        raise SystemExit(f"[ragkit] {CONFIG_FILE} is not valid TOML ({e})") from e
    if isinstance(data.get("llm"), dict) or "embedding" in data or isinstance(data.get("reranker"), dict):
        return _model_config(data)
    cfg = {"embedder": "offline", "llm": "mock", "reranker": "offline", "cli_app": None}
    for key, value in data.items():
        if key in CONFIG_STRINGS:
            if not isinstance(value, str) or not value.strip():
                raise SystemExit(f"[ragkit] {CONFIG_FILE}: {key} must be a non-empty string")
            cfg[key] = value.strip()
            continue
        if key not in CONFIG_CHOICES:
            raise SystemExit(f"[ragkit] {CONFIG_FILE}: unknown key {key!r}; use embedder, llm, reranker or cli_app")
        if value not in CONFIG_CHOICES[key]:
            choices = ", ".join(f'"{c}"' for c in CONFIG_CHOICES[key])
            raise SystemExit(f"[ragkit] {CONFIG_FILE}: unknown {key} = {value!r}; use one of {choices}")
        cfg[key] = value
    return cfg


MODEL_TYPES = {"llm": ("api", "cli"), "embedding": ("api", "fastembed"), "reranker": ("fastembed",)}
MODEL_KEYS = {
    ("llm", "api"): ("base_url", "model"),
    ("llm", "cli"): ("command", "prompt_arg"),
    ("embedding", "api"): ("model", "base_url"),
    ("embedding", "fastembed"): ("model",),
    ("reranker", "fastembed"): ("model",),
}
OPTIONAL_KEYS = {"prompt_arg", "base_url"}  # prompt_arg may be ""; embedding base_url defaults to [llm]'s


def _model_config(data: dict) -> dict:
    """
    Validate the [llm] / [embedding] / [reranker] layout; returns {"layout": "model", "llm": {...},
    "embedding": {...}} with only the sections the file has (a lab may need one).
    """
    if "api_key" in data or any(isinstance(t, dict) and "api_key" in t for t in data.values()):
        raise SystemExit(f"[ragkit] api_key goes in {LOCAL_FILE}, not {CONFIG_FILE}, so git never commits it; see the lab's Setup")
    unknown = set(data) - set(MODEL_TYPES)
    if unknown:
        raise SystemExit(f"[ragkit] {CONFIG_FILE}: unknown setting {sorted(unknown)[0]!r}; use the [llm], [embedding] and [reranker] sections")
    cfg = {"layout": "model"}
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
    emb = cfg.get("embedding", {})
    if emb.get("type") == "api" and not emb.get("base_url"):
        if cfg.get("llm", {}).get("type") != "api":
            raise SystemExit(f'[ragkit] {CONFIG_FILE}: [embedding] type = "api" needs base_url = "..." when the LLM is not an API')
        emb["base_url"] = cfg["llm"]["base_url"]
    return cfg


def _section(cfg: dict, section: str) -> dict:
    if section not in cfg:
        raise SystemExit(f"[ragkit] {CONFIG_FILE} has no [{section}] section; see the lab's Setup")
    return cfg[section]


def _api_key(base_url: str) -> str:
    """
    The api_key from ragkit.local.toml, next to this file or in the folder above
    (rag-bootcamp-labs, so one file serves every module). The first file holding
    a real key wins. A server on this machine (Ollama) may need none.
    """
    found = []
    for path in (os.path.join(HERE, LOCAL_FILE), os.path.join(os.path.dirname(HERE), LOCAL_FILE)):
        try:
            with open(path, "rb") as fh:
                raw = fh.read()
        except FileNotFoundError:
            continue
        found.append(path)
        try:  # Windows PowerShell 5.1 `>` writes UTF-16; Notepad may add a UTF-8 BOM
            text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")
            key = tomllib.loads(text).get("api_key", "")
        except UnicodeDecodeError as e:
            raise SystemExit(f"[ragkit] {path} is not a text file ragkit can read: save it as UTF-8") from e
        except tomllib.TOMLDecodeError as e:
            raise SystemExit(f'[ragkit] {path} is not valid TOML ({e}). It should hold one line: api_key = "your-key"') from e
        if isinstance(key, str) and key.strip() and key.strip() != "paste-your-key-here":
            return key.strip()
    if re.match(r"https?://(localhost|127\.0\.0\.1)[:/]", base_url):
        return "none"
    if found:
        raise SystemExit(f'[ragkit] no API key in {" or ".join(found)}: it should hold api_key = "your-key" '
                         "with your real key (see the lab's Setup)")
    raise SystemExit(
        f'[ragkit] no API key: create {LOCAL_FILE} in your rag-bootcamp-labs folder holding api_key = "your-key" '
        "(see the lab's Setup)"
    )


def _openai_client(base_url: str):
    try:
        from openai import OpenAI  # lazy import
    except ImportError as e:
        raise SystemExit("[ragkit] the openai package is missing: run `uv sync` in the lab folder") from e
    return OpenAI(base_url=base_url, api_key=_api_key(base_url), timeout=60, max_retries=2)


def _api_call(fn, model: str, base_url: str):
    """Run one API request; turn the usual failures into a one-line fix."""
    import openai

    try:
        return fn()
    except (openai.AuthenticationError, openai.PermissionDeniedError) as e:
        raise SystemExit(f"[ragkit] the API rejected your key ({e.status_code}): check api_key in {LOCAL_FILE}") from e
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
        if "api key" in str(e).lower():  # Gemini answers a bad key with 400
            raise SystemExit(f"[ragkit] the API rejected your key: check api_key in {LOCAL_FILE}") from e
        raise SystemExit(f"[ragkit] {model} request failed ({e.status_code}): {str(e)[:300]}") from e


# ---------------------------------------------------------------------------
# Embedders
# ---------------------------------------------------------------------------

# Default embedding model: BAAI/bge-small-en-v1.5 (~130 MB, 384 dims). A modern,
# widely used sentence-transformers model that is clearly stronger than the older
# all-MiniLM-L6-v2 (~90 MB) while staying small and fast on a laptop. The name
# works with both sentence-transformers and fastembed. Bigger/better upgrade
# (still free/local): "BAAI/bge-base-en-v1.5" (~440 MB, 768 dims). Note: some
# popular models (e.g. nomic-embed-text, Qwen3-Embedding) need trust_remote_code
# or query/document prompts that ragkit does not add, so they are not drop-in here.
DEFAULT_EMBED_MODEL = os.environ.get("RAGKIT_EMBED_MODEL", "BAAI/bge-small-en-v1.5")

# Optional reranker-model override. Leave unset to let each reranker use its own
# default (sentence-transformers: "cross-encoder/ms-marco-MiniLM-L-6-v2";
# fastembed: "Xenova/ms-marco-MiniLM-L-6-v2" — same model, ~80 MB).
RERANK_MODEL_OVERRIDE = os.environ.get("RAGKIT_RERANK_MODEL")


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
    Real semantic embeddings via `fastembed` (Qdrant) — a lighter, torch-free
    ALTERNATIVE to sentence-transformers. get_embedder() prefers
    sentence-transformers (the industry standard) and falls back to this when it
    is the only one installed. Uses ONNX, so it installs small and runs fast.
    """

    def __init__(self, model_name: str = DEFAULT_EMBED_MODEL):
        from fastembed import TextEmbedding  # lazy import

        self.model_name = model_name
        self._model = TextEmbedding(model_name=model_name)
        # embed one probe to learn the dimension
        probe = next(iter(self._model.embed(["probe"])))
        self.dim = int(np.asarray(probe).shape[-1])

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        vecs = list(self._model.embed(list(texts)))
        return _l2_normalize(np.asarray(vecs, dtype=np.float32))


class SentenceTransformerEmbedder:
    """Real semantic embeddings via the `sentence-transformers` library (uses PyTorch)."""

    def __init__(self, model_name: str = DEFAULT_EMBED_MODEL):
        from sentence_transformers import SentenceTransformer  # lazy import

        self.model_name = model_name
        self._model = SentenceTransformer(model_name)
        self.dim = self._model.get_embedding_dimension()

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        vecs = self._model.encode(
            list(texts), normalize_embeddings=True, show_progress_bar=False
        )
        return np.asarray(vecs, dtype=np.float32)


class APIEmbedder:
    """
    Embeddings from any OpenAI-compatible API (Gemini, OpenAI, Ollama, ...).
    Every vector is saved in .ragkit_cache/ (next to this file) as soon as it
    arrives, so a re-run only sends texts it has not embedded before: free tiers
    limit how many texts you embed per minute.
    """

    BATCH = 50  # texts per request
    CACHE_DIR = os.path.join(HERE, ".ragkit_cache")

    def __init__(self, base_url: str, model: str):
        self.base_url, self.model_name = base_url, model
        self.client = _openai_client(base_url)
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
                             self.model_name, self.base_url)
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


class HashingEmbedder:
    """
    OFFLINE fallback embedder — a "bag of hashed words" vector.

    IMPORTANT: this is a LEXICAL trick, not a semantic model. It maps each word
    to a bucket by hashing, so texts that share the *same words* look similar,
    but true synonyms ("car" vs "automobile") do NOT. It exists so the labs run
    with zero downloads and can be smoke-tested. For real semantic search,
    install sentence-transformers (see this lab's instructions.md).
    """

    # Common English words carry little meaning and, worse, cause spurious
    # "similarity" between unrelated sentences that merely share them. Dropping
    # them makes the offline stand-in less misleading (it is still not semantic).
    STOPWORDS = frozenset(
        "a an the of to in on at is are am be was were do does did i you it we they "
        "and or but for with without no not this that these those my your our their "
        "what how when where why who which as by from into out up down over under "
        "can could should would will may might have has had".split()
    )

    def __init__(self, dim: int = 384):
        self.dim = dim
        self.model_name = f"offline-hashing-{dim}d"

    def _tokens(self, text: str) -> list[str]:
        return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in self.STOPWORDS]

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        rows = []
        for text in texts:
            v = np.zeros(self.dim, dtype=np.float32)
            for tok in self._tokens(text):
                h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
                v[h % self.dim] += 1.0
                # a few char-trigrams add a little fuzziness (small weight)
                for i in range(len(tok) - 2):
                    tri = tok[i : i + 3]
                    hh = int(hashlib.md5(tri.encode()).hexdigest(), 16)
                    v[hh % self.dim] += 0.15
            rows.append(v)
        return _l2_normalize(np.vstack(rows)) if rows else np.zeros((0, self.dim), np.float32)


_EMBEDDER = None


def get_embedder(model_name: str | None = None, verbose: bool = True):
    """
    Return a cached embedder: the embedding model ragkit.toml names. Without a
    ragkit.toml, a local model if one loads, else the stand-in HashingEmbedder.
    """
    global _EMBEDDER
    if _EMBEDDER is not None and model_name is None:
        return _EMBEDDER

    name = model_name or DEFAULT_EMBED_MODEL
    explicit = bool(model_name or os.environ.get("RAGKIT_EMBED_MODEL"))
    errors = []
    emb = None
    cfg = _config()
    if os.environ.get("RAGKIT_OFFLINE") == "1":
        emb = HashingEmbedder()
        if verbose:
            print(f"[ragkit] embedder: {emb.model_name} (RAGKIT_OFFLINE=1)", file=sys.stderr)
    elif cfg is not None and cfg.get("layout") == "model":
        e = _section(cfg, "embedding")
        if e["type"] == "api":
            emb, how = APIEmbedder(e["base_url"], e["model"]), "API"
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
    elif cfg is not None:
        if cfg["embedder"] == "fastembed":
            try:
                emb = FastEmbedEmbedder(name)
            except Exception as e:
                raise SystemExit(
                    f"[ragkit] fastembed could not load {name!r} ({e}). Run `uv add fastembed`, "
                    f'or set embedder = "offline" in {CONFIG_FILE}'
                ) from e
        else:
            emb = HashingEmbedder()
        if verbose:
            print(f"[ragkit] embedder: {emb.model_name} (from {CONFIG_FILE})", file=sys.stderr)
    else:
        # Prefer sentence-transformers (the industry standard). Fall back to
        # fastembed (a lighter, torch-free alternative), then to the offline
        # hashing embedder so labs always run even with no models available.
        for backend in (SentenceTransformerEmbedder, FastEmbedEmbedder):
            try:
                emb = backend(name)
                if verbose:
                    print(
                        f"[ragkit] embedder: {name} via {backend.__name__} (dim={emb.dim})",
                        file=sys.stderr,
                    )
                break
            except Exception as e:
                errors.append(f"{backend.__name__}: {e}")
        if emb is None and explicit:
            raise RuntimeError(
                f"[ragkit] could not load embedding model {name!r} ({'; '.join(errors)})"
            )
        if emb is None:
            emb = HashingEmbedder()
            if verbose:
                print(
                    "[ragkit] no embedding model available (library missing or "
                    f"download blocked); using {emb.model_name}. Install "
                    "sentence-transformers for real semantic search — see instructions.md.",
                    file=sys.stderr,
                )
    if model_name is None:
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

class MockLLM:
    """
    No real model. Echoes the prompt so retrieval-only labs run with zero setup.
    Great for inspecting exactly what you send to a model.
    """

    name = "mock"

    def __init__(self, chosen: bool = False):
        # chosen: picked in ragkit.toml, so say that rather than "No LLM found".
        self.intro = (
            f"Stand-in LLM, not a real model (set llm in {CONFIG_FILE} to use one)." if chosen else
            "No LLM found (install Ollama or set ANTHROPIC_API_KEY for real answers — see instructions.md)."
        )

    def generate(self, prompt: str, system: str | None = None) -> str:
        return (
            f"[MockLLM] {self.intro} Here is the prompt that WOULD be sent to the model:\n\n"
            + (f"SYSTEM:\n{system}\n\n" if system else "")
            + f"PROMPT:\n{prompt}"
        )


class OllamaLLM:
    """
    Free, local generation via Ollama (https://ollama.com). Run once:
        ollama pull gemma3:1b      # or gemma3:270m, llama3.2:1b, qwen2.5:1.5b
    Then Ollama serves a simple local HTTP API on http://localhost:11434.
    """

    def __init__(self, model: str | None = None, host: str | None = None):
        # gemma3:1b is ~815 MB and runs on a modest laptop. Even smaller:
        # gemma3:270m (~292 MB). Alternatives: llama3.2:1b, qwen2.5:1.5b.
        self.model = model or os.environ.get("RAGKIT_OLLAMA_MODEL", "gemma3:1b")
        self.host = (host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.name = f"ollama:{self.model}"

    def generate(self, prompt: str, system: str | None = None) -> str:
        import urllib.error
        import urllib.request

        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system or "",
            "stream": False,
        }
        req = urllib.request.Request(
            f"{self.host}/api/generate",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read())["response"].strip()
        except urllib.error.URLError as e:  # server down (or model missing: HTTP 404)
            from_file = os.path.exists(CONFIG_FILE) and not os.environ.get("RAGKIT_LLM")
            undo = f'set llm = "mock" in {CONFIG_FILE}' if from_file else "drop RAGKIT_LLM=ollama"
            raise SystemExit(
                f"[ragkit] Ollama request to {self.host} failed ({e.reason}). Start Ollama "
                f"(`ollama serve`) and pull the model (`ollama pull {self.model}`), or {undo} "
                "to run offline."
            ) from e


class AnthropicLLM:
    """
    OPTIONAL upgrade - NOT required for this bootcamp. Uses Claude (paid, no
    model download) via the Anthropic API or, with bedrock=True, Amazon Bedrock.
      Claude API: uv add anthropic; set ANTHROPIC_API_KEY or run `ant auth login`.
      Bedrock:    uv add "anthropic[bedrock]"; AWS credentials and AWS_REGION.
    Model: RAGKIT_CLAUDE_MODEL (default claude-haiku-5-5).
    """

    def __init__(self, bedrock: bool = False):
        model = os.environ.get("RAGKIT_CLAUDE_MODEL", "claude-haiku-5-5")
        if bedrock:
            self.hint = 'uv add "anthropic[bedrock]", configure AWS credentials, set AWS_REGION'
        else:
            self.hint = "uv add anthropic, then set ANTHROPIC_API_KEY or run `ant auth login`"
        try:
            import anthropic  # lazy import

            if bedrock:
                region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")
                if not region:
                    raise RuntimeError("no AWS region set")
                if not model.startswith("anthropic."):
                    model = "anthropic." + model
                self.client = anthropic.AnthropicBedrockMantle(aws_region=region)
            else:
                self.client = anthropic.Anthropic()
        except Exception as e:
            raise SystemExit(f"[ragkit] Claude API unavailable ({e}). {self.hint}") from e
        self.model = model
        self.name = f"{'bedrock' if bedrock else 'claude'}:{model}"

    def generate(self, prompt: str, system: str | None = None) -> str:
        try:
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=4096,  # thinking shares this budget; keep it roomy
                output_config={"effort": "low"},  # short grounded answers
                system=system or "",
                messages=[{"role": "user", "content": prompt}],
            )
        except Exception as e:  # missing or bad credentials only surface here, on the first call
            raise SystemExit(f"[ragkit] Claude request failed ({e}). {self.hint}") from e
        if resp.stop_reason == "refusal":
            category = resp.stop_details.category if resp.stop_details else None
            return f"[ragkit] model declined: {category or 'no category given'}"
        return "".join(b.text for b in resp.content if b.type == "text").strip()


class ClaudeCLILLM:
    """
    OPTIONAL upgrade - NOT required for this bootcamp. Uses Claude through the
    Claude Code CLI (`claude -p`), billed to your Claude subscription (Pro/Max)
    instead of API credits: install Claude Code, run `claude` once to log in.
    Model: RAGKIT_CLAUDE_MODEL as a CLI alias (haiku, sonnet, opus) or full ID.
    command: the program that starts Claude Code, a name on PATH or a full path
    (cli_app in ragkit.toml, or RAGKIT_CLI_APP; default claude).
    """

    def __init__(self, command: str = "claude"):
        self.hint = (f"Install (or update) Claude Code, then run `{command}` once to log in; "
                     f"if it starts under another name, set cli_app in {CONFIG_FILE}")
        self.exe = shutil.which(command)
        if not self.exe:
            raise SystemExit(f"[ragkit] Claude Code CLI unavailable (`{command}` not found on PATH). {self.hint}")
        self.model = os.environ.get("RAGKIT_CLAUDE_MODEL", "haiku")
        self.name = f"claude-cli:{self.model}" + (f" via {command}" if command != "claude" else "")

    def generate(self, prompt: str, system: str | None = None) -> str:
        # --tools "" turns off the CLI's tools. --safe-mode skips your CLAUDE.md
        # files, hooks, plugins and MCP servers but keeps your login. Always pass
        # --system-prompt: without it the CLI uses its own coding-agent prompt.
        # The prompt goes on stdin.
        cmd = [self.exe, "-p", "--model", self.model, "--tools", "", "--safe-mode",
               "--no-session-persistence", "--system-prompt", system or ""]
        try:
            out = subprocess.run(cmd, input=prompt, capture_output=True, encoding="utf-8", timeout=300)
        except subprocess.TimeoutExpired as e:
            raise SystemExit(f"[ragkit] Claude Code CLI timed out after {e.timeout}s") from e
        if out.returncode != 0:
            detail = (out.stderr or out.stdout).strip()[-300:] or f"exit code {out.returncode}"
            raise SystemExit(f"[ragkit] Claude Code CLI failed ({detail}). {self.hint}")
        return out.stdout.strip()


class APILLM:
    """Any chat model behind an OpenAI-compatible API (Gemini, OpenAI, Claude, Ollama, ...)."""

    def __init__(self, base_url: str, model: str):
        self.base_url, self.model = base_url, model
        self.client = _openai_client(base_url)
        self.name = model

    def generate(self, prompt: str, system: str | None = None) -> str:
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        resp = _api_call(lambda: self.client.chat.completions.create(model=self.model, messages=messages),
                         self.model, self.base_url)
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
    """
    Return a cached LLM: the one ragkit.toml names. Without a ragkit.toml,
    Ollama if a server is reachable, else Claude if an Anthropic API key is set,
    else the stand-in MockLLM.
    """
    global _LLM
    if _LLM is not None:
        return _LLM

    cfg = _config()
    choice = os.environ.get("RAGKIT_LLM", "").lower()
    if not choice and os.environ.get("RAGKIT_OFFLINE") == "1":
        choice = "mock"
    if not choice and cfg is not None and cfg.get("layout") == "model":
        c = _section(cfg, "llm")
        if c["type"] == "api":
            _LLM, how = APILLM(c["base_url"], c["model"]), "API"
        else:
            _LLM, how = CLILLM(c["command"], c.get("prompt_arg", "")), "command-line app"
        if verbose:
            print(f"[ragkit] llm: {_LLM.name} ({how}, from {CONFIG_FILE})", file=sys.stderr)
        return _LLM
    from_file = not choice and cfg is not None
    if from_file:
        choice = cfg["llm"]

    def announce(llm):
        if verbose:
            note = {AnthropicLLM: "paid API", ClaudeCLILLM: "uses your Claude subscription"}.get(type(llm))
            extra = "; ".join(n for n in (note, f"from {CONFIG_FILE}" if from_file else None) if n)
            print(f"[ragkit] llm: {llm.name}" + (f" ({extra})" if extra else ""), file=sys.stderr)
        return llm

    if choice == "mock":
        _LLM = announce(MockLLM(chosen=from_file))
    elif choice in ("claude", "anthropic"):
        _LLM = announce(AnthropicLLM())
    elif choice == "bedrock":
        _LLM = announce(AnthropicLLM(bedrock=True))
    elif choice == "claude-cli":
        command = os.environ.get("RAGKIT_CLI_APP") or (cfg or {}).get("cli_app") or "claude"
        _LLM = announce(ClaudeCLILLM(command))
    elif choice == "ollama":
        _LLM = announce(OllamaLLM())
    elif choice:
        raise ValueError(f"[ragkit] unknown RAGKIT_LLM={choice!r}; use mock, ollama, claude, bedrock or claude-cli")
    else:
        # auto-detect: try Ollama, then Anthropic key, else mock
        if _ollama_up():
            _LLM = announce(OllamaLLM())
        elif os.environ.get("ANTHROPIC_API_KEY"):
            try:
                _LLM = announce(AnthropicLLM())
            except SystemExit as e:  # e.g. anthropic not installed: fall back to mock
                if verbose:
                    print(e, file=sys.stderr)
                _LLM = announce(MockLLM())
        else:
            _LLM = announce(MockLLM())
    return _LLM


def _ollama_up() -> bool:
    import urllib.request

    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    try:
        urllib.request.urlopen(host + "/api/tags", timeout=1.5)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Reranker (used in the "better retrieval" lab)
# ---------------------------------------------------------------------------

class SentenceTransformerReranker:
    """Cross-encoder reranker via sentence-transformers (the industry standard)."""

    def __init__(self, model_name: str | None = None):
        from sentence_transformers import CrossEncoder  # lazy import

        self.model_name = model_name or "cross-encoder/ms-marco-MiniLM-L-6-v2"
        self._model = CrossEncoder(self.model_name)

    def scores(self, query: str, documents: list[str]) -> list[float]:
        pairs = [[query, d] for d in documents]
        return [float(s) for s in self._model.predict(pairs)]


class FastEmbedReranker:
    """Cross-encoder reranker via fastembed (ONNX, no torch) — lighter alternative."""

    def __init__(self, model_name: str | None = None):
        from fastembed.rerank.cross_encoder import TextCrossEncoder  # lazy import

        self.model_name = model_name or "Xenova/ms-marco-MiniLM-L-6-v2"
        self._model = TextCrossEncoder(model_name=self.model_name)

    def scores(self, query: str, documents: list[str]) -> list[float]:
        return [float(s) for s in self._model.rerank(query, documents)]


class LexicalReranker:
    """
    OFFLINE fallback reranker — scores by word overlap between query and doc.
    Not a real cross-encoder, but lets the reranking lab run with no download.
    """

    model_name = "offline-lexical-overlap"

    def scores(self, query: str, documents: list[str]) -> list[float]:
        q = set(re.findall(r"[a-z0-9]+", query.lower()))
        out = []
        for d in documents:
            words = re.findall(r"[a-z0-9]+", d.lower())
            if not words:
                out.append(0.0)
                continue
            hits = sum(1 for w in words if w in q)
            out.append(hits / (len(words) ** 0.5))
        return out


def get_reranker(model_name: str | None = None, verbose: bool = True):
    """
    Return a cross-encoder reranker. With a ragkit.toml in the [llm] / [embedding]
    / [reranker] layout: fastembed runs model_name if given, else the [reranker]
    section's model, else the MS MARCO MiniLM cross-encoder (no fallback). A legacy
    ragkit.toml (Modules 9-10) decides with its reranker key. Without a
    ragkit.toml: sentence-transformers, then fastembed, then the offline lexical
    stand-in.
    """
    name = model_name or RERANK_MODEL_OVERRIDE  # may be None -> the reranker's default
    rr = None
    source = ""
    cfg = _config()
    if os.environ.get("RAGKIT_OFFLINE") == "1":
        rr = LexicalReranker()
    elif cfg is not None and cfg.get("layout") == "model":
        from_file = not model_name and "reranker" in cfg
        try:
            rr = FastEmbedReranker(model_name or cfg.get("reranker", {}).get("model"))
        except Exception as e:
            raise SystemExit(
                f"[ragkit] fastembed could not load the reranker ({e}). Run `uv add fastembed`"
                + (f", and check the model name in {CONFIG_FILE}" if from_file else "")
            ) from e
        source = f" (fastembed, on this machine, from {CONFIG_FILE})" if from_file else " (fastembed, on this machine)"
    elif cfg is not None:
        if cfg["reranker"] == "fastembed":
            try:
                rr = FastEmbedReranker(name)
            except Exception as e:
                raise SystemExit(
                    f"[ragkit] fastembed could not load the reranker ({e}). Run `uv add fastembed`, "
                    f'or set reranker = "offline" in {CONFIG_FILE}'
                ) from e
        else:
            rr = LexicalReranker()
        source = f" (from {CONFIG_FILE})"
    else:
        for backend in (SentenceTransformerReranker, FastEmbedReranker):
            try:
                rr = backend(name)
                break
            except Exception:
                continue
        if rr is None:
            rr = LexicalReranker()
    if verbose:
        print(f"[ragkit] reranker: {rr.model_name}{source}", file=sys.stderr)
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
    if "offline" in emb.model_name:
        print("(offline lexical stand-in — numbers near 0 are expected; install "
              "sentence-transformers for meaningful semantic similarity)")
    print("llm backend   :", get_llm().name)
