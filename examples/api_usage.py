"""
API Usage Example
Demonstrates how to use the ETL Pipeline REST API.
"""

import requests
import json

API_BASE = "http://localhost:5000/api"


def print_response(title, response):
    """Print formatted API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(json.dumps(response, indent=2))


def main():
    print("ETL Pipeline API Usage Example")
    print("Make sure the server is running: python run_server.py")
    
    # Health check
    print("\n1. Health Check")
    response = requests.get(f"{API_BASE}/health")
    print_response("Health Check", response.json())
    
    # Process data
    print("\n2. Process Data")
    data = {
        "name": "John Doe",
        "age": 30,
        "city": "New York"
    }
    response = requests.post(
        f"{API_BASE}/process",
        json={
            "data": data,
            "source": "api_example"
        }
    )
    print_response("Process Data", response.json())
    record_id = response.json().get("record_id")
    
    # Process data with new fields (schema evolution)
    print("\n3. Process Data with New Fields (Schema Evolution)")
    data2 = {
        "name": "Jane Smith",
        "email": "jane@example.com",
        "salary": 50000
    }
    response = requests.post(
        f"{API_BASE}/process",
        json={
            "data": data2,
            "source": "api_example"
        }
    )
    print_response("Process Data (Schema Evolution)", response.json())
    
    # Get current schema
    print("\n4. Get Current Schema")
    response = requests.get(f"{API_BASE}/schema")
    print_response("Current Schema", response.json())
    
    # Get evolution summary
    print("\n5. Get Evolution Summary")
    response = requests.get(f"{API_BASE}/schema/evolution")
    print_response("Evolution Summary", response.json())
    
    # Query data
    print("\n6. Query Data")
    response = requests.get(f"{API_BASE}/data/query?limit=10")
    print_response("Query Data", response.json())
    
    # Get specific record
    if record_id:
        print("\n7. Get Specific Record")
        response = requests.get(f"{API_BASE}/data/{record_id}")
        print_response(f"Record {record_id}", response.json())
    
    # Get statistics
    print("\n8. Get Statistics")
    response = requests.get(f"{API_BASE}/stats")
    print_response("Statistics", response.json())
    
    # Batch process
    print("\n9. Batch Process")
    data_list = [
        {"name": "Alice", "age": 25, "department": "Engineering"},
        {"name": "Bob", "age": 30, "department": "Sales"},
        {"name": "Charlie", "age": 35, "department": "Marketing"}
    ]
    response = requests.post(
        f"{API_BASE}/process/batch",
        json={
            "data_list": data_list,
            "source": "api_example_batch"
        }
    )
    print_response("Batch Process", response.json())
    
    print("\n" + "="*60)
    print("API Usage Example Complete!")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API server.")
        print("Please make sure the server is running:")
        print("  python run_server.py")
    except Exception as e:
        print(f"Error: {e}")

