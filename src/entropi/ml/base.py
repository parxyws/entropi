"""
Base Abstract Class for Sentence Transformer Models.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Any, Optional, Union

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer


class BaseSentenceModel(ABC):
    """Abstract base class for all dedicated sentence classification models."""

    def __init__(
        self,
        model_name: str,
        max_seq_length: int,
        query_prefix: str = "",
        passage_prefix: str = "",
    ):
        self.model_name = model_name
        self.max_seq_length = max_seq_length
        self.query_prefix = query_prefix
        self.passage_prefix = passage_prefix

        self.model = SentenceTransformer(model_name)
        if hasattr(self.model, "max_seq_length") and max_seq_length:
            self.model.max_seq_length = max_seq_length

    def encode_passages(self, texts: List[str]) -> np.ndarray:
        """Encode reference passages/keywords using passage_prefix if applicable."""
        formatted = [f"{self.passage_prefix}{t}" for t in texts]
        vecs = self.model.encode(formatted, show_progress_bar=False)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return vecs / norms

    def encode_queries(self, texts: List[str]) -> np.ndarray:
        """Encode input titles/abstracts using query_prefix if applicable."""
        formatted = [f"{self.query_prefix}{t}" for t in texts]
        vecs = self.model.encode(formatted, show_progress_bar=False)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return vecs / norms

    def compute_field_centroids(
        self, field_descriptions: Dict[str, Union[str, List[str]]]
    ) -> Tuple[List[str], np.ndarray]:
        """Compute normalized centroid vector per field category (Option A)."""
        field_names = list(field_descriptions.keys())
        centroids = []

        for name, desc in field_descriptions.items():
            if isinstance(desc, list):
                kw_vecs = self.encode_passages(desc)
                centroid = np.mean(kw_vecs, axis=0)
            else:
                words = [w.strip() for w in desc.replace(",", " ").split() if len(w.strip()) > 2]
                if len(words) > 5:
                    kw_vecs = self.encode_passages(words)
                    centroid = np.mean(kw_vecs, axis=0)
                else:
                    vec = self.encode_passages([desc])
                    centroid = vec[0]

            norm = np.linalg.norm(centroid)
            if norm > 0:
                centroid = centroid / norm
            centroids.append(centroid)

        return field_names, np.array(centroids)

    def classify(
        self,
        texts: List[str],
        field_names: List[str],
        field_centroids: np.ndarray,
        confidence_threshold: float = 0.20,
        gap_threshold: float = 0.03,
    ) -> List[Dict[str, Any]]:
        """Classify input texts against pre-computed field centroids."""
        query_embeddings = self.encode_queries(texts)
        sims = cosine_similarity(query_embeddings, field_centroids)

        results = []
        for i, row in enumerate(sims):
            top_idx = np.argsort(row)[::-1]
            best_cat = field_names[top_idx[0]]
            best_score = float(row[top_idx[0]])
            alt_cat = field_names[top_idx[1]]
            alt_score = float(row[top_idx[1]])
            gap = best_score - alt_score

            if best_score < confidence_threshold:
                status = "uncategorized"
                reason = f"low confidence ({best_score:.3f} < {confidence_threshold})"
            elif gap < gap_threshold:
                status = "ambiguous"
                reason = f"close match between {best_cat} ({best_score:.3f}) and {alt_cat} ({alt_score:.3f}), gap={gap:.3f}"
            else:
                status = "clear"
                reason = ""

            results.append({
                "category": best_cat,
                "status": status,
                "confidence_score": round(best_score, 4),
                "alt_category": alt_cat,
                "alt_score": round(alt_score, 4),
                "gap": round(gap, 4),
                "reason": reason,
                "model_version": self.model_name,
            })

        return results
