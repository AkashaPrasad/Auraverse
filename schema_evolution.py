"""
Schema Evolution Tracker
Tracks schema changes over time and manages schema versions.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json
from collections import defaultdict
from schema_inference import SchemaInferenceEngine, DataType


class SchemaEvolutionTracker:
    """Tracks schema evolution over time"""
    
    def __init__(self):
        self.inference_engine = SchemaInferenceEngine()
        self.schema_history: List[Dict[str, Any]] = []
        self.current_schema: Optional[Dict[str, Any]] = None
        self.schema_versions: Dict[int, Dict[str, Any]] = {}
        self.field_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    
    def register_schema(self, data: Any, source: str = "unknown") -> Dict[str, Any]:
        """
        Register new data and update schema
        
        Args:
            data: Input data
            source: Data source identifier
            
        Returns:
            Updated schema with evolution information
        """
        # Infer schema from new data
        new_schema = self.inference_engine.infer_schema(data)
        new_schema["source"] = source
        new_schema["registered_at"] = datetime.now().isoformat()
        
        if self.current_schema is None:
            # First schema
            self.current_schema = new_schema
            self.current_schema["version"] = 1
            self.current_schema["is_initial"] = True
        else:
            # Merge with existing schema
            merged_schema = self.inference_engine.merge_schemas(
                self.current_schema,
                new_schema
            )
            merged_schema["source"] = source
            merged_schema["registered_at"] = datetime.now().isoformat()
            
            # Detect changes
            changes = self._detect_schema_changes(self.current_schema, merged_schema)
            merged_schema["changes"] = changes
            
            # Update current schema
            self.current_schema = merged_schema
        
        # Store in history
        schema_version = self.current_schema["version"]
        self.schema_history.append(self.current_schema.copy())
        self.schema_versions[schema_version] = self.current_schema.copy()
        
        # Track field-level changes
        self._update_field_history(self.current_schema)
        
        return self.current_schema
    
    def _detect_schema_changes(self, old_schema: Dict[str, Any], new_schema: Dict[str, Any]) -> Dict[str, Any]:
        """Detect changes between two schemas"""
        changes = {
            "added_fields": [],
            "removed_fields": [],
            "modified_fields": [],
            "type_changes": []
        }
        
        old_fields = set(old_schema.get("fields", {}).keys())
        new_fields = set(new_schema.get("fields", {}).keys())
        
        # Added fields
        changes["added_fields"] = list(new_fields - old_fields)
        
        # Removed fields (fields that existed but are no longer present)
        # Note: In dynamic schemas, we typically don't remove, but track as optional
        changes["removed_fields"] = list(old_fields - new_fields)
        
        # Modified fields
        common_fields = old_fields & new_fields
        for field in common_fields:
            old_field = old_schema["fields"][field]
            new_field = new_schema["fields"][field]
            
            if old_field.get("type") != new_field.get("type"):
                changes["modified_fields"].append(field)
                changes["type_changes"].append({
                    "field": field,
                    "from": old_field.get("type"),
                    "to": new_field.get("type"),
                    "timestamp": datetime.now().isoformat()
                })
        
        return changes
    
    def _update_field_history(self, schema: Dict[str, Any]):
        """Update field-level change history"""
        for field_name, field_def in schema.get("fields", {}).items():
            field_history_entry = {
                "version": schema["version"],
                "type": field_def.get("type"),
                "nullable": field_def.get("nullable", False),
                "timestamp": schema.get("registered_at", datetime.now().isoformat()),
                "changes": schema.get("changes", {}).get("type_changes", [])
            }
            self.field_history[field_name].append(field_history_entry)
    
    def get_schema_version(self, version: int) -> Optional[Dict[str, Any]]:
        """Get schema at a specific version"""
        return self.schema_versions.get(version)
    
    def get_field_history(self, field_name: str) -> List[Dict[str, Any]]:
        """Get change history for a specific field"""
        return self.field_history.get(field_name, [])
    
    def get_evolution_summary(self) -> Dict[str, Any]:
        """Get summary of schema evolution"""
        return {
            "total_versions": len(self.schema_versions),
            "current_version": self.current_schema["version"] if self.current_schema else 0,
            "total_fields": len(self.current_schema.get("fields", {})) if self.current_schema else 0,
            "field_count_by_version": {
                version: len(schema.get("fields", {}))
                for version, schema in self.schema_versions.items()
            },
            "fields_with_changes": [
                field for field, history in self.field_history.items()
                if len(history) > 1
            ]
        }
    
    def validate_data_against_schema(self, data: Any, schema: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Validate data against a schema (flexible validation)
        
        Args:
            data: Data to validate
            schema: Schema to validate against (uses current if None)
            
        Returns:
            Validation result with warnings for mismatches
        """
        if schema is None:
            schema = self.current_schema
        
        if schema is None:
            return {
                "valid": True,
                "warnings": ["No schema available for validation"]
            }
        
        validation_result = {
            "valid": True,
            "warnings": [],
            "errors": []
        }
        
        if isinstance(data, dict):
            schema_fields = schema.get("fields", {})
            data_fields = set(data.keys())
            schema_field_names = set(schema_fields.keys())
            
            # Check for new fields not in schema
            new_fields = data_fields - schema_field_names
            if new_fields:
                validation_result["warnings"].append(
                    f"New fields detected: {new_fields}. Schema will be updated."
                )
            
            # Validate existing fields
            for field_name, field_value in data.items():
                if field_name in schema_fields:
                    field_def = schema_fields[field_name]
                    expected_type = field_def.get("type")
                    actual_type = self.inference_engine._detect_type(field_value).value
                    
                    if actual_type != expected_type and actual_type != "null":
                        validation_result["warnings"].append(
                            f"Field '{field_name}': expected {expected_type}, got {actual_type}"
                        )
        
        return validation_result


