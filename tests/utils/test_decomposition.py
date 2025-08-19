import pytest
import tempfile
import sqlite3
import pandas as pd
from pathlib import Path

from utils.decomposition import (
    DataDecomposerBase,
    DataDecomposerCliAgentic,
    DataDecomposerDblite
)
from utils.data_types import (
    DataLayoutCli,
    DataComponentCli,
    DataContractCliImportFormat
)


class TestDataDecomposerBase:
    """Test DataDecomposerBase class"""
    
    def test_data_decomposer_base_instantiation(self):
        """Test that DataDecomposerBase can be instantiated with valid path"""
        with tempfile.NamedTemporaryFile(suffix='.dblite', delete=True) as tmp_file:
            tmp_path = Path(tmp_file.name)
            decomposer = DataDecomposerBase(data_product_path=tmp_path)
            assert decomposer.data_product_path == tmp_path
    
    def test_data_decomposer_base_decompose_not_implemented(self):
        """Test that decompose method raises NotImplementedError"""
        with tempfile.NamedTemporaryFile(suffix='.dblite', delete=True) as tmp_file:
            tmp_path = Path(tmp_file.name)
            decomposer = DataDecomposerBase(data_product_path=tmp_path)
            with pytest.raises(NotImplementedError) as exc_info:
                decomposer.decompose()
            assert "This class is meant to be extended" in str(exc_info.value)
    
    def test_data_decomposer_base_invalid_path(self):
        """Test that DataDecomposerBase validates file path"""
        with pytest.raises(ValueError):
            DataDecomposerBase(data_product_path="nonexistent_file.dblite") #type:ignore


class TestDataDecomposerCliAgentic:
    """Test DataDecomposerCliAgentic class"""
    
    def test_data_decomposer_cli_agentic_instantiation(self):
        """Test that DataDecomposerCliAgentic can be instantiated"""
        raise NotImplementedError('Implement this') # agent:ignore

    def test_data_decomposer_cli_agentic_decomposition(self):
        raise NotImplementedError('Implement this') # agent:ignore


class TestDataDecomposerDblite:
    """Test DataDecomposerDblite class"""
    
    def create_test_dblite(self, temp_dir: Path) -> Path:
        """Helper method to create a test .dblite file"""
        dblite_path = temp_dir / "test.dblite"
        
        # Create SQLite database
        conn = sqlite3.connect(dblite_path)
        cursor = conn.cursor()
        
        # Create test tables
        cursor.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE
            )
        """)
        
        cursor.execute("""
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                amount REAL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Insert test data
        cursor.execute("INSERT INTO users (id, name, email) VALUES (1, 'John Doe', 'john@example.com')")
        cursor.execute("INSERT INTO users (id, name, email) VALUES (2, 'Jane Smith', 'jane@example.com')")
        cursor.execute("INSERT INTO orders (id, user_id, amount) VALUES (1, 1, 100.50)")
        cursor.execute("INSERT INTO orders (id, user_id, amount) VALUES (2, 2, 200.75)")
        
        conn.commit()
        conn.close()
        
        return dblite_path
    
    def test_data_decomposer_dblite_instantiation(self):
        """Test that DataDecomposerDblite can be instantiated with valid .dblite file"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            dblite_path = self.create_test_dblite(temp_path)
            
            decomposer = DataDecomposerDblite(data_product_path=dblite_path)
            assert decomposer.data_product_path == dblite_path
    
    def test_data_decomposer_dblite_invalid_file_extension(self):
        """Test that DataDecomposerDblite rejects non-.dblite files"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=True) as tmp_file:
            tmp_path = Path(tmp_file.name)
            with pytest.raises(AssertionError):
                decomposer=DataDecomposerDblite(data_product_path=tmp_path)
                decomposer.decompose()
   
    def test_data_decomposer_dblite_decompose(self):
        """Test that decompose method creates CSV files and returns DataLayoutCli"""
        from utils.misc import OUTPUT_DIR
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            dblite_path = self.create_test_dblite(temp_path)
            
            decomposer = DataDecomposerDblite(data_product_path=dblite_path)
            data_layout = decomposer.decompose()
            
            # Check that DataLayoutCli is returned
            assert isinstance(data_layout, DataLayoutCli)
            DataLayoutCli.model_validate(data_layout)
            assert len(data_layout.content) == 2  # Two tables: users and orders
            
            # Check that CSV files were created
            file_name = dblite_path.name.split('.')[0]
            csv_dir = OUTPUT_DIR / file_name
            assert csv_dir.exists()
            
            users_csv = csv_dir / "users.csv"
            orders_csv = csv_dir / "orders.csv"
            
            assert users_csv.exists()
            assert orders_csv.exists()
            
            # Check that DataComponentCli instances are created correctly
            for component in data_layout.content:
                assert isinstance(component, DataComponentCli)
                assert component.file_type == DataContractCliImportFormat.CSV
                assert component.file_path.exists()
                assert component.file_info is not None
                assert "table about" in component.file_info
    
    def test_data_decomposer_dblite_decompose_empty_database(self):
        """Test decompose method with empty database"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            dblite_path = temp_path / "empty.dblite"
            
            # Create empty SQLite database
            conn = sqlite3.connect(dblite_path)
            conn.close()
            
            decomposer = DataDecomposerDblite(data_product_path=dblite_path)
            
            with pytest.raises(ValueError):
                decomposer.decompose()
                
    def test_data_decomposer_dblite_decompose_with_complex_data(self):
        """Test decompose method with complex data types"""
        from utils.misc import OUTPUT_DIR
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            dblite_path = temp_path / "complex.dblite"
            
            # Create SQLite database with complex data
            conn = sqlite3.connect(dblite_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE complex_data (
                    id INTEGER PRIMARY KEY,
                    text_field TEXT,
                    real_field REAL,
                    blob_field BLOB,
                    date_field DATE
                )
            """)
            
            cursor.execute("""
                INSERT INTO complex_data (id, text_field, real_field, date_field) 
                VALUES (1, 'test text', 3.14159, '2023-01-01')
            """)
            
            conn.commit()
            conn.close()
            
            decomposer = DataDecomposerDblite(data_product_path=dblite_path)
            data_layout = decomposer.decompose()
            
            assert isinstance(data_layout, DataComponentCli)
            
            csv_file = data_layout.file_path
            assert csv_file.exists()
            
            # Read CSV and verify data
            df = pd.read_csv(csv_file)
            assert len(df) == 1
            assert df.iloc[0]['text_field'] == 'test text'
            assert df.iloc[0]['real_field'] == 3.14159
    
    def test_data_decomposer_dblite_preserves_row_count(self):
        """Test that decompose method preserves row_count"""
        from utils.misc import OUTPUT_DIR
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            dblite_path = self.create_test_dblite(temp_path)
            
            decomposer = DataDecomposerDblite(data_product_path=dblite_path)
            decomposer.decompose()
            
            # Verify that all data from the original database is preserved
            conn = sqlite3.connect(dblite_path)
            cursor = conn.cursor()
            
            # Get original data
            cursor.execute("SELECT COUNT(*) FROM users")
            original_users_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM orders")
            original_orders_count = cursor.fetchone()[0]
            
            conn.close()
            
            # Check CSV files have the same data
            file_name = dblite_path.name.split('.')[0]
            csv_dir = OUTPUT_DIR / file_name
            users_df = pd.read_csv(csv_dir / "users.csv")
            orders_df = pd.read_csv(csv_dir / "orders.csv")
            
            assert len(users_df) == original_users_count
            assert len(orders_df) == original_orders_count 
            