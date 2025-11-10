"""
Schema Evolution Example
Demonstrates how the pipeline handles schema changes over time.
"""

from etl_pipeline import DynamicETLPipeline
from schema_evolution import SchemaEvolutionTracker
import json
from datetime import datetime


def demonstrate_schema_evolution():
    """Demonstrate schema evolution with multiple data batches"""
    
    print("=" * 60)
    print("Schema Evolution Demonstration")
    print("=" * 60)
    
    pipeline = DynamicETLPipeline(storage_path="data/")
    
    # Phase 1: Initial data structure
    print("\n[Phase 1] Processing initial data structure...")
    phase1_data = [
        {"id": 1, "name": "Alice", "age": 25},
        {"id": 2, "name": "Bob", "age": 30},
        {"id": 3, "name": "Charlie", "age": 35}
    ]
    
    for data in phase1_data:
        pipeline.process(data, source="phase1")
    
    schema1 = pipeline.get_schema()
    print(f"Schema Version: {schema1['version']}")
    print(f"Fields: {list(schema1['fields'].keys())}")
    
    # Phase 2: Add new fields
    print("\n[Phase 2] Adding new fields (email, city)...")
    phase2_data = [
        {"id": 4, "name": "David", "email": "david@example.com", "city": "New York"},
        {"id": 5, "name": "Eve", "email": "eve@example.com", "city": "Los Angeles"}
    ]
    
    for data in phase2_data:
        result = pipeline.process(data, source="phase2")
        if result["success"]:
            changes = pipeline.schema_tracker.current_schema.get("changes", {})
            if changes.get("added_fields"):
                print(f"  Added fields: {changes['added_fields']}")
    
    schema2 = pipeline.get_schema()
    print(f"Schema Version: {schema2['version']}")
    print(f"Fields: {list(schema2['fields'].keys())}")
    
    # Phase 3: Type changes
    print("\n[Phase 3] Type changes (age as string, new nested structure)...")
    phase3_data = [
        {"id": 6, "name": "Frank", "age": "28", "address": {"street": "123 Main St", "zip": "10001"}},
        {"id": 7, "name": "Grace", "age": "32", "address": {"street": "456 Oak Ave", "zip": "90210"}}
    ]
    
    for data in phase3_data:
        result = pipeline.process(data, source="phase3")
        if result["success"]:
            changes = pipeline.schema_tracker.current_schema.get("changes", {})
            if changes.get("type_changes"):
                print(f"  Type changes: {changes['type_changes']}")
            if changes.get("added_fields"):
                print(f"  Added fields: {changes['added_fields']}")
    
    schema3 = pipeline.get_schema()
    print(f"Schema Version: {schema3['version']}")
    print(f"Fields: {list(schema3['fields'].keys())}")
    
    # Phase 4: Array fields
    print("\n[Phase 4] Adding array fields...")
    phase4_data = [
        {"id": 8, "name": "Henry", "skills": ["Python", "JavaScript", "SQL"]},
        {"id": 9, "name": "Ivy", "skills": ["Java", "C++"], "hobbies": ["reading", "gaming"]}
    ]
    
    for data in phase4_data:
        pipeline.process(data, source="phase4")
    
    schema4 = pipeline.get_schema()
    print(f"Schema Version: {schema4['version']}")
    print(f"Fields: {list(schema4['fields'].keys())}")
    
    # Show evolution summary
    print("\n" + "=" * 60)
    print("Evolution Summary")
    print("=" * 60)
    summary = pipeline.get_evolution_summary()
    print(json.dumps(summary, indent=2))
    
    # Show field history
    print("\n" + "=" * 60)
    print("Field History")
    print("=" * 60)
    for field_name in ["age", "name", "address"]:
        history = pipeline.schema_tracker.get_field_history(field_name)
        if history:
            print(f"\nField: {field_name}")
            for entry in history:
                print(f"  Version {entry['version']}: type={entry['type']}, nullable={entry['nullable']}")
    
    # Show all schema versions
    print("\n" + "=" * 60)
    print("All Schema Versions")
    print("=" * 60)
    for version in range(1, schema4['version'] + 1):
        schema = pipeline.get_schema(version)
        if schema:
            print(f"\nVersion {version}:")
            print(f"  Fields: {list(schema['fields'].keys())}")
            print(f"  Field count: {len(schema['fields'])}")


if __name__ == "__main__":
    demonstrate_schema_evolution()

