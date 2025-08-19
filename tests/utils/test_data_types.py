import pytest
from pydantic import ValidationError
import tempfile
from pathlib import Path

from utils.data_types import (
    StrictBaseModel,
    RecursiveContainer,
    DataContractCliImportFormat,
    DataComponentBase,
    DataComponentCli,
    DataLayout,
    DataLayoutCli,
    DataSpecLayout
)

from datacontract_specification.model import DataContractSpecification


class TestStrictBaseModel:
    """Test StrictBaseModel functionality"""
    
    def test_strict_validation(self):
        """Test that StrictBaseModel enforces strict type validation"""
        class TestModel(StrictBaseModel):
            value: int
        
        # Should work with correct type
        model = TestModel(value=42)
        assert model.value == 42
        
        # Should fail with wrong type (no coercion)
        with pytest.raises(ValidationError):
            TestModel(value="42") #type:ignore


class TestRecursiveContainer:
    """Test RecursiveContainer functionality"""
    
    def test_recursive_container_creation(self):
        """Test creating a RecursiveContainer with simple content"""
        container = RecursiveContainer(content=(1, 2, 3))
        assert container.content == (1, 2, 3)
    
    def test_recursive_container_nested(self):
        """Test creating nested RecursiveContainer structures"""
        inner = RecursiveContainer(content=(1, 2))
        outer = RecursiveContainer(content=(inner, 3, 4))
        assert len(outer.content) == 3
        assert isinstance(outer.content[0], RecursiveContainer)
        assert outer.content[0].content == (1, 2)
    
    def test_recursive_container_covariance(self):
        """Test covariance property of RecursiveContainer"""
        # This test demonstrates the covariant nature
        class Base:
            pass
        
        class Derived(Base):
            pass
        
        base_container = RecursiveContainer(content=(Base(),))
        derived_container = RecursiveContainer(content=(Derived(),))
        
        # Both should be valid RecursiveContainer instances
        assert isinstance(base_container, RecursiveContainer)
        assert isinstance(derived_container, RecursiveContainer)


class TestDataContractCliImportFormat:
    """Test DataContractCliImportFormat enum"""
    
    def test_all_formats_exist(self):
        """Test that all documented formats are available"""
        expected_formats = [
            "sql", "avro", "dbt", "dbml", "glue", "jsonschema", 
            "json", "bigquery", "odcs", "unity", "spark", 
            "iceberg", "parquet", "csv", "protobuf", "excel"
        ]
        
        for format_name in expected_formats:
            format_enum = getattr(DataContractCliImportFormat, format_name.upper())
            assert format_enum.value == format_name
    
    def test_string_representation(self):
        """Test that enum values can be converted to string"""
        assert str(DataContractCliImportFormat.CSV) == "csv"
        assert str(DataContractCliImportFormat.JSON) == "json"


class TestDataComponent:
    """Test DataComponentBase base class"""
    
    def test_data_component_instantiation_forbidden(self):
        """Test that DataComponentBase cannot be instantiated directly"""
        with tempfile.TemporaryDirectory() as td:
            temp_file = Path(td) / 'test.txt'
            temp_file.touch()
            
            with pytest.raises(NotImplementedError) as exc_info:
                DataComponentBase(file_path=temp_file, file_type=DataContractCliImportFormat.CSV)
            
            assert "Instantiatiing this class is not allowed" in str(exc_info.value)

    def test_invalid_subtype_creation(self):
        """DataComponent subclasses have their file_type attrs annotate with a specific Enum class"""
        with pytest.raises(TypeError):
            class InvalidDataComponent1(DataComponentBase):
                pass    
            

class TestDataComponentCli:
    """Test DataComponentCli class"""
    
    def test_data_component_cli_creation(self):
        """Test creating DataComponentCli with valid parameters"""
        with tempfile.TemporaryDirectory() as td:
            temp_file = Path(td) / 'test.csv'
            temp_file.touch()
            
            component = DataComponentCli(
                file_path=temp_file,
                file_type=DataContractCliImportFormat.CSV,
                file_info="Test CSV file"
            )
            
            assert component.file_path == temp_file
            assert component.file_type == DataContractCliImportFormat.CSV
            assert component.file_info == "Test CSV file"
    
    def test_data_component_cli_invalid_enum(self):
        """Test that DataComponentCli rejects invalid enum types"""
        with tempfile.TemporaryDirectory() as td:
            temp_file = Path(td) / 'test.xyz'
            temp_file.touch()
            
            class InvalidEnum:
                NEW_TYPE = 'xyz'
            
            with pytest.raises(ValidationError):
                DataComponentCli(file_path=temp_file, file_type=InvalidEnum.NEW_TYPE) #type:ignore
    
    def test_data_component_cli_optional_file_info(self):
        """Test that file_info is optional"""
        with tempfile.TemporaryDirectory() as td:
            temp_file = Path(td) / 'test.csv'
            temp_file.touch()
            
            component = DataComponentCli(
                file_path=temp_file,
                file_type=DataContractCliImportFormat.CSV
            )
            
            assert component.file_info is None


class TestDataLayout:
    """Test DataLayout class"""
    
    def test_data_layout_creation(self):
        """Test creating DataLayout with DataComponentBase instances"""
        with tempfile.TemporaryDirectory() as td:
            file1 = Path(td) / 'test1.csv'
            file2 = Path(td) / 'test2.json'
            file1.touch()
            file2.touch()
            
            component1 = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            component2 = DataComponentCli(
                file_path=file2,
                file_type=DataContractCliImportFormat.JSON
            )
            
            layout = DataLayout(content=(component1, component2))
            assert len(layout.content) == 2
            assert isinstance(layout.content[0], DataComponentCli)
            assert isinstance(layout.content[1], DataComponentCli)
            assert layout.content[0].file_type == DataContractCliImportFormat.CSV
            assert layout.content[1].file_type == DataContractCliImportFormat.JSON

    def test_hetergenous_layout_creation(self):
        """
        testing if different types of datacomponents can be used in the datalayout
        """
        from enum import Enum
        class tempenum(Enum):
            A='a'
        class TestDataComponent(DataComponentBase):
            file_type : tempenum # type: ignore
            
        with tempfile.TemporaryDirectory() as td:
            file_path = Path(td) /'temp.csv'
            file_path.touch()
            DataLayout(
                content=(
                    DataComponentCli(file_path=file_path, file_type=DataContractCliImportFormat.CSV),
                    TestDataComponent(file_path=file_path, file_type=tempenum.A)
                )
            )
            
    def test_inner_invalid_data_layout(self):
        """
        testing if one Datalayout can be instantiated when the container
        has an invalid element in one of the inner levels.
        """
        from utils.data_types import RecursiveContainer
        with tempfile.NamedTemporaryFile() as tf:
            file_path = Path(tf.name)
            with pytest.raises(ValidationError):
                DataLayout(
                    content=(
                        DataComponentCli(file_path=file_path, file_type=DataContractCliImportFormat.CSV),
                        RecursiveContainer[int]( #type:ignore
                            content=(
                                1,
                                RecursiveContainer[int](
                                    content=(
                                        2,
                                        3
                                    )
                                )
                            )
                        )
                    )
                )
        # raise NotImplementedError('Implement this!')
        
        
class TestDataLayoutCli:
    """Test DataLayoutCli class"""
    
    def test_data_layout_cli_creation(self):
        """Test creating DataLayoutCli with DataComponentCli instances"""
        with tempfile.TemporaryDirectory() as td:
            file1 = Path(td) / 'test1.csv'
            file2 = Path(td) / 'test2.json'
            file1.touch()
            file2.touch()
            
            component1 = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            component2 = DataComponentCli(
                file_path=file2,
                file_type=DataContractCliImportFormat.JSON
            )
            
            layout = DataLayoutCli(content=(component1, component2))
            assert len(layout.content) == 2
            assert all(isinstance(c, DataComponentCli) for c in layout.content)

    
    def test_data_layout_cli_non_cli_component(self):
        """Test if DataLayoutCli accepts DataComponents other than DataComponentCli"""
    
        from enum import Enum
        class tempenum(Enum):
            A='a'
        class TempComponent(DataComponentBase):
            file_type:tempenum #type:ignore
            pass
        
        with pytest.raises(ValidationError):
            with tempfile.NamedTemporaryFile() as tf:
                file_path = Path(tf.name)
                DataLayoutCli(
                    content=(
                        DataComponentCli(file_path=file_path, file_type=DataContractCliImportFormat.CSV),
                        DataLayoutCli( #type:ignore
                            content=(
                                TempComponent(file_path=file_path, file_type=tempenum.A),#type:ignore
                            )
                        )
                    )
                )

class TestDataSpecLayout:
    """Test DataSpecLayout class"""
    
    def test_data_spec_layout_creation(self):
        """Test creating DataSpecLayout with DataContractSpecification instances"""
        # Create a mock DataContractSpecification
        mock_spec = DataContractSpecification()
        layout = DataSpecLayout(content=(mock_spec,))
        assert len(layout.content) == 1
        assert isinstance(layout.content[0], DataContractSpecification)
    
    