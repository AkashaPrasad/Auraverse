"""
Data Transformer
Transforms data based on dynamic schemas, handling schema evolution.
"""

from typing import Any, Dict, List, Optional, Union
from datetime import datetime
import json
from schema_inference import SchemaInferenceEngine, DataType
from schema_evolution import SchemaEvolutionTracker


class DataTransformer:
    """Transforms data based on dynamic schemas"""
    
    def __init__(self, schema_tracker: Optional[SchemaEvolutionTracker] = None):
        self.schema_tracker = schema_tracker or SchemaEvolutionTracker()
        self.inference_engine = SchemaInferenceEngine()
    
    def transform(self, data: Any, normalize: bool = True, fill_missing: bool = True) -> Dict[str, Any]:
        """
        Transform data based on current schema
        
        Args:
            data: Input data to transform
            normalize: Whether to normalize data types
            fill_missing: Whether to fill missing fields with None
            
        Returns:
            Transformed data dictionary
        """
        # Register schema if tracker is available
        if self.schema_tracker:
            self.schema_tracker.register_schema(data, source="transformer")
        
        # Get current schema
        schema = self.schema_tracker.current_schema if self.schema_tracker else None
        
        if isinstance(data, dict):
            return self._transform_object(data, schema, normalize, fill_missing)
        elif isinstance(data, list):
            return {
                "items": [self.transform(item, normalize, fill_missing) for item in data],
                "count": len(data),
                "transformed_at": datetime.now().isoformat()
            }
        else:
            return {
                "value": data,
                "type": self.inference_engine._detect_type(data).value,
                "transformed_at": datetime.now().isoformat()
            }
    
    def _transform_object(self, obj: Dict[str, Any], schema: Optional[Dict[str, Any]], 
                         normalize: bool, fill_missing: bool) -> Dict[str, Any]:
        """Transform an object/dict based on schema"""
        transformed = {
            "_metadata": {
                "transformed_at": datetime.now().isoformat(),
                "schema_version": schema.get("version") if schema else None
            }
        }
        
        schema_fields = schema.get("fields", {}) if schema else {}
        
        # Transform existing fields
        for key, value in obj.items():
            if key in schema_fields:
                field_def = schema_fields[key]
                transformed[key] = self._transform_field(value, field_def, normalize)
            else:
                # New field not in schema - transform based on inferred type
                transformed[key] = self._transform_value(value, normalize)
        
        # Fill missing fields if requested
        if fill_missing and schema:
            for field_name, field_def in schema_fields.items():
                if field_name not in transformed:
                    transformed[field_name] = None
        
        # Add original data as backup
        transformed["_original"] = obj
        
        return transformed
    
    def _transform_field(self, value: Any, field_def: Dict[str, Any], normalize: bool) -> Any:
        """Transform a field value based on its definition"""
        if value is None:
            return None
        
        expected_type = field_def.get("type")
        
        if normalize:
            # Normalize to expected type
            normalized = self._normalize_type(value, expected_type)
            if normalized is not None:
                return normalized
        
        # Handle nested structures
        if "nested_fields" in field_def:
            if isinstance(value, dict):
                return self._transform_nested_object(value, field_def["nested_fields"], normalize)
            elif isinstance(value, list):
                return [
                    self._transform_nested_object(item, field_def["nested_fields"], normalize)
                    if isinstance(item, dict) else item
                    for item in value
                ]
        
        return value
    
    def _transform_nested_object(self, obj: Dict[str, Any], nested_fields: Dict[str, Any], 
                                normalize: bool) -> Dict[str, Any]:
        """Transform nested object"""
        transformed = {}
        for key, value in obj.items():
            if key in nested_fields:
                field_def = nested_fields[key]
                transformed[key] = self._transform_field(value, field_def, normalize)
            else:
                transformed[key] = self._transform_value(value, normalize)
        return transformed
    
    def _transform_value(self, value: Any, normalize: bool) -> Any:
        """Transform a value based on inferred type"""
        if not normalize:
            return value
        
        detected_type = self.inference_engine._detect_type(value)
        return self._normalize_type(value, detected_type.value)
    
    def _normalize_type(self, value: Any, target_type: str) -> Optional[Any]:
        """Normalize value to target type"""
        if value is None:
            return None
        
        try:
            if target_type == "integer":
                if isinstance(value, str):
                    # Try to parse as integer
                    return int(float(value))  # Handle "123.0" -> 123
                return int(value)
            elif target_type == "float":
                if isinstance(value, str):
                    return float(value)
                return float(value)
            elif target_type == "boolean":
                if isinstance(value, str):
                    return value.lower() in ("true", "1", "yes", "on")
                return bool(value)
            elif target_type == "string":
                return str(value)
            elif target_type in ("date", "datetime"):
                if isinstance(value, str):
                    from dateutil import parser
                    return parser.parse(value).isoformat()
                return value
            else:
                return value
        except (ValueError, TypeError):
            # If normalization fails, return original value
            return value
    
    def batch_transform(self, data_list: List[Any], normalize: bool = True, 
                       fill_missing: bool = True) -> List[Dict[str, Any]]:
        """
        Transform a batch of data items
        
        Args:
            data_list: List of data items to transform
            normalize: Whether to normalize data types
            fill_missing: Whether to fill missing fields
            
        Returns:
            List of transformed data dictionaries
        """
        results = []
        for data in data_list:
            transformed = self.transform(data, normalize, fill_missing)
            results.append(transformed)
        return results
    
    def flatten(self, data: Dict[str, Any], separator: str = ".", prefix: str = "") -> Dict[str, Any]:
        """
        Flatten nested data structure
        
        Args:
            data: Nested data dictionary
            separator: Separator for flattened keys
            prefix: Prefix for flattened keys
            
        Returns:
            Flattened data dictionary
        """
        flattened = {}
        
        for key, value in data.items():
            if key.startswith("_"):  # Skip metadata fields
                continue
            
            new_key = f"{prefix}{separator}{key}" if prefix else key
            
            if isinstance(value, dict):
                flattened.update(self.flatten(value, separator, new_key))
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        flattened.update(self.flatten(item, separator, f"{new_key}[{i}]"))
                    else:
                        flattened[f"{new_key}[{i}]"] = item
            else:
                flattened[new_key] = value
        
        return flattened
    
    def unflatten(self, data: Dict[str, Any], separator: str = ".") -> Dict[str, Any]:
        """
        Unflatten data structure
        
        Args:
            data: Flattened data dictionary
            separator: Separator used in flattened keys
            
        Returns:
            Unflattened data dictionary
        """
        result = {}
        
        for key, value in data.items():
            if key.startswith("_"):  # Skip metadata fields
                continue
            
            keys = key.split(separator)
            current = result
            
            for k in keys[:-1]:
                # Handle array indices
                if "[" in k and "]" in k:
                    base_key = k[:k.index("[")]
                    index = int(k[k.index("[") + 1:k.index("]")])
                    if base_key not in current:
                        current[base_key] = []
                    while len(current[base_key]) <= index:
                        current[base_key].append({})
                    current = current[base_key][index]
                else:
                    if k not in current:
                        current[k] = {}
                    current = current[k]
            
            # Set value
            last_key = keys[-1]
            if "[" in last_key and "]" in last_key:
                base_key = last_key[:last_key.index("[")]
                index = int(last_key[last_key.index("[") + 1:last_key.index("]")])
                if base_key not in current:
                    current[base_key] = []
                while len(current[base_key]) <= index:
                    current[base_key].append(None)
                current[base_key][index] = value
            else:
                current[last_key] = value
        
        return result

