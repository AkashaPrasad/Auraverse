# Dynamic ETL Pipeline for Unstructured Data

A flexible ETL pipeline that handles completely unstructured input data and generates dynamic schemas on-the-fly as data evolves over time.

## Features

- **Dynamic Schema Inference**: Automatically detects data structure from unstructured input
- **Schema Evolution Tracking**: Handles schema changes as data evolves over time
- **Flexible Storage**: Stores data with schema-on-read capability using SQLite with JSON columns
- **Adaptive Transformation**: Transforms data based on detected and evolving schemas
- **Schema Versioning**: Tracks schema history and versions

## Architecture

```
┌─────────────┐
│   Extract   │ → Read unstructured data (JSON, CSV, text, etc.)
└──────┬──────┘
       │
┌──────▼──────┐
│  Transform  │ → Infer schema → Track evolution → Normalize data
└──────┬──────┘
       │
┌──────▼──────┐
│    Load     │ → Store data with schema metadata
└─────────────┘
```

## Components

1. **Schema Inference Engine**: Analyzes unstructured data and generates schemas
2. **Schema Evolution Tracker**: Monitors and records schema changes
3. **Data Transformer**: Transforms data based on current schema
4. **Storage Layer**: Flexible storage with schema-on-read support
5. **ETL Pipeline Orchestrator**: Coordinates the entire pipeline

## Usage

```python
from etl_pipeline import DynamicETLPipeline

# Initialize pipeline
pipeline = DynamicETLPipeline(storage_path="data/")

# Process unstructured data
data = {
    "name": "John Doe",
    "age": 30,
    "city": "New York"
}
pipeline.process(data)

# Process data with different structure (schema evolves)
data2 = {
    "name": "Jane Smith",
    "email": "jane@example.com",
    "salary": 50000
}
pipeline.process(data2)
```

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Web Interface (Recommended)

```bash
# Install dependencies
pip install -r requirements.txt

# Start the web server
python run_server.py

# Open your browser to http://localhost:5000
```

The web interface provides:
- **Process Data**: Submit unstructured data for processing
- **Query Data**: Search and retrieve stored records
- **Schema View**: View current schema and evolution history
- **Statistics**: Monitor pipeline performance and storage stats

### Command Line

```bash
# Install dependencies
pip install -r requirements.txt

# Run quickstart example
python run_example.py

# Run advanced examples
python examples/schema_evolution.py
python examples/unstructured_data.py

# Run tests
python -m pytest tests/test_pipeline.py
```

## Web API Endpoints

The web server exposes the following REST API endpoints:

- `GET /` - Web UI
- `GET /api/health` - Health check
- `POST /api/process` - Process single data record
- `POST /api/process/batch` - Process batch of data records
- `GET /api/schema` - Get schema (optional `?version=X`)
- `GET /api/schema/evolution` - Get schema evolution summary
- `GET /api/schema/versions` - Get all schema versions
- `GET /api/data/query` - Query data with filters
- `GET /api/data/<record_id>` - Get specific record by ID
- `GET /api/stats` - Get pipeline and storage statistics

## Examples

### Basic Usage
```python
from etl_pipeline import DynamicETLPipeline

# Initialize pipeline
pipeline = DynamicETLPipeline(storage_path="data/")

# Process data - schema is inferred automatically
data1 = {"name": "John", "age": 30}
result1 = pipeline.process(data1, source="batch1")

# Process data with new fields - schema evolves automatically
data2 = {"name": "Jane", "email": "jane@example.com"}
result2 = pipeline.process(data2, source="batch2")

# Query stored data
records = pipeline.query_data(limit=10)

# Get schema evolution summary
summary = pipeline.get_evolution_summary()
```

### Schema Evolution
The pipeline automatically handles schema evolution:
- New fields are added to the schema
- Type changes are tracked and resolved
- Nested structures are supported
- Array fields are handled
- Schema versions are maintained

### Storage
Data is stored in SQLite with JSON columns, enabling:
- Schema-on-read capability
- Flexible querying
- Schema version tracking
- Efficient storage of unstructured data

## Project Structure

```
Auraverse_v1/
├── __init__.py                 # Package initialization
├── schema_inference.py         # Schema inference engine
├── schema_evolution.py         # Schema evolution tracker
├── data_transformer.py         # Data transformer
├── storage.py                  # Flexible storage layer
├── etl_pipeline.py             # Main ETL pipeline orchestrator
├── app.py                      # Flask web API server
├── run_server.py               # Server startup script
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── run_example.py              # Quickstart example
├── templates/                  # Web UI templates
│   └── index.html
├── static/                     # Static web assets
├── data/                       # Data storage directory
├── examples/                   # Example scripts
│   ├── basic_usage.py
│   ├── schema_evolution.py
│   └── unstructured_data.py
└── tests/                      # Unit tests
    └── test_pipeline.py
```

## Key Features

### 1. Dynamic Schema Inference
- Automatically detects data types (string, integer, float, boolean, date, array, object)
- Handles nested structures
- Supports arrays of objects
- Detects nullable fields

### 2. Schema Evolution
- Tracks schema changes over time
- Maintains schema version history
- Handles type conflicts
- Records field-level changes
- Supports schema merging

### 3. Flexible Data Transformation
- Normalizes data types
- Fills missing fields
- Handles nested structures
- Supports flattening/unflattening
- Preserves original data

### 4. Schema-on-Read Storage
- Stores data in flexible JSON format
- Queries data with filters
- Retrieves data by schema version
- Transforms data to target schema on read
- Maintains schema metadata

### 5. ETL Pipeline
- Extracts data from various sources
- Transforms data based on schema
- Loads data into storage
- Supports batch processing
- Tracks processing statistics

## Use Cases

1. **Web Scraping**: Handle scraped data with unpredictable structure
2. **API Integration**: Process API responses with evolving schemas
3. **Data Migration**: Migrate data with unknown or changing structure
4. **Data Lake**: Store unstructured data with dynamic schemas
5. **Real-time Processing**: Process streaming data with varying structure

## Limitations

- SQLite storage may not scale to very large datasets (consider PostgreSQL with JSONB for production)
- Schema inference is based on sample data (first N records)
- Type normalization may lose precision in some cases
- Complex nested structures may require custom handling

## Future Enhancements

- Support for streaming data processing
- Distributed storage backends (PostgreSQL, MongoDB)
- Advanced type inference (ML-based)
- Schema validation rules
- Data quality metrics
- Visualization of schema evolution

## License

This project is provided as-is for demonstration purposes.


