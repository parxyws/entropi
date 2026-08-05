"""
Dedicated setup for intfloat/multilingual-e5-base.

Model Features:
- 512 token max sequence window (ideal for 150-350 word abstracts)
- Requires 'query: ' prefix for inputs and 'passage: ' prefix for keywords
- 768-dimensional dense vector embeddings
"""
from typing import Optional

from base import BaseSentenceModel


class MultilingualE5BaseModel(BaseSentenceModel):
    """Dedicated loader and categorizer for intfloat/multilingual-e5-base."""

    MODEL_NAME = "intfloat/multilingual-e5-base"
    MAX_SEQ_LENGTH = 512
    QUERY_PREFIX = "query: "
    PASSAGE_PREFIX = "passage: "
    BATCH_SIZE = 16

    def __init__(self, batch_size: Optional[int] = None, device: Optional[str] = None):
        super().__init__(
            model_name=self.MODEL_NAME,
            max_seq_length=self.MAX_SEQ_LENGTH,
            query_prefix=self.QUERY_PREFIX,
            passage_prefix=self.PASSAGE_PREFIX,
            batch_size=batch_size if batch_size is not None else self.BATCH_SIZE,
            device=device,
        )
