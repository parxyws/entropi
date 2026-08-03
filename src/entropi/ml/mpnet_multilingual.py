"""
Dedicated setup for sentence-transformers/paraphrase-multilingual-mpnet-base-v2.

Model Features:
- 128 token max sequence window (ideal for titles / short inputs)
- 768-dimensional dense vector embeddings
- Fast inference speed
"""
from .base import BaseSentenceModel


class MPNetMultilingualModel(BaseSentenceModel):
    """Dedicated loader and categorizer for sentence-transformers/paraphrase-multilingual-mpnet-base-v2."""

    MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    MAX_SEQ_LENGTH = 128
    QUERY_PREFIX = ""
    PASSAGE_PREFIX = ""

    def __init__(self):
        super().__init__(
            model_name=self.MODEL_NAME,
            max_seq_length=self.MAX_SEQ_LENGTH,
            query_prefix=self.QUERY_PREFIX,
            passage_prefix=self.PASSAGE_PREFIX,
        )
