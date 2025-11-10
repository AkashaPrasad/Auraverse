#!/usr/bin/env python3
"""
Quickstart example for Dynamic ETL Pipeline
Run this script to see the pipeline in action.
"""

from etl_pipeline import DynamicETLPipeline
import json


def main():
    print("=" * 70)
    print("Dynamic ETL Pipeline - Quickstart Example")
    print("=" * 70)
    
    # Initialize pipeline
    print("\n1. Initializing ETL Pipeline...")
    pipeline = DynamicETLPipeline(storage_path="data/")
    print("   ✓ Pipeline initialized")
    
    # Process data with evolving schema
    print("\n2. Processing data batches with schema evolution...")
    
    # Batch 1: Simple structure
    print("\n   Batch 1: Simple user data")
    data1 = {
        "name": "John Doe",
        "age": 30,
        "city": "New York"
    }
    result1 = pipeline.process(data1, source="batch1")
    print(f"   ✓ Processed: {result1['record_id']} (Schema v{result1['schema_version']})")
    
    # Batch 2: New fields appear
    print("\n   Batch 2: New fields (email, salary)")
    data2 = {
        "name": "Jane Smith",
        "email": "jane@example.com",
        "salary": 50000
    }
    result2 = pipeline.process(data2, source="batch2")
    print(f"   ✓ Processed: {result2['record_id']} (Schema v{result2['schema_version']})")
    
    # Batch 3: Mixed fields + nested structure
    print("\n   Batch 3: Mixed fields + nested address")
    data3 = {
        "name": "Bob Johnson",
        "age": 25,
        "email": "bob@example.com",
        "salary": 60000,
        "address": {
            "street": "123 Main St",
            "city": "Los Angeles",
            "zip": "90001"
        }
    }
    result3 = pipeline.process(data3, source="batch3")
    print(f"   ✓ Processed: {result3['record_id']} (Schema v{result3['schema_version']})")
    
    # Batch 4: Array fields
    print("\n   Batch 4: Array fields (skills)")
    data4 = {
        "name": "Alice Williams",
        "email": "alice@example.com",
        "skills": ["Python", "JavaScript", "SQL", "Docker"]
    }
    result4 = pipeline.process(data4, source="batch4")
    print(f"   ✓ Processed: {result4['record_id']} (Schema v{result4['schema_version']})")
    
    # Show schema evolution
    print("\n3. Schema Evolution Summary:")
    print("   " + "-" * 66)
    summary = pipeline.get_evolution_summary()
    print(f"   Total schema versions: {summary['total_versions']}")
    print(f"   Current version: {summary['current_version']}")
    print(f"   Total fields: {summary['total_fields']}")
    print(f"   Fields with changes: {len(summary['fields_with_changes'])}")
    if summary['fields_with_changes']:
        print(f"   Changed fields: {', '.join(summary['fields_with_changes'][:5])}")
    
    # Show current schema
    print("\n4. Current Schema Structure:")
    print("   " + "-" * 66)
    schema = pipeline.get_schema()
    if schema:
        print(f"   Version: {schema['version']}")
        print(f"   Fields ({len(schema['fields'])}):")
        for field_name, field_def in list(schema['fields'].items())[:10]:
            field_type = field_def.get('type', 'unknown')
            nullable = field_def.get('nullable', False)
            nested = " (nested)" if 'nested_fields' in field_def else ""
            array = " (array)" if field_def.get('structure') == 'array' else ""
            print(f"     - {field_name}: {field_type}{nested}{array} (nullable: {nullable})")
        if len(schema['fields']) > 10:
            print(f"     ... and {len(schema['fields']) - 10} more fields")
    
    # Show storage stats
    print("\n5. Storage Statistics:")
    print("   " + "-" * 66)
    stats = pipeline.get_storage_stats()
    if stats.get("storage_enabled"):
        print(f"   Total records: {stats['total_records']}")
        print(f"   Total schemas: {stats['total_schemas']}")
        print(f"   Latest schema version: {stats['latest_schema_version']}")
        print(f"   Records by schema version: {stats['records_by_schema_version']}")
    
    # Query example
    print("\n6. Querying stored data:")
    print("   " + "-" * 66)
    records = pipeline.query_data(limit=3)
    print(f"   Retrieved {len(records)} records:")
    for i, record in enumerate(records, 1):
        name = record.get('name', 'N/A')
        record_id = record.get('_metadata', {}).get('record_id', 'N/A')
        schema_ver = record.get('_metadata', {}).get('schema_version', 'N/A')
        print(f"     {i}. {name} (ID: {record_id}, Schema v{schema_ver})")
    
    print("\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)
    print("\nNext steps:")
    print("  - Check the 'data/' directory for stored data and schemas")
    print("  - Run 'python examples/schema_evolution.py' for advanced examples")
    print("  - Run 'python examples/unstructured_data.py' for unstructured data demo")
    print("  - Run 'python -m pytest tests/test_pipeline.py' to run tests")


if __name__ == "__main__":
    main()

