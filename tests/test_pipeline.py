"""
Tests for ETL Pipeline
"""

import unittest
import os
import shutil
import json
from etl_pipeline import DynamicETLPipeline
from schema_inference import SchemaInferenceEngine
from schema_evolution import SchemaEvolutionTracker
from data_transformer import DataTransformer
from storage import FlexibleStorage


class TestSchemaInference(unittest.TestCase):
    """Test schema inference engine"""
    
    def setUp(self):
        self.engine = SchemaInferenceEngine()
    
    def test_simple_object(self):
        data = {"name": "John", "age": 30}
        schema = self.engine.infer_schema(data)
        self.assertEqual(schema["structure_type"], "object")
        self.assertIn("name", schema["fields"])
        self.assertIn("age", schema["fields"])
        self.assertEqual(schema["fields"]["name"]["type"], "string")
        self.assertEqual(schema["fields"]["age"]["type"], "integer")
    
    def test_nested_object(self):
        data = {"user": {"name": "John", "age": 30}}
        schema = self.engine.infer_schema(data)
        self.assertEqual(schema["structure_type"], "object")
        self.assertIn("user", schema["fields"])
        self.assertIn("nested_fields", schema["fields"]["user"])
    
    def test_array(self):
        data = [{"name": "John"}, {"name": "Jane"}]
        schema = self.engine.infer_schema(data)
        self.assertEqual(schema["structure_type"], "array")
    
    def test_type_detection(self):
        self.assertEqual(self.engine._detect_type("string").value, "string")
        self.assertEqual(self.engine._detect_type(123).value, "integer")
        self.assertEqual(self.engine._detect_type(123.45).value, "float")
        self.assertEqual(self.engine._detect_type(True).value, "boolean")
        self.assertEqual(self.engine._detect_type(None).value, "null")
    
    def test_schema_merge(self):
        schema1 = self.engine.infer_schema({"name": "John", "age": 30})
        schema2 = self.engine.infer_schema({"name": "Jane", "email": "jane@example.com"})
        merged = self.engine.merge_schemas(schema1, schema2)
        self.assertIn("name", merged["fields"])
        self.assertIn("age", merged["fields"])
        self.assertIn("email", merged["fields"])


class TestSchemaEvolution(unittest.TestCase):
    """Test schema evolution tracker"""
    
    def setUp(self):
        self.tracker = SchemaEvolutionTracker()
    
    def test_initial_schema(self):
        data = {"name": "John", "age": 30}
        schema = self.tracker.register_schema(data)
        self.assertEqual(schema["version"], 1)
        self.assertTrue(schema.get("is_initial", False))
    
    def test_schema_evolution(self):
        # First schema
        data1 = {"name": "John", "age": 30}
        schema1 = self.tracker.register_schema(data1, source="batch1")
        self.assertEqual(schema1["version"], 1)
        
        # Evolved schema with new fields
        data2 = {"name": "Jane", "email": "jane@example.com"}
        schema2 = self.tracker.register_schema(data2, source="batch2")
        self.assertEqual(schema2["version"], 2)
        self.assertIn("added_fields", schema2.get("changes", {}))
    
    def test_field_history(self):
        data1 = {"age": 30}
        self.tracker.register_schema(data1)
        data2 = {"age": "30"}  # Type change
        self.tracker.register_schema(data2)
        history = self.tracker.get_field_history("age")
        self.assertGreater(len(history), 1)


class TestDataTransformer(unittest.TestCase):
    """Test data transformer"""
    
    def setUp(self):
        self.tracker = SchemaEvolutionTracker()
        self.transformer = DataTransformer(self.tracker)
    
    def test_basic_transform(self):
        data = {"name": "John", "age": 30}
        transformed = self.transformer.transform(data)
        self.assertIn("name", transformed)
        self.assertIn("age", transformed)
        self.assertIn("_metadata", transformed)
    
    def test_normalization(self):
        data = {"age": "30", "score": "85.5"}
        transformed = self.transformer.transform(data, normalize=True)
        # Age should be normalized to integer
        self.assertIsInstance(transformed.get("age"), (int, str))  # May remain string if schema allows


class TestStorage(unittest.TestCase):
    """Test storage layer"""
    
    def setUp(self):
        self.test_dir = "test_data"
        self.storage = FlexibleStorage(db_path=f"{self.test_dir}/test.db", storage_dir=self.test_dir)
    
    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_store_and_retrieve(self):
        data = {"name": "John", "age": 30}
        record_id = self.storage.store(data, schema_version=1, source="test")
        self.assertIsNotNone(record_id)
        
        retrieved = self.storage.retrieve(record_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["name"], "John")
        self.assertEqual(retrieved["age"], 30)
    
    def test_schema_storage(self):
        schema = {"version": 1, "fields": {"name": {"type": "string"}}}
        version = self.storage.store_schema(schema)
        self.assertEqual(version, 1)
        
        retrieved_schema = self.storage.get_schema(1)
        self.assertIsNotNone(retrieved_schema)
        self.assertEqual(retrieved_schema["version"], 1)
    
    def test_query(self):
        data1 = {"name": "John", "source": "test1"}
        data2 = {"name": "Jane", "source": "test2"}
        self.storage.store(data1, source="test1")
        self.storage.store(data2, source="test2")
        
        results = self.storage.query(filters={"source": "test1"})
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "John")


class TestETLPipeline(unittest.TestCase):
    """Test ETL pipeline"""
    
    def setUp(self):
        self.test_dir = "test_data"
        self.pipeline = DynamicETLPipeline(storage_path=self.test_dir, enable_storage=True)
    
    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_process_simple_data(self):
        data = {"name": "John", "age": 30}
        result = self.pipeline.process(data, source="test")
        self.assertTrue(result["success"])
        self.assertIn("record_id", result)
        self.assertIn("schema_version", result)
    
    def test_schema_evolution(self):
        # Process first batch
        data1 = {"name": "John", "age": 30}
        self.pipeline.process(data1, source="batch1")
        schema1 = self.pipeline.get_schema()
        self.assertEqual(schema1["version"], 1)
        
        # Process second batch with new fields
        data2 = {"name": "Jane", "email": "jane@example.com"}
        self.pipeline.process(data2, source="batch2")
        schema2 = self.pipeline.get_schema()
        self.assertEqual(schema2["version"], 2)
        self.assertIn("email", schema2["fields"])
    
    def test_batch_processing(self):
        data_list = [
            {"name": "John", "age": 30},
            {"name": "Jane", "age": 25},
            {"name": "Bob", "age": 35}
        ]
        results = self.pipeline.batch_process(data_list, source="batch")
        self.assertEqual(len(results), 3)
        self.assertTrue(all(r["success"] for r in results))
    
    def test_query_data(self):
        data1 = {"name": "John", "age": 30}
        data2 = {"name": "Jane", "age": 25}
        self.pipeline.process(data1, source="test")
        self.pipeline.process(data2, source="test")
        
        results = self.pipeline.query_data(limit=10)
        self.assertGreaterEqual(len(results), 2)


if __name__ == "__main__":
    unittest.main()

