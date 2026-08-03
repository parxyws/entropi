"""
Dedicated Sentence Transformer Model Package.

Exports dedicated model setups:
- MultilingualE5BaseModel ('intfloat/multilingual-e5-base')
- BGEM3Model ('BAAI/bge-m3')
- MPNetMultilingualModel ('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
"""
from typing import Dict, Type

from .base import BaseSentenceModel
from .multilingual_e5_base import MultilingualE5BaseModel
from .bge_m3 import BGEM3Model
from .mpnet_multilingual import MPNetMultilingualModel

MODEL_REGISTRY: Dict[str, Type[BaseSentenceModel]] = {
    "e5": MultilingualE5BaseModel,
    "intfloat/multilingual-e5-base": MultilingualE5BaseModel,
    "bge": BGEM3Model,
    "BAAI/bge-m3": BGEM3Model,
    "mpnet": MPNetMultilingualModel,
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2": MPNetMultilingualModel,
}


def get_model(name: str) -> BaseSentenceModel:
    """Factory function to instantiate a dedicated model setup by name or key."""
    key = name.strip().lower()
    for reg_key, cls in MODEL_REGISTRY.items():
        if reg_key.lower() == key:
            return cls()
    
    # Fallback default if exact match not in registry
    if "e5" in key:
        return MultilingualE5BaseModel()
    if "bge" in key:
        return BGEM3Model()
    if "mpnet" in key:
        return MPNetMultilingualModel()
    
    raise ValueError(f"Unknown model name '{name}'. Available models: {list(MODEL_REGISTRY.keys())}")


__all__ = [
    "BaseSentenceModel",
    "MultilingualE5BaseModel",
    "BGEM3Model",
    "MPNetMultilingualModel",
    "get_model",
    "MODEL_REGISTRY",
]
