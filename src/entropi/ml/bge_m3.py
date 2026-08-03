"""
Dedicated setup for BAAI/bge-m3.

Model Features:
- 8192 token max sequence window (extra long text/abstracts)
- 1024-dimensional dense vector embeddings
- No prefix required for standard dense similarity search
"""
from .base import BaseSentenceModel


class BGEM3Model(BaseSentenceModel):
    """Dedicated loader and categorizer for BAAI/bge-m3."""

    MODEL_NAME = "BAAI/bge-m3"
    MAX_SEQ_LENGTH = 8192
    QUERY_PREFIX = ""
    PASSAGE_PREFIX = ""

    def __init__(self):
        super().__init__(
            model_name=self.MODEL_NAME,
            max_seq_length=self.MAX_SEQ_LENGTH,
            query_prefix=self.QUERY_PREFIX,
            passage_prefix=self.PASSAGE_PREFIX,
        )
