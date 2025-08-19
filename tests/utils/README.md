# Tests for utils Module

This directory contains unit tests for the main modules in the `utils` package. The tests cover strict type validation, recursive containers, database decomposition, contract generation, and contract validation.

## Test Files & Coverage

- **test_data_types.py**: Tests strict Pydantic models, recursive containers, CLI import formats, and layout types. Covers instantiation, type errors, and enum handling.
- **test_decomposition.py**: Tests SQLite database decomposition to CSV, file extension checks, data integrity, empty database handling, and complex data types. Includes edge cases and row count preservation.
- **test_spec_generation.py**: Tests contract generation from layouts/components, recursive specification creation, and iteration utilities. Uses mocks for contract generation.
- **test_spec_validation.py**: Tests single and nested data contract validation, error scenarios, and complex nested structures. Uses mocks for contract validation and run results.

## How to Run Tests

Run all tests in this directory:

```bash
pytest tests/utils/ -v
```

Run a specific test file:

```bash
pytest tests/utils/test_data_types.py -v
```

Run a specific test class:

```bash
pytest tests/utils/test_data_types.py::TestStrictBaseModel -v
```

Run a specific test method:

```bash
pytest tests/utils/test_data_types.py::TestStrictBaseModel::test_strict_validation -v
```

Or use the project-level runner:

```bash
python run_tests.py
```

## Test Data & Isolation

- Temporary SQLite databases and CSV files are used for decomposition/layout tests
- Mock objects are used for external dependencies (contract generation/validation)
- All tests are isolated and clean up resources after execution

## Dependencies

- `pytest` (test framework)
- `pydantic` (type validation)
- `sqlite3`, `pandas` (data operations)
- `tempfile`, `unittest.mock` (test utilities)

## Suggestions for Improvement

- Add `test_misc.py` to cover utility functions in `utils/misc.py`
- Use `pytest.mark.parametrize` for repetitive tests
- Add integration tests for the full pipeline (decomposition → generation → validation)
- Add tests to verify README files exist and are not empty
- Ensure exception types in tests match implementation

## Notes

- Tests cover type validation, logic, error handling, data integrity, and integration
- Both positive and negative scenarios are validated
- Designed for reliability and maintainability