# Quick Start Guide

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Web Server

1. Start the server:
```bash
python run_server.py
```

2. Open your browser to:
```
http://localhost:5000
```

3. You should see the web interface with four tabs:
   - **Process Data**: Submit data for processing
   - **Query Data**: Search stored records
   - **Schema**: View schema information
   - **Statistics**: View pipeline statistics

## Using the Web Interface

### Process Data

1. Go to the "Process Data" tab
2. Enter JSON data in the text area, for example:
```json
{
  "name": "John Doe",
  "age": 30,
  "city": "New York"
}
```
3. Click "Process Data"
4. The schema will be automatically inferred and the data will be stored

### Query Data

1. Go to the "Query Data" tab
2. Optionally enter a source filter
3. Set the limit (number of records to retrieve)
4. Click "Query Data"
5. View the retrieved records

### View Schema

1. Go to the "Schema" tab
2. Optionally enter a schema version number
3. Click "Load Schema" to view the schema
4. Click "Load Evolution Summary" to see how the schema has evolved

### View Statistics

1. Go to the "Statistics" tab
2. Click "Refresh Statistics" to see:
   - Total records
   - Schema versions
   - Processed count
   - Error count

## Using the API

### Example: Process Data

```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "name": "John Doe",
      "age": 30,
      "city": "New York"
    },
    "source": "curl_example"
  }'
```

### Example: Query Data

```bash
curl http://localhost:5000/api/data/query?limit=10
```

### Example: Get Schema

```bash
curl http://localhost:5000/api/schema
```

### Example: Get Statistics

```bash
curl http://localhost:5000/api/stats
```

## Python API Client

See `examples/api_usage.py` for a complete Python example:

```bash
# Make sure server is running first
python run_server.py

# In another terminal
python examples/api_usage.py
```

## Troubleshooting

### Port Already in Use

If port 5000 is already in use, you can change it in `run_server.py`:

```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Change port to 5001
```

### Database Errors

If you encounter database errors, try deleting the `data/` directory and restarting the server:

```bash
rm -rf data/
python run_server.py
```

### Import Errors

Make sure all dependencies are installed:

```bash
pip install -r requirements.txt
```

## Next Steps

- Try processing different data structures to see schema evolution
- Explore the API endpoints using the web interface
- Check out the examples in the `examples/` directory
- Read the full documentation in `README.md`

