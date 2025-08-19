"""
Contains the utilities to obtain a desirable decomposition of a dataproduct.

todos:
    1. Validatably No Loss No infection decomposition (check notes\todo.md )
"""
import os
import sqlite3
import pandas as pd

from pydantic import validate_call, FilePath

from utils.data_types import (
    DataLayoutLike,
    DataLayoutCli,
    DataComponentCli,
    DataContractCliImportFormat
)

from utils.misc import OUTPUT_DIR

class DataDecomposerBase:
    """
    This class decomposes a dataproduct into datacontract-cli-readable 
    components. The structure of the decomposition is expressed using the 
    DataLayout class.
    """
    @validate_call
    def __init__(
        self,
        data_product_path : FilePath  
    ):
        self.data_product_path = data_product_path
    
    def decompose(self) -> DataLayoutLike: 
        raise NotImplementedError('This class is meant to be extended, not instantiated')
    

class DataDecomposerCliAgentic(DataDecomposerBase):
    """
    An agent that decomposes an arbitrary file and decomposes it into
    datacontract-cli-readable files. It does the following:
        1. Analyzes the input file and the datacontract-cli-readable formats, 
        2. Iteratively generates/finetunes a plan (python program) to decompose
            the data into datacontract-cli-readable components.
    
    pre-requisites:
        1. Once a data decompostion plan is made, Data Loss / infection should 
            be checked for.
            - 
    """
    pass
    
class DataDecomposerDblite(DataDecomposerBase):
    """
    This class is used to decompose a DBlite (sqlite) database into a layout
    of datacontract-cli-readable components, and saves the resulting files.
    """
    
    def decompose(self) -> DataLayoutLike:         
        assert self.data_product_path.suffix == '.dblite', "Only .dblite databases allowed"
        file_name = self.data_product_path.name.split('.')[0]
        temp_store_dir = OUTPUT_DIR
        csv_output_folder = temp_store_dir / file_name
        
        data_layout = list()
        
        # Make output directory if it doesn't exist
        os.makedirs(csv_output_folder, exist_ok=True)

        # Connect to the .dblite (SQLite) database
        conn = sqlite3.connect(self.data_product_path)
        cursor = conn.cursor()

        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        # Convert each table to CSV
        for table_name in tables:
            table = table_name[0]
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            csv_path = csv_output_folder /  f"{table}.csv"
            df.to_csv(csv_path, index=False)
            print(f"Exported {table} to {csv_path}")
            data_layout.append(
                DataComponentCli(
                    file_path = csv_path,
                    file_type=DataContractCliImportFormat.CSV,
                    file_info=f'a table about {table_name}'
                )
            )
            
        # Close the connection
        conn.close()
                        
        if len(data_layout) > 1:
            self.data_layout = DataLayoutCli(content=tuple(data_layout))
        elif len(data_layout) == 1:
            self.data_layout = data_layout[0]
        else:
            raise ValueError('Dblite table is empty')
                        
        return self.data_layout
    