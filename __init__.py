"""
Dynamic ETL Pipeline for Unstructured Data
"""

from .etl_pipeline import DynamicETLPipeline
from .schema_inference import SchemaInferenceEngine, DataType
from .schema_evolution import SchemaEvolutionTracker
from .data_transformer import DataTransformer
from .storage import FlexibleStorage

__version__ = "1.0.0"
__all__ = [
    "DynamicETLPipeline",
    "SchemaInferenceEngine",
    "DataType",
    "SchemaEvolutionTracker",
    "DataTransformer",
    "FlexibleStorage"
]

