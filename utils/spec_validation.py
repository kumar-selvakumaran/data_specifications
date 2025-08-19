
"""
"""
from datacontract.data_contract import DataContract
from datacontract.model.run import Run
from datacontract_specification.model import DataContractSpecification
# from typing import Generic, TypeVar, Self
from utils.data_types import (
    DataSpecLayout,
)
    

class DataContractValidator:
    """
    This class validates and manages results from the runs of a nested data
    contracts.
    """
    def __init__(
        self,
        data_contract_layout: DataSpecLayout
    ) -> None:
        DataSpecLayout.model_validate(data_contract_layout)
        self.nested_datacontract_paths = data_contract_layout
        self.runs_dict : dict[str, Run] = dict()
        self.tests_passed: bool = False
        
    def __validate_spec(
        self,
        spec: DataContractSpecification
    ) -> tuple[bool, Run]:
        is_valid = True
        spec_str = spec.to_yaml()
        data_contract = DataContract(data_contract_str=spec_str)
        run = data_contract.test()
        if not run.has_passed():
            is_valid = False
        return (is_valid, run)
                    
        
    def __recursively_validate_data_contracts(
        self,
        data_contract_layout: DataSpecLayout
    ) -> bool:
        final_is_valid = True
        is_valid = True
        if isinstance(data_contract_layout, DataContractSpecification):
            final_is_valid, run = self.__validate_spec(data_contract_layout) 
            self.runs_dict[data_contract_layout.to_yaml()] = run   
        else:
            for data_contract_obj in data_contract_layout.content:
                if isinstance(
                    data_contract_obj,
                    DataContractSpecification
                ):
                    is_valid, run = self.__validate_spec(data_contract_obj)
                    self.runs_dict[data_contract_obj.to_yaml()] = run
                    
                elif isinstance(
                    data_contract_obj,
                    DataSpecLayout
                ):
                    is_valid = self.__recursively_validate_data_contracts(
                        data_contract_layout=data_contract_obj # type:ignore
                    )
                        
                else:
                    invalid_content = data_contract_layout.content
                    raise ValueError(f'invalid content encountered object of type : {type(invalid_content)} accepts only {str}, and {DataSpecLayout} \n\n {invalid_content}')
                
                final_is_valid &= is_valid
                
        return final_is_valid
    
    def validate_data_contracts(self):
        is_data_contracts_valid = self.__recursively_validate_data_contracts(
            self.nested_datacontract_paths
        )
        self.tests_passed = is_data_contracts_valid
        assert self.tests_passed