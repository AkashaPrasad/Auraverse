"""
Schema Inference Engine
Infers data structure from unstructured input and generates schemas dynamically.
"""

from typing import Any, Dict, List, Optional, Union
from collections import defaultdict
import json
from datetime import datetime
from enum import Enum


class DataType(Enum):
    """Supported data types"""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    ARRAY = "array"
    OBJECT = "object"
    NULL = "null"
    UNKNOWN = "unknown"


class SchemaInferenceEngine:
    """Infers schema from unstructured data"""
    
    def __init__(self):
        self.type_detectors = {
            DataType.STRING: self._is_string,
            DataType.INTEGER: self._is_integer,
            DataType.FLOAT: self._is_float,
            DataType.BOOLEAN: self._is_boolean,
            DataType.DATE: self._is_date,
            DataType.DATETIME: self._is_datetime,
            DataType.ARRAY: self._is_array,
            DataType.OBJECT: self._is_object,
            DataType.NULL: self._is_null,
        }
    
    def infer_schema(self, data: Any, path: str = "root") -> Dict[str, Any]:
        """
        Infer schema from data structure
        
        Args:
            data: Input data (dict, list, primitive)
            path: Current path in data structure
            
        Returns:
            Schema dictionary with field definitions
        """
        schema = {
            "version": 1,
            "inferred_at": datetime.now().isoformat(),
            "fields": {},
            "structure_type": "unknown"
        }
        
        if isinstance(data, dict):
            schema["structure_type"] = "object"
            schema["fields"] = self._infer_object_schema(data, path)
        elif isinstance(data, list):
            schema["structure_type"] = "array"
            if data:
                # Infer schema from first item
                item_schema = self.infer_schema(data[0], f"{path}[0]")
                schema["fields"] = item_schema.get("fields", {})
                schema["item_type"] = item_schema.get("structure_type", "unknown")
        else:
            schema["structure_type"] = "primitive"
            data_type = self._detect_type(data)
            schema["fields"][path] = {
                "type": data_type.value,
                "nullable": data is None,
                "sample_value": str(data)[:100] if data is not None else None
            }
        
        return schema
    
    def _infer_object_schema(self, obj: Dict[str, Any], base_path: str = "root") -> Dict[str, Any]:
        """Infer schema from object/dict structure"""
        fields = {}
        
        for key, value in obj.items():
            field_path = f"{base_path}.{key}" if base_path != "root" else key
            field_info = {
                "type": self._detect_type(value).value,
                "nullable": value is None,
                "sample_value": str(value)[:100] if value is not None else None,
                "path": field_path
            }
            
            # Handle nested structures
            if isinstance(value, dict):
                field_info["structure"] = "object"
                field_info["nested_fields"] = self._infer_object_schema(value, field_path)
            elif isinstance(value, list) and value:
                field_info["structure"] = "array"
                # Infer schema from first array item
                first_item = value[0]
                if isinstance(first_item, dict):
                    field_info["item_type"] = "object"
                    field_info["nested_fields"] = self._infer_object_schema(first_item, f"{field_path}[0]")
                else:
                    field_info["item_type"] = self._detect_type(first_item).value
            
            fields[key] = field_info
        
        return fields
    
    def _detect_type(self, value: Any) -> DataType:
        """Detect data type of a value"""
        if value is None:
            return DataType.NULL
        
        # Check in order of specificity
        for data_type, detector in self.type_detectors.items():
            if detector(value):
                return data_type
        
        return DataType.UNKNOWN
    
    def _is_string(self, value: Any) -> bool:
        return isinstance(value, str)
    
    def _is_integer(self, value: Any) -> bool:
        return isinstance(value, int) and not isinstance(value, bool)
    
    def _is_float(self, value: Any) -> bool:
        return isinstance(value, float) or (isinstance(value, int) and not isinstance(value, bool))
    
    def _is_boolean(self, value: Any) -> bool:
        return isinstance(value, bool)
    
    def _is_date(self, value: Any) -> bool:
        if not isinstance(value, str):
            return False
        # Simple date detection (can be enhanced)
        from dateutil import parser
        try:
            parser.parse(value)
            return True
        except:
            return False
    
    def _is_datetime(self, value: Any) -> bool:
        return self._is_date(value)  # Simplified
    
    def _is_array(self, value: Any) -> bool:
        return isinstance(value, list)
    
    def _is_object(self, value: Any) -> bool:
        return isinstance(value, dict)
    
    def _is_null(self, value: Any) -> bool:
        return value is None
    
    def merge_schemas(self, schema1: Dict[str, Any], schema2: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge two schemas, handling conflicts and new fields
        
        Args:
            schema1: First schema
            schema2: Second schema
            
        Returns:
            Merged schema with conflict resolution
        """
        merged = {
            "version": max(schema1.get("version", 1), schema2.get("version", 1)) + 1,
            "merged_at": datetime.now().isoformat(),
            "fields": {},
            "structure_type": schema1.get("structure_type", "unknown"),
            "schema_history": [
                schema1.get("version", 1),
                schema2.get("version", 1)
            ]
        }
        
        # Get all unique fields
        all_fields = set(schema1.get("fields", {}).keys()) | set(schema2.get("fields", {}).keys())
        
        for field in all_fields:
            field1 = schema1.get("fields", {}).get(field)
            field2 = schema2.get("fields", {}).get(field)
            
            if field1 and field2:
                # Merge field definitions
                merged_field = self._merge_field_definitions(field1, field2, field)
                merged["fields"][field] = merged_field
            elif field1:
                merged["fields"][field] = field1
            elif field2:
                merged["fields"][field] = field2
        
        return merged
    
    def _merge_field_definitions(self, field1: Dict[str, Any], field2: Dict[str, Any], field_name: str) -> Dict[str, Any]:
        """Merge two field definitions, handling type conflicts"""
        merged = {
            "type": field1.get("type"),
            "nullable": field1.get("nullable", False) or field2.get("nullable", False),
            "path": field1.get("path", field_name),
            "type_changes": []
        }
        
        # Handle type conflicts
        type1 = field1.get("type")
        type2 = field2.get("type")
        
        if type1 != type2:
            # Resolve type conflict - use union or most general type
            merged["type"] = self._resolve_type_conflict(type1, type2)
            merged["type_changes"] = [
                {"from": type1, "to": type2, "timestamp": datetime.now().isoformat()}
            ]
            merged["original_types"] = [type1, type2]
        else:
            merged["type"] = type1
        
        # Merge nested structures
        if "nested_fields" in field1 or "nested_fields" in field2:
            nested1 = field1.get("nested_fields", {})
            nested2 = field2.get("nested_fields", {})
            if nested1 or nested2:
                merged["nested_fields"] = {**nested1, **nested2}
        
        # Keep sample values
        sample1 = field1.get("sample_value")
        sample2 = field2.get("sample_value")
        if sample1 != sample2:
            merged["sample_values"] = [sample1, sample2]
        else:
            merged["sample_value"] = sample1
        
        return merged
    
    def _resolve_type_conflict(self, type1: str, type2: str) -> str:
        """Resolve type conflicts by choosing the most general type"""
        type_hierarchy = {
            "null": 0,
            "boolean": 1,
            "integer": 2,
            "float": 3,
            "string": 4,
            "date": 5,
            "datetime": 5,
            "array": 6,
            "object": 7,
            "unknown": 8
        }
        
        # If types are compatible, choose the more general one
        rank1 = type_hierarchy.get(type1, 8)
        rank2 = type_hierarchy.get(type2, 8)
        
        # If one is null, use the other
        if type1 == "null":
            return type2
        if type2 == "null":
            return type1
        
        # Choose the type with higher rank (more general)
        return type1 if rank1 >= rank2 else type2


