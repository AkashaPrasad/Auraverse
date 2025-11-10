"""
ETL Pipeline Orchestrator
Main pipeline that coordinates extraction, transformation, and loading.
"""

from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime
import json
import os
from pathlib import Path

from schema_inference import SchemaInferenceEngine
from schema_evolution import SchemaEvolutionTracker
from data_transformer import DataTransformer
from storage import FlexibleStorage


class DynamicETLPipeline:
    """Dynamic ETL pipeline for unstructured data"""
    
    def __init__(self, storage_path: str = "data/", enable_storage: bool = True):
        """
        Initialize ETL pipeline
        
        Args:
            storage_path: Path to storage directory
            enable_storage: Whether to enable persistent storage
        """
        self.storage_path = storage_path
        self.enable_storage = enable_storage
        
        # Initialize components
        self.schema_tracker = SchemaEvolutionTracker()
        self.transformer = DataTransformer(self.schema_tracker)
        if enable_storage:
            db_path = os.path.join(storage_path, "etl_pipeline.db")
            self.storage = FlexibleStorage(db_path=db_path, storage_dir=storage_path)
        else:
            self.storage = None
        
        # Pipeline statistics
        self.stats = {
            "processed_count": 0,
            "error_count": 0,
            "schema_versions": 0,
            "sources": set()
        }
        
        # Custom extractors and processors
        self.extractors: Dict[str, Callable] = {}
        self.pre_processors: List[Callable] = []
        self.post_processors: List[Callable] = []
    
    def register_extractor(self, name: str, extractor: Callable):
        """Register a custom data extractor"""
        self.extractors[name] = extractor
    
    def register_pre_processor(self, processor: Callable):
        """Register a pre-processing function"""
        self.pre_processors.append(processor)
    
    def register_post_processor(self, processor: Callable):
        """Register a post-processing function"""
        self.post_processors.append(processor)
    
    def extract(self, source: Any, source_type: str = "auto", **kwargs) -> Any:
        """
        Extract data from source
        
        Args:
            source: Data source (file path, URL, dict, list, etc.)
            source_type: Type of source (auto, file, url, json, csv, etc.)
            **kwargs: Additional arguments for extractors
            
        Returns:
            Extracted data
        """
        # Auto-detect source type
        if source_type == "auto":
            if isinstance(source, (dict, list)):
                source_type = "dict"
            elif isinstance(source, str):
                if source.startswith(("http://", "https://")):
                    source_type = "url"
                elif source.endswith(".json"):
                    source_type = "json_file"
                elif source.endswith(".csv"):
                    source_type = "csv_file"
                else:
                    source_type = "file"
        
        # Use custom extractor if available
        if source_type in self.extractors:
            return self.extractors[source_type](source, **kwargs)
        
        # Default extractors
        if source_type == "dict":
            return source
        elif source_type == "json_file":
            with open(source, 'r') as f:
                return json.load(f)
        elif source_type == "csv_file":
            import pandas as pd
            df = pd.read_csv(source)
            return df.to_dict('records')
        elif source_type == "file":
            with open(source, 'r') as f:
                return f.read()
        else:
            return source
    
    def transform(self, data: Any, normalize: bool = True, fill_missing: bool = True) -> Dict[str, Any]:
        """
        Transform data based on current schema
        
        Args:
            data: Data to transform
            normalize: Whether to normalize data types
            fill_missing: Whether to fill missing fields
            
        Returns:
            Transformed data
        """
        # Apply pre-processors
        for processor in self.pre_processors:
            data = processor(data)
        
        # Transform data
        transformed = self.transformer.transform(data, normalize, fill_missing)
        
        # Apply post-processors
        for processor in self.post_processors:
            transformed = processor(transformed)
        
        return transformed
    
    def load(self, data: Dict[str, Any], record_id: Optional[str] = None, 
             source: str = "unknown") -> str:
        """
        Load data into storage
        
        Args:
            data: Data to load
            record_id: Record identifier (auto-generated if None)
            source: Data source identifier
            
        Returns:
            Record ID
        """
        if not self.enable_storage or self.storage is None:
            return record_id or "no_storage"
        
        # Get current schema version
        schema_version = None
        if self.schema_tracker.current_schema:
            schema_version = self.schema_tracker.current_schema.get("version")
            # Store schema if it's new
            self.storage.store_schema(self.schema_tracker.current_schema)
        
        # Store data
        record_id = self.storage.store(data, record_id, schema_version, source)
        
        return record_id
    
    def process(self, data: Any, source: str = "unknown", normalize: bool = True, 
                fill_missing: bool = True, record_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process data through entire ETL pipeline
        
        Args:
            data: Input data
            source: Data source identifier
            normalize: Whether to normalize data types
            fill_missing: Whether to fill missing fields
            record_id: Record identifier (auto-generated if None)
            
        Returns:
            Processing result with metadata
        """
        try:
            # Extract (if needed)
            if not isinstance(data, (dict, list)):
                data = self.extract(data)
            
            # Transform
            transformed = self.transform(data, normalize, fill_missing)
            
            # Load
            record_id = self.load(transformed, record_id, source)
            
            # Update statistics
            self.stats["processed_count"] += 1
            self.stats["sources"].add(source)
            
            return {
                "success": True,
                "record_id": record_id,
                "data": transformed,
                "schema_version": self.schema_tracker.current_schema.get("version") if self.schema_tracker.current_schema else None,
                "processed_at": datetime.now().isoformat()
            }
        except Exception as e:
            self.stats["error_count"] += 1
            return {
                "success": False,
                "error": str(e),
                "processed_at": datetime.now().isoformat()
            }
    
    def batch_process(self, data_list: List[Any], source: str = "unknown", 
                     normalize: bool = True, fill_missing: bool = True) -> List[Dict[str, Any]]:
        """
        Process multiple data items in batch
        
        Args:
            data_list: List of data items
            source: Data source identifier
            normalize: Whether to normalize data types
            fill_missing: Whether to fill missing fields
            
        Returns:
            List of processing results
        """
        results = []
        for data in data_list:
            result = self.process(data, source, normalize, fill_missing)
            results.append(result)
        return results
    
    def process_file(self, file_path: str, source: Optional[str] = None, 
                    source_type: str = "auto") -> Dict[str, Any]:
        """
        Process data from file
        
        Args:
            file_path: Path to file
            source: Data source identifier (uses file name if None)
            source_type: Type of source file
            
        Returns:
            Processing result
        """
        if source is None:
            source = os.path.basename(file_path)
        
        data = self.extract(file_path, source_type)
        
        if isinstance(data, list):
            return self.batch_process(data, source)
        else:
            return self.process(data, source)
    
    def get_schema(self, version: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Get schema version"""
        if version is None:
            return self.schema_tracker.current_schema
        return self.schema_tracker.get_schema_version(version)
    
    def get_evolution_summary(self) -> Dict[str, Any]:
        """Get schema evolution summary"""
        summary = self.schema_tracker.get_evolution_summary()
        summary["pipeline_stats"] = {
            "processed_count": self.stats["processed_count"],
            "error_count": self.stats["error_count"],
            "sources": list(self.stats["sources"])
        }
        return summary
    
    def query_data(self, filters: Optional[Dict[str, Any]] = None, 
                   limit: Optional[int] = None, offset: int = 0) -> List[Dict[str, Any]]:
        """Query stored data"""
        if self.storage is None:
            return []
        return self.storage.query(filters, limit, offset)
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        if self.storage is None:
            return {"storage_enabled": False}
        stats = self.storage.get_stats()
        stats["storage_enabled"] = True
        return stats
    
    def export_schema(self, file_path: str, version: Optional[int] = None):
        """Export schema to file"""
        schema = self.get_schema(version)
        if schema:
            with open(file_path, 'w') as f:
                json.dump(schema, f, indent=2, default=str)
    
    def import_schema(self, file_path: str):
        """Import schema from file"""
        with open(file_path, 'r') as f:
            schema = json.load(f)
        # Register schema (this is a simplified version)
        if self.storage:
            self.storage.store_schema(schema)

