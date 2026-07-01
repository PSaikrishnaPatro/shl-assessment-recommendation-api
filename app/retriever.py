"""
Retrieval layer — loads the SHL catalog, builds sentence embeddings once at
startup, and exposes a search() function that returns the top-K most relevant
assessments for any natural-language query.

Why embeddings?
  A recruiter might say "test for someone who manages people" — there's no
  keyword match to "OPQ" or "personality", but embeddings capture the meaning
  and find the right result anyway.
"""

import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

CATALOG_PATH = Path("data/catalog.json")
MODEL_NAME = "all-MiniLM-L6-v2"  # fast, small, good quality — same family as CareerAI

# ---------------------------------------------------------------------------
# Module-level state (loaded once when the app starts, reused on every request)
# ---------------------------------------------------------------------------
_catalog: list[dict] = []
_embeddings: np.ndarray | None = None
_model: SentenceTransformer | None = None


def _build_search_text(item: dict) -> str:
    """
    Combine all meaningful fields of an assessment into one string for embedding.
    More fields = richer semantic representation = better search results.
    """
    parts = [
        item.get("name", ""),
        item.get("description", ""),
        item.get("test_type_label", ""),
        "remote testing" if item.get("remote_testing") else "",
        "adaptive IRT" if item.get("adaptive_irt") else "",
    ]
    return " | ".join(p for p in parts if p)


def load_catalog() -> None:
    """
    Load catalog JSON and compute embeddings for every assessment.
    Called once at FastAPI startup — takes ~5 seconds the first time
    (model download), then instant on subsequent runs.
    """
    global _catalog, _embeddings, _model

    print("Loading SHL catalog...")
    _catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    print(f"  {len(_catalog)} assessments loaded.")

    print(f"Loading embedding model ({MODEL_NAME})...")
    _model = SentenceTransformer(MODEL_NAME)

    # Build a list of search strings, one per assessment
    texts = [_build_search_text(item) for item in _catalog]

    print("Computing embeddings for catalog...")
    _embeddings = _model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    # Shape: (num_assessments, embedding_dim)
    print(f"  Embeddings shape: {_embeddings.shape}")
    print("Retriever ready.")


def search(query: str, top_k: int = 10) -> list[dict]:
    """
    Given a natural-language query, return the top_k most relevant assessments.

    How it works:
      1. Embed the query using the same model used for the catalog.
      2. Compute cosine similarity between query and every catalog embedding.
      3. Return the top_k highest-scoring assessments with their scores.

    Args:
        query:  The recruiter's hiring need as a string.
        top_k:  Max number of results to return (capped at 10 per spec).

    Returns:
        List of assessment dicts, sorted by relevance (highest first),
        each with an added "score" field (0–1 float).
    """
    if _model is None or _embeddings is None:
        raise RuntimeError("Retriever not loaded. Call load_catalog() first.")

    top_k = min(top_k, 10)  # hard cap per assignment spec

    # Embed the query
    query_vec = _model.encode([query], convert_to_numpy=True)[0]  # shape: (dim,)

    # Cosine similarity = dot product of unit vectors
    # Normalise both sides so we're doing cos sim not dot product
    catalog_norms = np.linalg.norm(_embeddings, axis=1, keepdims=True)
    query_norm = np.linalg.norm(query_vec)

    # Avoid division by zero
    catalog_unit = _embeddings / np.maximum(catalog_norms, 1e-10)
    query_unit = query_vec / max(query_norm, 1e-10)

    scores = catalog_unit @ query_unit  # shape: (num_assessments,)

    # Get indices of top_k highest scores
    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []
    for idx in top_indices:
        item = dict(_catalog[idx])  # copy so we don't mutate the original
        item["score"] = float(scores[idx])
        results.append(item)

    return results


def get_by_name(name: str) -> dict | None:
    """
    Find an assessment by exact or partial name match.
    Used for comparison queries like 'what is the difference between OPQ and GSA?'
    """
    name_lower = name.lower()
    # Try exact match first
    for item in _catalog:
        if item["name"].lower() == name_lower:
            return item
    # Fall back to partial match
    for item in _catalog:
        if name_lower in item["name"].lower():
            return item
    return None


def get_all() -> list[dict]:
    """Return the full catalog (used for comparison and context injection)."""
    return _catalog
