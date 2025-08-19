import sqlite3

from pathlib import Path

PROJECT_DIR = Path(__file__).parent.resolve()

OUTPUT_DIR = PROJECT_DIR / 'temp_store'

def fetch_and_print_sqlite_data(sqlite_file: str, sql_query: str):
    """
    Connects to a SQLite database, executes the provided SQL query,
    and prints the results.

    Args:
        sqlite_file (str): Path to the SQLite (.sqlite or .db) file.
        sql_query (str): The SQL query to execute.

    Returns:
        None
    """
    # Connect to the SQLite database
    conn = sqlite3.connect(sqlite_file)
    cursor = conn.cursor()

    # Execute the query
    cursor.execute(sql_query)
    rows = cursor.fetchall()
    description = cursor.description
    
    if conn:
        conn.close()
    
    return rows, description

def print_fetch_data(
    rows,
    description
):
    # Print the column names
    col_names = [description[0] for description in description]
    print(" | ".join(col_names))
    print("-" * 40)

    # Print each row
    for row in rows:
        print(" | ".join(str(cell) for cell in row))