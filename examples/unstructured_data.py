"""
Unstructured Data Example
Demonstrates handling of completely unstructured and varying data.
"""

from etl_pipeline import DynamicETLPipeline
import json
import random


def generate_random_data():
    """Generate random unstructured data"""
    data_types = [
        # Simple flat structure
        {"name": "Item1", "value": 100},
        # Different fields
        {"title": "Item2", "count": 50, "active": True},
        # Nested structure
        {"id": 1, "metadata": {"created": "2024-01-01", "author": "Admin"}},
        # Array data
        {"tags": ["tag1", "tag2", "tag3"], "score": 85.5},
        # Mixed types
        {"product": "Widget", "price": 29.99, "in_stock": True, "reviews": [4, 5, 3, 5]},
        # Complex nested
        {"user": {"name": "John", "settings": {"theme": "dark", "notifications": True}}, "last_login": "2024-01-15"},
        # Completely different structure
        {"coordinates": {"x": 10.5, "y": 20.3}, "timestamp": 1705123456},
        # Minimal data
        {"status": "ok"},
        # Rich data
        {"event": "purchase", "items": [{"name": "Product A", "qty": 2}, {"name": "Product B", "qty": 1}], "total": 99.98}
    ]
    return random.choice(data_types)


def main():
    print("=" * 60)
    print("Unstructured Data Processing")
    print("=" * 60)
    
    pipeline = DynamicETLPipeline(storage_path="data/")
    
    # Process 20 random data items
    print("\nProcessing 20 random unstructured data items...")
    for i in range(20):
        data = generate_random_data()
        result = pipeline.process(data, source=f"random_{i+1}")
        
        if result["success"]:
            schema_version = result.get("schema_version", "N/A")
            print(f"  Item {i+1}: Processed (Schema v{schema_version})")
        else:
            print(f"  Item {i+1}: Error - {result.get('error')}")
    
    # Show final schema
    print("\n" + "=" * 60)
    print("Final Schema")
    print("=" * 60)
    final_schema = pipeline.get_schema()
    if final_schema:
        print(f"Schema Version: {final_schema['version']}")
        print(f"Total Fields: {len(final_schema['fields'])}")
        print("\nFields:")
        for field_name, field_def in final_schema['fields'].items():
            field_type = field_def.get('type', 'unknown')
            nullable = field_def.get('nullable', False)
            print(f"  - {field_name}: {field_type} (nullable: {nullable})")
            if 'nested_fields' in field_def:
                print(f"    Nested fields: {list(field_def['nested_fields'].keys())}")
    
    # Show evolution summary
    print("\n" + "=" * 60)
    print("Evolution Summary")
    print("=" * 60)
    summary = pipeline.get_evolution_summary()
    print(json.dumps(summary, indent=2))
    
    # Show sample queries
    print("\n" + "=" * 60)
    print("Sample Queries")
    print("=" * 60)
    
    # Query all records
    all_records = pipeline.query_data(limit=10)
    print(f"Total records retrieved: {len(all_records)}")
    
    # Query by schema version
    if final_schema:
        records_by_schema = pipeline.query_data(
            filters={"schema_version": final_schema['version']},
            limit=5
        )
        print(f"Records with latest schema: {len(records_by_schema)}")
    
    # Storage statistics
    print("\n" + "=" * 60)
    print("Storage Statistics")
    print("=" * 60)
    stats = pipeline.get_storage_stats()
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()

