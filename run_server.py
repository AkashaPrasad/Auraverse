#!/usr/bin/env python3
"""
Start the ETL Pipeline Web Server
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    print("=" * 70)
    print("Dynamic ETL Pipeline - Web Server")
    print("=" * 70)
    print("\n🚀 Starting server...")
    print(f"📍 Web UI: http://localhost:5000")
    print(f"📍 API Health: http://localhost:5000/api/health")
    print(f"📍 API Docs: http://localhost:5000/api/")
    print("\n📋 Available API Endpoints:")
    print("   POST /api/process - Process data")
    print("   POST /api/process/batch - Process batch of data")
    print("   GET  /api/schema - Get schema (optional ?version=X)")
    print("   GET  /api/schema/evolution - Get evolution summary")
    print("   GET  /api/schema/versions - Get all schema versions")
    print("   GET  /api/data/query - Query data (optional filters)")
    print("   GET  /api/data/<record_id> - Get specific record")
    print("   GET  /api/stats - Get statistics")
    print("\n" + "=" * 70)
    print("Press Ctrl+C to stop the server")
    print("=" * 70 + "\n")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
        sys.exit(0)

