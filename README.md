# Data Specifications & Data Contracts

This repository provides utilities for generating, decomposing, and validating data contract specifications using the [`datacontractcli`](https://pypi.org/project/datacontract-cli/) library. It also includes tools to partition arbitrary databases into `datacontractcli`-readable components.

## Repository Structure

- `utils/` — Core modules for:
	- **data_types.py**: Strict type models, recursive containers, and CLI import formats
	- **decomposition.py**: Decompose databases (e.g., SQLite) into CSVs for contract generation
	- **spec_generation.py**: Generate data contract specifications from layouts/components
	- **spec_validation.py**: Validate nested data contract specifications
	- **misc.py**: Utility functions for data fetching and printing
- `tests/utils/` — Pytest-based unit tests for all core modules
- `demo/` — Example scripts and Jupyter notebooks for contract generation and decomposition
- `temp_store/` — Temporary output files (e.g., CSVs from database decomposition)

## Key Features

- **Strict Type Validation**: Pydantic models for robust type checking
- **Recursive Data Layouts**: Tree-like structures for complex data products
- **Database Decomposition**: Convert SQLite databases to CSVs for contract generation
- **Automated Contract Generation**: Create specifications from data layouts/components
- **Validation**: Test and validate contracts using the `datacontractcli` framework

## Installation

Install dependencies (Python 3.11.5 required):

```bash
pip install -r requirements.txt
# or use pyproject.toml with pip or poetry
```

## Usage

### Decompose a SQLite Database

```python
from utils.decomposition import DataDecomposerDblite
decomposer = DataDecomposerDblite(data_product_path="path/to/database.dblite")
layout = decomposer.decompose()
```

### Generate Data Contracts

```python
from utils.spec_generation import DataContractGeneratorDCCLI
generator = DataContractGeneratorDCCLI(data_layout=layout)
spec_layout = generator.gen_data_contracts()
```

### Validate Data Contracts

```python
from utils.spec_validation import DataContractValidator
validator = DataContractValidator(data_contract_layout=spec_layout)
validator.validate_data_contracts()
```

## Testing

Run all tests:

```bash
pytest tests/utils/ -v
```

Or use the provided runner:

```bash
python run_tests.py
```
