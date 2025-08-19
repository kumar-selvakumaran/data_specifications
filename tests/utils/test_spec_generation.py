import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock 

from utils.spec_generation import (
    DataContractGeneratorBase,
    DataContractGeneratorDCCLI,
    yield_data_components
)
from utils.data_types import (
    # DataLayoutLike,
    DataLayoutCli,
    DataLayout,
    DataSpecLayout,
    # DataComponentBase,
    DataComponentCli,
    DataContractCliImportFormat
)

from datacontract_specification.model import DataContractSpecification

# from open_data_contract_standard.model import OpenDataContractStandard


class TestDataContractGeneratorBase:
    """Test DataContractGeneratorBase class"""
    
    def test_data_contract_generator_base_instantiation_unallowed(self):
        """Test that DataContractGeneratorBase can be instantiated with valid data_layout"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            file1 = temp_path / "test1.csv"
            file1.touch()
            with pytest.raises(NotImplementedError):
                DataContractGeneratorBase(
                    data_layout=DataLayout(
                        content=(
                            DataComponentCli(
                                file_path=file1,
                                file_type=DataContractCliImportFormat.CSV
                            ),
                        )
                    )
                )
            
    
    def test_data_contract_generator_base_gen_data_contracts_not_implemented(self):
        """Test that gen_data_contracts method raises NotImplementedError"""
        class TestDataContractGenerator(DataContractGeneratorBase):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            file1 = temp_path / "test1.csv"
            file1.touch()
            
            component = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            
            data_layout = DataLayoutCli(content=(component,))
            generator = TestDataContractGenerator(data_layout=data_layout)
            
            with pytest.raises(NotImplementedError) as exc_info:
                generator.gen_data_contracts()
            assert "forgot to override gen_data_contracts" in str(exc_info.value)


class TestDataContractGeneratorDCCLI:
    """Test DataContractGeneratorDCCLI class"""
    
    def create_test_data_layout(self, temp_dir: Path) -> DataLayoutCli:
        """Helper method to create a test DataLayoutCli"""
        file1 = temp_dir / "test1.csv"
        file2 = temp_dir / "test2.json"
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
        
        return DataLayoutCli(content=(component1, component2))
    
    def test_data_contract_generator_dccli_instantiation(self):
        """Test that DataContractGeneratorDCCLI can be instantiated"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            data_layout = self.create_test_data_layout(temp_path)
            
            generator = DataContractGeneratorDCCLI(data_layout=data_layout)
            assert generator.data_layout == data_layout
    
    @patch('utils.spec_generation.DataContract')
    def test_gen_data_contracts_single_component(self, mock_data_contract_class):
        """Test gen_data_contracts method with single DataComponentCli"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            file1 = temp_path / "test1.csv"
            file1.touch()
            
            component = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            
            # Mock DataContract
            mock_data_contract = Mock()
            mock_spec = Mock(spec=DataContractSpecification)
            mock_data_contract.import_from_source.return_value = mock_spec
            mock_data_contract_class.return_value = mock_data_contract
            mock_data_contract_class.init.return_value = Mock()
            
            generator = DataContractGeneratorDCCLI(data_layout=DataLayoutCli(content=(component,)))
            
            test_result = generator.gen_data_contracts()
            assert isinstance(test_result, DataContractSpecification)
            assert test_result == mock_spec
    
    def test_gen_data_contracts_nested_layout(self):
        """Test _rec_get_data_specs method with nested DataLayoutCli"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create nested structure
            file1 = temp_path / "test1.csv"
            file2 = temp_path / "test2.csv"
            file1.touch()
            file2.touch()
            
            component1 = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            component2 = DataComponentCli(
                file_path=file2,
                file_type=DataContractCliImportFormat.CSV
            )
            
            inner_layout = DataLayoutCli(content=(component1, component1))
            outer_layout = DataLayoutCli(content=(inner_layout, component2))
        
            generator = DataContractGeneratorDCCLI(data_layout=outer_layout)
            
            result = generator.gen_data_contracts()
            
            test_result1, test_result2 = result.content
            
            assert isinstance(result, DataSpecLayout)
            assert len(result.content) == 2
            assert isinstance(test_result1, DataSpecLayout)
            assert isinstance(test_result2, DataContractSpecification)
            assert len(test_result1.content) == 2
            assert all(isinstance(spec, DataContractSpecification) for spec in test_result1.content)


class TestYieldDataComponents:
    """Test yield_data_components function"""
    
    def test_yield_data_components_single_component(self):
        """Test yield_data_components with single DataComponentBase"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            file1 = temp_path / "test1.csv"
            file1.touch()
            
            component = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            
            components = list(yield_data_components(component))
            
            assert len(components) == 1
            assert components[0] == component
    
    def test_yield_data_components_nested_layout(self):
        """Test yield_data_components with nested DataLayout"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create nested structure
            file1 = temp_path / "test1.csv"
            file2 = temp_path / "test2.json"
            file3 = temp_path / "test3.parquet"
            file1.touch()
            file2.touch()
            file3.touch()
            
            component1 = DataComponentCli(
                file_path=file1,
                file_type=DataContractCliImportFormat.CSV
            )
            component2 = DataComponentCli(
                file_path=file2,
                file_type=DataContractCliImportFormat.JSON
            )
            component3 = DataComponentCli(
                file_path=file3,
                file_type=DataContractCliImportFormat.PARQUET
            )
            
            inner_layout = DataLayoutCli(content=(component1,))
            outer_layout = DataLayoutCli(content=(inner_layout, component2, component3))
            
            components = list(yield_data_components(outer_layout))
            
            assert len(components) == 3
            assert component1 in components
            assert component2 in components
            assert component3 in components
    
    def test_yield_data_components_invalid_layout(self):
        """Test yield_data_components with invalid layout"""
        with pytest.raises(ValueError):
            list(yield_data_components("invalid_layout")) #type:ignore
    
    def test_yield_data_components_empty_layout(self):
        """Test yield_data_components with empty layout"""
        empty_layout = DataLayoutCli(content=())
        
        components = list(yield_data_components(empty_layout))
        
        assert len(components) == 0
    
    def test_yield_data_components_deep_nesting(self):
        """Test yield_data_components with deeply nested structure"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create deeply nested structure
            files = []
            components = []
            
            for i in range(3):
                file_path = temp_path / f"test{i}.csv"
                file_path.touch()
                files.append(file_path)
                
                component = DataComponentCli(
                    file_path=file_path,
                    file_type=DataContractCliImportFormat.CSV
                )
                components.append(component)
            
            # Create nested structure: ((component0), component1, (component2))
            level2_0 = DataLayoutCli(content=(components[0],))
            level2_2 = DataLayoutCli(content=(components[2],))
            level1 = DataLayoutCli(content=(level2_0, components[1], level2_2))
            
            result_components = list(yield_data_components(level1))
            
            assert len(result_components) == 3
            assert all(comp in result_components for comp in components)
            