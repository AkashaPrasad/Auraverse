"""
Basic Usage Example
Demonstrates basic ETL pipeline usage with schema evolution.
"""

from etl_pipeline import DynamicETLPipeline
import json


def main():
    # Initialize pipeline
    print("Initializing ETL Pipeline...")
    pipeline = DynamicETLPipeline(storage_path="data/")
    
    # Process first batch of data (initial schema)
    print("\n=== Processing Batch 1: Initial Schema ===")
    data1 = {
        "name": "John Doe",
        "age": 30,
        "city": "New York"
    }
    result1 = pipeline.process(data1, source="batch1")
    print(f"Result: {json.dumps(result1, indent=2)}")
    
    # Process second batch with new fields (schema evolves)
    print("\n=== Processing Batch 2: Schema Evolution (New Fields) ===")
    data2 = {
        "name": "Jane Smith",
        "email": "jane@example.com",
        "salary": 50000
    }
    result2 = pipeline.process(data2, source="batch2")
    print(f"Result: {json.dumps(result2, indent=2)}")
    
    # Process third batch with mixed fields
    print("\n=== Processing Batch 3: Mixed Fields ===")
    data3 = {
        "name": "Bob Johnson",
        "age": 25,
        "email": "bob@example.com",
        "city": "Los Angeles",
        "salary": 60000,
        "department": "Engineering"
    }
    result3 = pipeline.process(data3, source="batch3")
    print(f"Result: {json.dumps(result3, indent=2)}")
    
    # Get schema evolution summary
    print("\n=== Schema Evolution Summary ===")
    summary = pipeline.get_evolution_summary()
    print(json.dumps(summary, indent=2))
    
    # Get current schema
    print("\n=== Current Schema ===")
    schema = pipeline.get_schema()
    print(json.dumps(schema, indent=2))
    
    # Query stored data
    print("\n=== Querying Stored Data ===")
    records = pipeline.query_data(limit=5)
    print(f"Found {len(records)} records")
    for record in records:
        print(f"Record ID: {record.get('_metadata', {}).get('record_id')}")
        print(f"  Name: {record.get('name', 'N/A')}")
        print(f"  Schema Version: {record.get('_metadata', {}).get('schema_version')}")
    
    # Get storage statistics
    print("\n=== Storage Statistics ===")
    stats = pipeline.get_storage_stats()
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()

