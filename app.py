"""
Flask Web API for Dynamic ETL Pipeline
Provides REST API endpoints for interacting with the ETL pipeline.
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
from pathlib import Path

from etl_pipeline import DynamicETLPipeline

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
CORS(app)  # Enable CORS for API access

# Initialize pipeline
pipeline = DynamicETLPipeline(storage_path="data/")


@app.route('/')
def index():
    """Serve the main web UI"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/process', methods=['POST'])
def process_data():
    """
    Process data through the ETL pipeline
    
    Request body:
    {
        "data": {...},  # Data to process
        "source": "string",  # Optional source identifier
        "normalize": true,  # Optional, default true
        "fill_missing": true,  # Optional, default true
        "record_id": "string"  # Optional record ID
    }
    """
    try:
        body = request.get_json()
        
        if not body or 'data' not in body:
            return jsonify({
                "success": False,
                "error": "Missing 'data' field in request body"
            }), 400
        
        data = body['data']
        source = body.get('source', 'api')
        normalize = body.get('normalize', True)
        fill_missing = body.get('fill_missing', True)
        record_id = body.get('record_id')
        
        result = pipeline.process(
            data=data,
            source=source,
            normalize=normalize,
            fill_missing=fill_missing,
            record_id=record_id
        )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/process/batch', methods=['POST'])
def process_batch():
    """
    Process multiple data items in batch
    
    Request body:
    {
        "data_list": [...],  # Array of data items
        "source": "string",  # Optional source identifier
        "normalize": true,  # Optional, default true
        "fill_missing": true  # Optional, default true
    }
    """
    try:
        body = request.get_json()
        
        if not body or 'data_list' not in body:
            return jsonify({
                "success": False,
                "error": "Missing 'data_list' field in request body"
            }), 400
        
        data_list = body['data_list']
        source = body.get('source', 'api')
        normalize = body.get('normalize', True)
        fill_missing = body.get('fill_missing', True)
        
        results = pipeline.batch_process(
            data_list=data_list,
            source=source,
            normalize=normalize,
            fill_missing=fill_missing
        )
        
        return jsonify({
            "success": True,
            "results": results,
            "count": len(results),
            "processed_at": datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/schema', methods=['GET'])
def get_schema():
    """
    Get schema information
    
    Query parameters:
    - version: Optional schema version number (returns latest if not specified)
    """
    try:
        version = request.args.get('version', type=int)
        schema = pipeline.get_schema(version)
        
        if schema is None:
            return jsonify({
                "success": False,
                "error": f"Schema version {version} not found" if version else "No schema available"
            }), 404
        
        return jsonify({
            "success": True,
            "schema": schema
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/schema/evolution', methods=['GET'])
def get_evolution_summary():
    """Get schema evolution summary"""
    try:
        summary = pipeline.get_evolution_summary()
        return jsonify({
            "success": True,
            "summary": summary
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/data/query', methods=['GET', 'POST'])
def query_data():
    """
    Query stored data
    
    GET: Query parameters for filters
    POST: JSON body with filters, limit, offset
    """
    try:
        if request.method == 'GET':
            filters = {}
            if request.args.get('source'):
                filters['source'] = request.args.get('source')
            if request.args.get('schema_version'):
                filters['schema_version'] = request.args.get('schema_version', type=int)
            if request.args.get('record_id'):
                filters['record_id'] = request.args.get('record_id')
            
            limit = request.args.get('limit', type=int)
            offset = request.args.get('offset', type=int, default=0)
        else:
            body = request.get_json() or {}
            filters = body.get('filters', {})
            limit = body.get('limit')
            offset = body.get('offset', 0)
        
        records = pipeline.query_data(filters=filters, limit=limit, offset=offset)
        
        return jsonify({
            "success": True,
            "records": records,
            "count": len(records),
            "filters": filters
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/data/<record_id>', methods=['GET'])
def get_record(record_id):
    """Get a specific record by ID"""
    try:
        if pipeline.storage is None:
            return jsonify({
                "success": False,
                "error": "Storage not enabled"
            }), 400
        
        record = pipeline.storage.retrieve(record_id)
        
        if record is None:
            return jsonify({
                "success": False,
                "error": f"Record {record_id} not found"
            }), 404
        
        return jsonify({
            "success": True,
            "record": record
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get pipeline and storage statistics"""
    try:
        storage_stats = pipeline.get_storage_stats()
        evolution_summary = pipeline.get_evolution_summary()
        
        return jsonify({
            "success": True,
            "storage": storage_stats,
            "evolution": evolution_summary,
            "pipeline": {
                "processed_count": pipeline.stats["processed_count"],
                "error_count": pipeline.stats["error_count"],
                "sources": list(pipeline.stats["sources"])
            }
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/schema/versions', methods=['GET'])
def get_all_schemas():
    """Get all schema versions"""
    try:
        if pipeline.storage is None:
            return jsonify({
                "success": False,
                "error": "Storage not enabled"
            }), 400
        
        schemas = pipeline.storage.get_all_schemas()
        
        return jsonify({
            "success": True,
            "schemas": schemas,
            "count": len(schemas)
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    print("=" * 70)
    print("Dynamic ETL Pipeline - Web API Server")
    print("=" * 70)
    print(f"Server starting on http://localhost:5000")
    print(f"API documentation available at http://localhost:5000/api/health")
    print("=" * 70)
    
    app.run(host='0.0.0.0', port=5000, debug=True)

