import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from utils.spec_validation import DataContractValidator
from utils.data_types import (
    DataSpecLayout,
    DataLayoutCli,
    DataComponentCli,
    DataContractCliImportFormat
)
from datacontract_specification.model import DataContractSpecification
from datacontract.model.run import Run


class TestDataContractValidator:
    """Test DataContractValidator class"""
    
    def create_test_data_spec_layout(self) -> DataSpecLayout:
        """Helper method to create a test DataSpecLayout"""
        # Create mock DataContractSpecification
        mock_spec1 = Mock(spec=DataContractSpecification)
        mock_spec1.to_yaml.return_value = "mock_yaml_1"
        
        mock_spec2 = Mock(spec=DataContractSpecification)
        mock_spec2.to_yaml.return_value = "mock_yaml_2"
        
        return DataSpecLayout(content=(mock_spec1, mock_spec2))
    
    def test_data_contract_validator_instantiation(self):
        """Test that DataContractValidator can be instantiated with valid data_contract_layout"""
        data_spec_layout = self.create_test_data_spec_layout()
        
        validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
        assert validator.nested_datacontract_paths == data_spec_layout
        assert validator.runs_dict == {}
        assert validator.tests_passed is False
    
    def test_data_contract_validator_invalid_data_contract_layout(self):
        """Test that DataContractValidator validates data_contract_layout"""
        with pytest.raises(ValueError):
            DataContractValidator(data_contract_layout="invalid_layout") #type:ignore
    
    # @patch('utils.spec_validation.DataContract')
    # def test_recursively_validate_data_contracts_single_spec(self, mock_data_contract_class):
    #     """Test _recursively_validate_data_contracts with single DataContractSpecification"""
    #     # Create mock DataContractSpecification
    #     mock_spec = Mock(spec=DataContractSpecification)
    #     mock_spec.to_yaml.return_value = "mock_yaml"
        
    #     data_spec_layout = DataSpecLayout(content=(mock_spec,))
        
    #     # Mock DataContract
    #     mock_data_contract = Mock()
    #     mock_run = Mock(spec=Run)
    #     mock_run.has_passed.return_value = True
    #     mock_data_contract.test.return_value = mock_run
    #     mock_data_contract_class.return_value = mock_data_contract
        
    #     validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
    #     result = validator.__recursively_validate_data_contracts(data_spec_layout)
        
    #     assert result is True
    #     assert len(validator.runs_dict) == 1
    #     assert "mock_yaml" in validator.runs_dict
    #     assert validator.runs_dict["mock_yaml"] == mock_run
    
    # @patch('utils.spec_validation.DataContract')
    # def test_recursively_validate_data_contracts_failed_test(self, mock_data_contract_class):
    #     """Test _recursively_validate_data_contracts with failed test"""
    #     # Create mock DataContractSpecification
    #     mock_spec = Mock(spec=DataContractSpecification)
    #     mock_spec.to_yaml.return_value = "mock_yaml"
        
    #     data_spec_layout = DataSpecLayout(content=(mock_spec,))
        
    #     # Mock DataContract with failed test
    #     mock_data_contract = Mock()
    #     mock_run = Mock(spec=Run)
    #     mock_run.has_passed.return_value = False
    #     mock_data_contract.test.return_value = mock_run
    #     mock_data_contract_class.return_value = mock_data_contract
        
    #     validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
    #     result = validator.__recursively_validate_data_contracts(data_spec_layout)
        
    #     assert result is False
    #     assert len(validator.runs_dict) == 1
    #     assert "mock_yaml" in validator.runs_dict
    
    # @patch('utils.spec_validation.DataContract')
    # def test_recursively_validate_data_contracts_nested_layout(self, mock_data_contract_class):
    #     """Test _recursively_validate_data_contracts with nested DataSpecLayout"""
    #     # Create nested structure
    #     mock_spec1 = Mock(spec=DataContractSpecification)
    #     mock_spec1.to_yaml.return_value = "mock_yaml_1"
        
    #     mock_spec2 = Mock(spec=DataContractSpecification)
    #     mock_spec2.to_yaml.return_value = "mock_yaml_2"
        
    #     inner_layout = DataSpecLayout(content=(mock_spec1,))
    #     outer_layout = DataSpecLayout(content=(inner_layout, mock_spec2))
        
    #     # Mock DataContract
    #     mock_data_contract = Mock()
    #     mock_run1 = Mock(spec=Run)
    #     mock_run1.has_passed.return_value = True
    #     mock_run2 = Mock(spec=Run)
    #     mock_run2.has_passed.return_value = True
    #     mock_data_contract.test.side_effect = [mock_run1, mock_run2]
    #     mock_data_contract_class.return_value = mock_data_contract
        
    #     validator = DataContractValidator(data_contract_layout=outer_layout)
        
    #     result = validator.__recursively_validate_data_contracts(outer_layout)
        
    #     assert result is True
    #     assert len(validator.runs_dict) == 2
    #     assert "mock_yaml_1" in validator.runs_dict
    #     assert "mock_yaml_2" in validator.runs_dict
    
    # @patch('utils.spec_validation.DataContract')
    # def test_recursively_validate_data_contracts_mixed_failures(self, mock_data_contract_class):
    #     """Test _recursively_validate_data_contracts with mixed pass/fail results"""
    #     # Create nested structure
    #     mock_spec1 = Mock(spec=DataContractSpecification)
    #     mock_spec1.to_yaml.return_value = "mock_yaml_1"
        
    #     mock_spec2 = Mock(spec=DataContractSpecification)
    #     mock_spec2.to_yaml.return_value = "mock_yaml_2"
        
    #     inner_layout = DataSpecLayout(content=(mock_spec1,))
    #     outer_layout = DataSpecLayout(content=(inner_layout, mock_spec2))
        
    #     # Mock DataContract with mixed results
    #     mock_data_contract = Mock()
    #     mock_run1 = Mock(spec=Run)
    #     mock_run1.has_passed.return_value = False  # First test fails
    #     mock_run2 = Mock(spec=Run)
    #     mock_run2.has_passed.return_value = True   # Second test passes
    #     mock_data_contract.test.side_effect = [mock_run1, mock_run2]
    #     mock_data_contract_class.return_value = mock_data_contract
        
    #     validator = DataContractValidator(data_contract_layout=outer_layout)
        
    #     result = validator.__recursively_validate_data_contracts(outer_layout)
        
    #     assert result is False  # Overall result should be False due to first failure
    #     assert len(validator.runs_dict) == 2
    
    def test_recursively_validate_data_contracts_invalid_content(self):
        """Test _recursively_validate_data_contracts with invalid content"""
        # Create layout with invalid content
        # invalid_layout = DataSpecLayout(content=("invalid_content",))
        
        # validator = DataContractValidator(data_contract_layout=invalid_layout)
        
        # with pytest.raises(ValueError) as exc_info:
        #     validator._recursively_validate_data_contracts(invalid_layout)
        
        # assert "invalid content encountered" in str(exc_info.value)
        raise NotImplementedError('revise this, current dosent make sense')
    
    @patch('utils.spec_validation.DataContract')
    def test_validate_data_contracts_success(self, mock_data_contract_class):
        """Test validate_data_contracts method with successful validation"""
        # Create mock DataContractSpecification
        mock_spec = Mock(spec=DataContractSpecification)
        mock_spec.to_yaml.return_value = "mock_yaml"
        
        data_spec_layout = DataSpecLayout(content=(mock_spec,))
        
        # Mock DataContract
        mock_data_contract = Mock()
        mock_run = Mock(spec=Run)
        mock_run.has_passed.return_value = True
        mock_data_contract.test.return_value = mock_run
        mock_data_contract_class.return_value = mock_data_contract
        
        validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
        # This should not raise an assertion error
        validator.validate_data_contracts()
        
        assert validator.tests_passed is True
    
    @patch('utils.spec_validation.DataContract')
    def test_validate_data_contracts_failure(self, mock_data_contract_class):
        """Test validate_data_contracts method with failed validation"""
        # Create mock DataContractSpecification
        mock_spec = Mock(spec=DataContractSpecification)
        mock_spec.to_yaml.return_value = "mock_yaml"
        
        data_spec_layout = DataSpecLayout(content=(mock_spec,))
        
        # Mock DataContract with failed test
        mock_data_contract = Mock()
        mock_run = Mock(spec=Run)
        mock_run.has_passed.return_value = False
        mock_data_contract.test.return_value = mock_run
        mock_data_contract_class.return_value = mock_data_contract
        
        validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
        # This should raise an assertion error
        with pytest.raises(AssertionError):
            validator.validate_data_contracts()
        
        assert validator.tests_passed is False
    
    @patch('utils.spec_validation.DataContract')
    def test_validate_data_contracts_empty_layout(self, mock_data_contract_class):
        """Test validate_data_contracts method with empty layout"""
        empty_layout = DataSpecLayout(content=())
        
        validator = DataContractValidator(data_contract_layout=empty_layout)
        
        # This should not raise an assertion error (empty layout is considered valid)
        validator.validate_data_contracts()
        
        assert validator.tests_passed is True
    
    @patch('utils.spec_validation.DataContract')
    def test_validate_data_contracts_complex_nested_structure(self, mock_data_contract_class):
        """Test validate_data_contracts method with complex nested structure"""
        # Create complex nested structure
        mock_spec1 = Mock(spec=DataContractSpecification)
        mock_spec1.to_yaml.return_value = "mock_yaml_1"
        
        mock_spec2 = Mock(spec=DataContractSpecification)
        mock_spec2.to_yaml.return_value = "mock_yaml_2"
        
        mock_spec3 = Mock(spec=DataContractSpecification)
        mock_spec3.to_yaml.return_value = "mock_yaml_3"
        
        # Create nested structure: ((spec1), spec2, (spec3))
        level2_1 = DataSpecLayout(content=(mock_spec1,))
        level2_3 = DataSpecLayout(content=(mock_spec3,))
        level1 = DataSpecLayout(content=(level2_1, mock_spec2, level2_3))
        
        # Mock DataContract
        mock_data_contract = Mock()
        mock_run1 = Mock(spec=Run)
        mock_run1.has_passed.return_value = True
        mock_run2 = Mock(spec=Run)
        mock_run2.has_passed.return_value = True
        mock_run3 = Mock(spec=Run)
        mock_run3.has_passed.return_value = True
        mock_data_contract.test.side_effect = [mock_run1, mock_run2, mock_run3]
        mock_data_contract_class.return_value = mock_data_contract
        
        validator = DataContractValidator(data_contract_layout=level1)
        
        validator.validate_data_contracts()
        
        assert validator.tests_passed is True
        assert len(validator.runs_dict) == 3
        assert all(key in validator.runs_dict for key in ["mock_yaml_1", "mock_yaml_2", "mock_yaml_3"])
    
    def test_data_contract_validator_runs_dict_initialization(self):
        """Test that runs_dict is properly initialized"""
        data_spec_layout = self.create_test_data_spec_layout()
        
        validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
        assert isinstance(validator.runs_dict, dict)
        assert len(validator.runs_dict) == 0
    
    def test_data_contract_validator_tests_passed_initialization(self):
        """Test that tests_passed is properly initialized"""
        data_spec_layout = self.create_test_data_spec_layout()
        
        validator = DataContractValidator(data_contract_layout=data_spec_layout)
        
        assert validator.tests_passed is False 
        