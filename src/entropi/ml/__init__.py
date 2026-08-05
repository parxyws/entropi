"""
Dedicated Sentence Transformer Model Package.

Exports dedicated model setups:
- MultilingualE5BaseModel ('intfloat/multilingual-e5-base')
- MPNetMultilingualModel ('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
"""
from typing import Dict, Type, Optional

from .base import BaseSentenceModel
from .multilingual_e5_base import MultilingualE5BaseModel
from .mpnet_multilingual import MPNetMultilingualModel

MODEL_REGISTRY: Dict[str, Type[BaseSentenceModel]] = {
    "e5": MultilingualE5BaseModel,
    "intfloat/multilingual-e5-base": MultilingualE5BaseModel,
    "mpnet": MPNetMultilingualModel,
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2": MPNetMultilingualModel,
}


def get_model(name: str, batch_size: Optional[int] = None, device: Optional[str] = None) -> BaseSentenceModel:
    """Factory function to instantiate a dedicated model setup by name or key."""
    key = name.strip().lower()
    for reg_key, cls in MODEL_REGISTRY.items():
        if reg_key.lower() == key:
            return cls(batch_size=batch_size, device=device)
    
    if "e5" in key:
        return MultilingualE5BaseModel(batch_size=batch_size, device=device)
    if "mpnet" in key:
        return MPNetMultilingualModel(batch_size=batch_size, device=device)
    
    raise ValueError(f"Unknown model name '{name}'. Available models: {list(MODEL_REGISTRY.keys())}")


__all__ = [
    "BaseSentenceModel",
    "MultilingualE5BaseModel",
    "MPNetMultilingualModel",
    "get_model",
    "MODEL_REGISTRY",
]
