"""
Storage Layer
Flexible storage with schema-on-read capability using SQLite with JSON columns.
"""

from typing import Any, Dict, List, Optional, Union
from datetime import datetime
import json
import sqlite3
import os
from pathlib import Path
import threading
from schema_evolution import SchemaEvolutionTracker


class FlexibleStorage:
    """Flexible storage layer with schema-on-read capability"""
    
    def __init__(self, db_path: str = "data/etl_pipeline.db", storage_dir: str = "data/"):
        """
        Initialize storage
        
        Args:
            db_path: Path to SQLite database
            storage_dir: Directory for storing data files
        """
        self.db_path = db_path
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.schema_dir = self.storage_dir / "schemas"
        self.schema_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir = self.storage_dir / "raw_data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self._lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with flexible schema"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Main data table with JSON column
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS data_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_id TEXT UNIQUE,
                    data_json TEXT NOT NULL,
                    schema_version INTEGER,
                    source TEXT,
                    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Schema versions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS schema_versions (
                    version INTEGER PRIMARY KEY,
                    schema_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fields_count INTEGER,
                    changes_summary TEXT
                )
            """)
            
            # Indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_record_id ON data_records(record_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_schema_version ON data_records(schema_version)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_source ON data_records(source)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_ingested_at ON data_records(ingested_at)
            """)
            
            conn.commit()
    
    def store(self, data: Dict[str, Any], record_id: Optional[str] = None, 
              schema_version: Optional[int] = None, source: str = "unknown") -> str:
        """
        Store data record
        
        Args:
            data: Data dictionary to store
            record_id: Unique record identifier (auto-generated if None)
            schema_version: Schema version number
            source: Data source identifier
            
        Returns:
            Record ID
        """
        if record_id is None:
            record_id = f"record_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        data_json = json.dumps(data, default=str)
        
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if record exists
                cursor.execute("SELECT id FROM data_records WHERE record_id = ?", (record_id,))
                exists = cursor.fetchone()
                
                if exists:
                    # Update existing record
                    cursor.execute("""
                        UPDATE data_records 
                        SET data_json = ?, schema_version = ?, source = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE record_id = ?
                    """, (data_json, schema_version, source, record_id))
                else:
                    # Insert new record
                    cursor.execute("""
                        INSERT INTO data_records (record_id, data_json, schema_version, source)
                        VALUES (?, ?, ?, ?)
                    """, (record_id, data_json, schema_version, source))
                
                conn.commit()
        
        # Also save raw data as JSON file
        raw_data_path = self.data_dir / f"{record_id}.json"
        with open(raw_data_path, 'w') as f:
            json.dump(data, f, default=str, indent=2)
        
        return record_id
    
    def store_schema(self, schema: Dict[str, Any]) -> int:
        """
        Store schema version
        
        Args:
            schema: Schema dictionary
            
        Returns:
            Schema version number
        """
        version = schema.get("version", 1)
        schema_json = json.dumps(schema, default=str, indent=2)
        fields_count = len(schema.get("fields", {}))
        changes_summary = json.dumps(schema.get("changes", {}), default=str)
        
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT OR REPLACE INTO schema_versions 
                    (version, schema_json, fields_count, changes_summary)
                    VALUES (?, ?, ?, ?)
                """, (version, schema_json, fields_count, changes_summary))
                
                conn.commit()
        
        # Also save schema as JSON file
        schema_path = self.schema_dir / f"schema_v{version}.json"
        with open(schema_path, 'w') as f:
            json.dump(schema, f, default=str, indent=2)
        
        return version
    
    def retrieve(self, record_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve data record by ID
        
        Args:
            record_id: Record identifier
            
        Returns:
            Data dictionary or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT data_json, schema_version, source, ingested_at, updated_at
                FROM data_records
                WHERE record_id = ?
            """, (record_id,))
            
            row = cursor.fetchone()
            if row:
                data = json.loads(row["data_json"])
                data["_metadata"] = {
                    "record_id": record_id,
                    "schema_version": row["schema_version"],
                    "source": row["source"],
                    "ingested_at": row["ingested_at"],
                    "updated_at": row["updated_at"]
                }
                return data
            return None
    
    def query(self, filters: Optional[Dict[str, Any]] = None, 
              limit: Optional[int] = None, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Query data records with flexible filtering
        
        Args:
            filters: Filter dictionary (e.g., {"source": "api", "schema_version": 2})
            limit: Maximum number of records to return
            offset: Offset for pagination
            
        Returns:
            List of data dictionaries
        """
        query = "SELECT record_id, data_json, schema_version, source, ingested_at FROM data_records"
        params = []
        conditions = []
        
        if filters:
            if "source" in filters:
                conditions.append("source = ?")
                params.append(filters["source"])
            if "schema_version" in filters:
                conditions.append("schema_version = ?")
                params.append(filters["schema_version"])
            if "record_id" in filters:
                conditions.append("record_id = ?")
                params.append(filters["record_id"])
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY ingested_at DESC"
        
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        results = []
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(query, params)
            
            for row in cursor.fetchall():
                data = json.loads(row["data_json"])
                data["_metadata"] = {
                    "record_id": row["record_id"],
                    "schema_version": row["schema_version"],
                    "source": row["source"],
                    "ingested_at": row["ingested_at"]
                }
                results.append(data)
        
        return results
    
    def get_schema(self, version: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Get schema version
        
        Args:
            version: Schema version number (returns latest if None)
            
        Returns:
            Schema dictionary or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if version is None:
                # Get latest schema
                cursor.execute("""
                    SELECT schema_json FROM schema_versions
                    ORDER BY version DESC
                    LIMIT 1
                """)
            else:
                cursor.execute("""
                    SELECT schema_json FROM schema_versions
                    WHERE version = ?
                """, (version,))
            
            row = cursor.fetchone()
            if row:
                return json.loads(row[0])
            return None
    
    def get_all_schemas(self) -> List[Dict[str, Any]]:
        """Get all schema versions"""
        schemas = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT schema_json FROM schema_versions
                ORDER BY version ASC
            """)
            
            for row in cursor.fetchall():
                schemas.append(json.loads(row[0]))
        
        return schemas
    
    def schema_on_read(self, record_id: str, target_schema: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Read data and transform to target schema (schema-on-read)
        
        Args:
            record_id: Record identifier
            target_schema: Target schema (uses latest if None)
            
        Returns:
            Transformed data dictionary
        """
        # Retrieve data
        data = self.retrieve(record_id)
        if data is None:
            raise ValueError(f"Record {record_id} not found")
        
        # Remove metadata for transformation
        metadata = data.pop("_metadata", {})
        original_data = data.copy()
        
        # Get target schema
        if target_schema is None:
            target_schema = self.get_schema()
        
        if target_schema is None:
            # No schema available, return original data
            data["_metadata"] = metadata
            return data
        
        # Transform data to target schema
        schema_fields = target_schema.get("fields", {})
        transformed = {}
        
        # Map fields from original data to target schema
        for field_name, field_def in schema_fields.items():
            if field_name in data:
                transformed[field_name] = data[field_name]
            else:
                transformed[field_name] = None
        
        # Add any extra fields from original data
        for key, value in data.items():
            if key not in transformed and not key.startswith("_"):
                transformed[f"_extra_{key}"] = value
        
        transformed["_metadata"] = metadata
        transformed["_original_data"] = original_data
        transformed["_target_schema_version"] = target_schema.get("version")
        
        return transformed
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total records
            cursor.execute("SELECT COUNT(*) FROM data_records")
            total_records = cursor.fetchone()[0]
            
            # Records by schema version
            cursor.execute("""
                SELECT schema_version, COUNT(*) as count
                FROM data_records
                GROUP BY schema_version
                ORDER BY schema_version
            """)
            records_by_schema = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Records by source
            cursor.execute("""
                SELECT source, COUNT(*) as count
                FROM data_records
                GROUP BY source
                ORDER BY count DESC
            """)
            records_by_source = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Total schema versions
            cursor.execute("SELECT COUNT(*) FROM schema_versions")
            total_schemas = cursor.fetchone()[0]
            
            # Latest schema version
            cursor.execute("SELECT MAX(version) FROM schema_versions")
            latest_schema = cursor.fetchone()[0]
            
            return {
                "total_records": total_records,
                "total_schemas": total_schemas,
                "latest_schema_version": latest_schema,
                "records_by_schema_version": records_by_schema,
                "records_by_source": records_by_source
            }

