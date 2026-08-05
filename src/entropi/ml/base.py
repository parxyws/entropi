"""
Base class for Sentence Transformer classification models.
"""
import logging
from typing import Dict, List, Tuple, Any, Optional, Union

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class BaseSentenceModel:
    """Base class for all dedicated sentence classification models."""

    def __init__(
            self,
            model_name: str,
            max_seq_length: int,
            query_prefix: str = "",
            passage_prefix: str = "",
            batch_size: int = 32,
            device: Optional[str] = None,
    ):
        self.model_name = model_name
        self.max_seq_length = max_seq_length
        self.query_prefix = query_prefix
        self.passage_prefix = passage_prefix
        self.batch_size = batch_size

        if device is None:
            device = self._detect_device()

        logger.info("Loading %s on %s (max_seq=%d, batch=%d)",
                    model_name, device, max_seq_length, batch_size)
        self.model = SentenceTransformer(model_name, device=device)
        if hasattr(self.model, "max_seq_length") and max_seq_length:
            self.model.max_seq_length = max_seq_length
        self._warmup()

    @staticmethod
    def _detect_device() -> str:
        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
            if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                return "mps"
        except ImportError:
            pass
        return "cpu"

    def _warmup(self):
        self.model.encode(["warmup"], show_progress_bar=False)

    def encode_passages(self, texts: List[str], batch_size: Optional[int] = None) -> np.ndarray:
        if not texts:
            raise ValueError("texts must not be empty")
        formatted = [f"{self.passage_prefix}{t}" for t in texts]
        bs = batch_size if batch_size is not None else self.batch_size
        vecs = self.model.encode(formatted, show_progress_bar=False, batch_size=bs)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return vecs / norms

    def encode_queries(self, texts: List[str], batch_size: Optional[int] = None) -> np.ndarray:
        if not texts:
            raise ValueError("texts must not be empty")
        formatted = [f"{self.query_prefix}{t}" for t in texts]
        bs = batch_size if batch_size is not None else self.batch_size
        vecs = self.model.encode(formatted, show_progress_bar=False, batch_size=bs)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return vecs / norms

    def compute_field_centroids(
            self, field_descriptions: Dict[str, Union[str, List[str]]]
    ) -> Tuple[List[str], np.ndarray]:
        if not field_descriptions:
            raise ValueError("field_descriptions must not be empty")

        field_names = list(field_descriptions.keys())
        centroids = []

        for name, desc in field_descriptions.items():
            if isinstance(desc, list):
                if not desc:
                    raise ValueError(f"Keyword list for field '{name}' is empty")
                kw_vecs = self.encode_passages(desc)
                centroid = np.mean(kw_vecs, axis=0)
            else:
                if not desc or not desc.strip():
                    raise ValueError(f"Description for field '{name}' is empty")
                words = [w.strip() for w in desc.replace(";", ",").replace("\n", ",").split(",")]
                words = [w for w in words if w]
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

        logger.info("Computed %d centroids for %d fields", len(centroids), len(field_names))
        return field_names, np.array(centroids)

    def classify(
            self,
            texts: List[str],
            field_names: List[str],
            field_centroids: np.ndarray,
            confidence_threshold: float = 0.20,
            gap_threshold: float = 0.03,
    ) -> List[Dict[str, Any]]:
        if not texts:
            return []
        if len(field_names) < 1:
            raise ValueError("At least one field is required")
        if len(field_names) != field_centroids.shape[0]:
            raise ValueError(
                f"field_names count ({len(field_names)}) must match "
                f"field_centroids rows ({field_centroids.shape[0]})"
            )

        query_embeddings = self.encode_queries(texts)
        sims = cosine_similarity(query_embeddings, field_centroids)

        results = []
        for i, row in enumerate(sims):
            top_idx = np.argsort(row)[::-1]
            best_cat = field_names[top_idx[0]]
            best_score = float(row[top_idx[0]])

            if len(field_names) > 1:
                alt_cat = field_names[top_idx[1]]
                alt_score = float(row[top_idx[1]])
                gap = best_score - alt_score
            else:
                alt_cat = ""
                alt_score = 0.0
                gap = best_score

            if best_score < confidence_threshold:
                status = "uncategorized"
                reason = f"low confidence ({best_score:.3f} < {confidence_threshold})"
            elif len(field_names) > 1 and gap < gap_threshold:
                status = "ambiguous"
                reason = (
                    f"close match between {best_cat} ({best_score:.3f}) "
                    f"and {alt_cat} ({alt_score:.3f}), gap={gap:.3f}"
                )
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

        logger.debug(
            "Classified %d texts: clear=%d, ambiguous=%d, uncategorized=%d",
            len(texts),
            sum(1 for r in results if r["status"] == "clear"),
            sum(1 for r in results if r["status"] == "ambiguous"),
            sum(1 for r in results if r["status"] == "uncategorized"),
        )
        return results
