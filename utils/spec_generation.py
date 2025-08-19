'''
- datcontract generator class, when making the datacontract specification 
    add some metadata that can be used by the validator for making the
    runs dict. right now it is Info(title='My Data Contract', version='0.0.1', status=None, description=None, owner=None, contact=None)
    - maybe use a template instead of (DataContract.init(template=None))
'''
from typing import Iterator, TypeAlias
from datacontract_specification.model import DataContractSpecification
from open_data_contract_standard.model import OpenDataContractStandard
from datacontract.data_contract import DataContract
from utils.data_types import (
    RecursiveContainer,
    DataLayoutLike,
    DataLayout,
    DataLayoutCli,
    DataSpecLayout,
    DataComponentBase,
    DataComponentCli,
    DataContractCliImportFormat
)
from pydantic import FilePath

class DataContractGeneratorBase:
    """
    This class provides the bare functionalities of a data contract generator.
    """
    
    def __init__(
        self,
        data_layout: DataLayoutLike,
    ):
        """
        The data_product to be addressed is initialized here.
        """
        
        if self.__class__ is DataContractGeneratorBase:
            error_message='Instantiatiing this class is not allowed. '
            error_message+="This class should be used to inherit from."
            error_message+="for example refer DataContractGeneratorDCCLI"
            raise NotImplementedError(error_message)
        
        self.data_layout = data_layout

        
    def gen_data_contracts(self) -> DataSpecLayout:
        """
        This method generates data contracts for the composition of the
        dataproduct as dictated by self.data_product_layout.
        
        return:  
            1. data_contract_layout : data contract specifications in the same
            structure as self.data_product_layout.             
        """
        raise NotImplementedError('forgot to override gen_data_contracts')
        
    
class DataContractGeneratorDCCLI(DataContractGeneratorBase):
    """
    This class generates and structures data contract specifications
    corresponding to a data product layout. 
    """
    def __init__(
        self,
        data_layout:DataLayoutLike
    ):
        if not isinstance(data_layout, DataComponentCli):
            assert isinstance(data_layout, DataLayoutCli), "if data_layout is not DataComponentCli it should be DataLayoutCli type"
             
        super().__init__(data_layout=data_layout)
        
    def __make_contract(
        self,
        data_component_cli: DataComponentCli
    ) -> DataContractSpecification | OpenDataContractStandard:
        file_path = data_component_cli.file_path
        file_type = data_component_cli.file_type
        data_contract = DataContract()
        data_contract_spec = data_contract.import_from_source(
            format=str(file_type),
            data_contract_specification=DataContract.init(template=None),
            source=str(file_path),
            import_args={"include_examples": True}
        )
        
        return data_contract_spec
        
    def __rec_get_data_specs(
        self,
        data_layout: DataLayoutLike
    ) -> DataSpecLayout:
        """
        recursively obtain the data contract specification for the data addressed
        in data_layout.
        
        Args:
            1. data_layout: contains the layout of the data for which spec must
                be generated.
        
        Return:
            1. data_spec_layout: the layout of data contract specification 
                structured like data_layout
        """
        data_spec_layout = list()
        if isinstance(data_layout, DataComponentCli):
            data_spec = self.__make_contract(
                data_component_cli=data_layout
            )
            data_spec_layout.append(data_spec)
        elif not hasattr(data_layout, 'content'):
            raise ValueError(f"'data_layout' dosent have 'content' attribute, it should like {DataLayoutLike}")
        else:
            assert isinstance(data_layout, DataLayoutCli)
            for sub_layout in data_layout.content:
                sub_spec_layout = self.__rec_get_data_specs(
                    data_layout=sub_layout
                )
                data_spec_layout.append(sub_spec_layout)
        
        if len(data_spec_layout) > 1:
            data_spec_layout = DataSpecLayout(content=tuple(data_spec_layout))
        else:
            data_spec_layout = data_spec_layout[0]
            
        return data_spec_layout
    
    def gen_data_contracts(self) -> DataSpecLayout:
        """
        Generates the data contract specifcations for the data addressed by
        the data_layout passed during instantiation. The layout of the data
        contract specification is structured identically to that of 
        `data_layout` 
        """
        data_spec_layout = self.__rec_get_data_specs(
            data_layout=self.data_layout 
        )
        if not isinstance(data_spec_layout, DataSpecLayout):
            assert isinstance(data_spec_layout, DataContractSpecification)

        return data_spec_layout 
            
def yield_data_components(
    data_layout: DataLayoutLike | DataComponentBase
)-> Iterator[DataComponentBase]:
    """
    Yields data components recursively from datalayout
    
    Args
    """
    if isinstance(data_layout, DataComponentBase):
        yield data_layout
    elif not hasattr(data_layout, 'content'):
        raise ValueError(f"'data_layout' dosent have 'content' attribute, it should like {DataLayoutLike}")
    else:
        for sub_layout in data_layout.content:
            yield from yield_data_components(sub_layout)
            
            