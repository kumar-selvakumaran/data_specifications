'''
Add type tests
'''

from typing import Generic, TypeVar, Self, TypeAlias
from pydantic import BaseModel, FilePath, ConfigDict
from enum import Enum
from datacontract_specification.model import DataContractSpecification


T_cov = TypeVar('T_cov', covariant=True)

class StrictBaseModel(BaseModel):
    """
    A pydantic base model to activate strict type validation (without coersion)
    """
    model_config = ConfigDict(
        strict=True,
        validate_assignment=True
    )
    
class RecursiveContainer(StrictBaseModel, Generic[T_cov]):
    """
    A covariant recursive container of a generic type that 'T_cov' is validatable by
    pydantic. This container allows to create trees where the nodes are of 
    type `T_cov`. each node can have an arbitrary number of children.
    
    Covariance: for a generic type F: if s <: t, then  F[s] <: F[t]
    
    <: reads as "is a subtype of" or "inherits from". 
    """
    content: tuple[Self | T_cov, ...]
    # content: tuple[Self | T_cov, ...] | T_cov


class DataContractCliImportFormat(Enum):
    """
    Import formats supported by the datacontract-cli tool specifically.
    
    Based on official documentation: 
    --format [sql|avro|dbt|dbml|glue|jsonschema|bigquery|odcs|unity|spark|iceberg|parquet|csv|protobuf|excel]
    """
    SQL = "sql"
    AVRO = "avro" 
    DBT = "dbt"
    DBML = "dbml"
    GLUE = "glue"
    JSONSCHEMA = "jsonschema"
    JSON = "json"  # Also supported according to documentation
    BIGQUERY = "bigquery"
    ODCS = "odcs"
    UNITY = "unity"
    SPARK = "spark"
    ICEBERG = "iceberg"
    PARQUET = "parquet"
    CSV = "csv"
    PROTOBUF = "protobuf"
    EXCEL = "excel"
    
    def __str__(self) -> str:
        return self.value


class DataComponentBase(StrictBaseModel):
    """
    the information of a component of a data product. It is (only) used to 
    create define subclasses with specific Enum classes as file types.
    """
    file_path: FilePath
    file_type: Enum
    file_info: str | None = None
    
    def __init__(self, **kwargs):
        """instantiating this class is NOT ALLOWED"""
        if self.__class__ is DataComponentBase:
            error_message='Instantiatiing this class is not allowed. '
            error_message+="This class should be used to inherit from, making "
            error_message+="subclasses with file_type belonging to a specific "
            error_message+="Enum class for example refer DataComponentCli"
            raise TypeError(error_message)
        super().__init__(**kwargs)
    
        
    def __init_subclass__(cls, **kwargs):
        """
        Runs when *any* subclass of DataComponentBase is created.
        * That annotation must be a proper Enum *subclass*,
          not the Enum base class itself.
        """
        super().__init_subclass__(**kwargs)

        file_type_defn = cls.__annotations__.get("file_type")
        
        is_file_type_annotated_using_enum_sub_class = file_type_defn is None \
            or not (isinstance(file_type_defn, type)\
                    and issubclass(file_type_defn, Enum))\
                        or file_type_defn is Enum
                        
        if is_file_type_annotated_using_enum_sub_class:
            raise TypeError(
                f"{cls.__name__}.val must be annotated with a concrete Enum type (subclass of Enum) refer to {DataComponentCli}"
            )
            

class DataComponentCli(DataComponentBase):
    """
    Used to express the access information of a component of a dataproduct that
    is datacontrac-cli-readable.
    """
    file_type: DataContractCliImportFormat #type: ignore[assignment]
    
DataLayoutLike: TypeAlias = RecursiveContainer[DataComponentBase] | DataComponentBase

class DataLayout(RecursiveContainer[DataComponentBase]):
    """
    Expresses the access information of the factors a dataproduct. The
    structure of the layout mirrors the structure of a dataproduct's
    decomposition.
    """
    pass


class DataLayoutCli(RecursiveContainer[DataComponentCli]):
    """
    Expresses the access information of the factors a dataproduct. The
    structure of the layout mirrors the structure of the dataproduct's
    decomposition in datacontract-cli-readable components.
    """
    pass


class DataSpecLayout(RecursiveContainer[DataContractSpecification]):
    """
    Contains the data contract specifications of the factors of a data product.
    the structure of this layout mirrors the structure of the data product's
    decomposition.
    """
    pass
