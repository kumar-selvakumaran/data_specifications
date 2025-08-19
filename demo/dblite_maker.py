import sqlite3
import os
from datetime import datetime, date
import uuid

def create_sample_dblite_database(filename: str = "sample_database.dblite"):
    """
    Create a sample dblite (SQLite) database with multiple tables and various data types
    to test the dblite importer.
    """
    
    # Remove existing file if it exists
    if os.path.exists(filename):
        os.remove(filename)
    
    # Create connection to SQLite database (dblite format)
    conn = sqlite3.connect(filename)
    cursor = conn.cursor()
    
    # Create customers table
    cursor.execute('''
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            first_name VARCHAR(100) NOT NULL,
            last_name VARCHAR(100) NOT NULL,
            date_of_birth DATE,
            registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            account_balance DECIMAL(10,2) DEFAULT 0.00,
            customer_uuid TEXT UNIQUE,
            notes TEXT
        )
    ''')
    
    # Create products table
    cursor.execute('''
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name VARCHAR(200) NOT NULL,
            category VARCHAR(100),
            price DECIMAL(10,2) NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            is_discontinued BOOLEAN DEFAULT 0,
            created_date DATE DEFAULT CURRENT_DATE,
            weight_kg FLOAT,
            description TEXT
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_amount DECIMAL(12,2) NOT NULL,
            status VARCHAR(50) DEFAULT 'pending',
            shipping_address TEXT,
            order_notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    ''')
    
    # Create order_items table
    cursor.execute('''
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            discount_percent DECIMAL(5,2) DEFAULT 0.00,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    ''')
    
    # Insert sample customers
    customers_data = [
        (1, 'john.doe@email.com', 'John', 'Doe', '1985-03-15', '2023-01-15 10:30:00', 1, 1250.75, str(uuid.uuid4()), 'VIP customer'),
        (2, 'jane.smith@email.com', 'Jane', 'Smith', '1990-07-22', '2023-02-01 14:15:30', 1, 850.25, str(uuid.uuid4()), 'Regular customer'),
        (3, 'bob.johnson@email.com', 'Bob', 'Johnson', '1978-11-08', '2023-01-28 09:45:15', 0, 0.00, str(uuid.uuid4()), 'Inactive account'),
        (4, 'alice.brown@email.com', 'Alice', 'Brown', '1992-05-12', '2023-03-10 16:20:45', 1, 2100.50, str(uuid.uuid4()), None),
        (5, 'charlie.wilson@email.com', 'Charlie', 'Wilson', '1988-09-30', '2023-02-15 11:10:20', 1, 675.00, str(uuid.uuid4()), 'Frequent buyer')
    ]
    
    cursor.executemany('''
        INSERT INTO customers (customer_id, email, first_name, last_name, date_of_birth, 
                             registration_date, is_active, account_balance, customer_uuid, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', customers_data)
    
    # Insert sample products
    products_data = [
        (1, 'Wireless Headphones', 'Electronics', 99.99, 50, 0, '2023-01-01', 0.3, 'High-quality wireless headphones with noise cancellation'),
        (2, 'Coffee Mug', 'Kitchen', 15.50, 100, 0, '2023-01-05', 0.4, 'Ceramic coffee mug with ergonomic handle'),
        (3, 'Laptop Stand', 'Office', 75.00, 25, 0, '2023-01-10', 1.2, 'Adjustable aluminum laptop stand'),
        (4, 'Vintage Camera', 'Electronics', 299.99, 5, 1, '2022-12-15', 0.8, 'Discontinued vintage-style digital camera'),
        (5, 'Desk Lamp', 'Office', 45.75, 30, 0, '2023-01-20', 1.5, 'LED desk lamp with adjustable brightness'),
        (6, 'Water Bottle', 'Sports', 22.99, 75, 0, '2023-01-15', 0.2, 'Stainless steel insulated water bottle'),
        (7, 'Bluetooth Speaker', 'Electronics', 129.00, 20, 0, '2023-02-01', 0.6, 'Portable Bluetooth speaker with bass boost')
    ]
    
    cursor.executemany('''
        INSERT INTO products (product_id, product_name, category, price, stock_quantity, 
                            is_discontinued, created_date, weight_kg, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', products_data)
    
    # Insert sample orders
    orders_data = [
        (1, 1, '2023-03-01 10:15:30', 145.49, 'completed', '123 Main St, Anytown, AT 12345', 'Rush delivery requested'),
        (2, 2, '2023-03-02 14:30:15', 99.99, 'completed', '456 Oak Ave, Somewhere, ST 67890', None),
        (3, 4, '2023-03-03 09:45:00', 321.74, 'processing', '789 Pine Rd, Elsewhere, ET 13579', 'Gift wrap requested'),
        (4, 1, '2023-03-04 16:20:45', 68.75, 'shipped', '123 Main St, Anytown, AT 12345', None),
        (5, 5, '2023-03-05 11:10:30', 174.99, 'pending', '321 Elm St, Nowhere, NT 24680', 'Customer requested delayed shipping')
    ]
    
    cursor.executemany('''
        INSERT INTO orders (order_id, customer_id, order_date, total_amount, status, shipping_address, order_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', orders_data)
    
    # Insert sample order items
    order_items_data = [
        (1, 1, 1, 1, 99.99, 0.00),   # Order 1: Wireless Headphones
        (2, 1, 2, 3, 15.50, 0.00),   # Order 1: 3x Coffee Mugs
        (3, 2, 1, 1, 99.99, 0.00),   # Order 2: Wireless Headphones
        (4, 3, 3, 1, 75.00, 10.00),  # Order 3: Laptop Stand with 10% discount
        (5, 3, 5, 2, 45.75, 0.00),   # Order 3: 2x Desk Lamps
        (6, 3, 7, 1, 129.00, 5.00),  # Order 3: Bluetooth Speaker with 5% discount
        (7, 4, 2, 2, 15.50, 0.00),   # Order 4: 2x Coffee Mugs
        (8, 4, 6, 1, 22.99, 0.00),   # Order 4: Water Bottle
        (9, 5, 1, 1, 99.99, 0.00),   # Order 5: Wireless Headphones
        (10, 5, 3, 1, 75.00, 0.00),  # Order 5: Laptop Stand
    ]
    
    cursor.executemany('''
        INSERT INTO order_items (item_id, order_id, product_id, quantity, unit_price, discount_percent)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', order_items_data)
    
    # Create an additional table with various data types for comprehensive testing
    cursor.execute('''
        CREATE TABLE data_types_test (
            id INTEGER PRIMARY KEY,
            text_field TEXT,
            varchar_field VARCHAR(50),
            integer_field INTEGER,
            real_field REAL,
            blob_field BLOB,
            boolean_field BOOLEAN,
            date_field DATE,
            timestamp_field TIMESTAMP,
            nullable_field TEXT
        )
    ''')
    
    # Insert test data with various types including nulls
    test_data = [
        (1, 'Sample text', 'Short text', 42, 3.14159, b'binary_data_123', 1, '2023-01-01', '2023-01-01 12:00:00', 'Not null'),
        (2, 'Another text', 'More text', 100, 2.71828, b'more_binary', 0, '2023-02-01', '2023-02-01 15:30:45', None),
        (3, 'Third entry', 'Final text', -50, 1.41421, b'final_binary', 1, '2023-03-01', '2023-03-01 08:15:30', 'Last entry')
    ]
    
    cursor.executemany('''
        INSERT INTO data_types_test (id, text_field, varchar_field, integer_field, real_field, 
                                   blob_field, boolean_field, date_field, timestamp_field, nullable_field)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_data)
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print(f"Sample dblite database '{filename}' created successfully!")
    print(f"Database contains the following tables:")
    print("- customers: Customer information with emails, names, and account details")
    print("- products: Product catalog with prices, categories, and descriptions") 
    print("- orders: Customer orders with status and shipping information")
    print("- order_items: Individual items within each order")
    print("- data_types_test: Table with various SQLite data types for testing")
    print(f"\nFile size: {os.path.getsize(filename)} bytes")
    
    return filename


def inspect_database(filename: str):
    """Inspect the created database to verify its contents."""
    conn = sqlite3.connect(filename)
    cursor = conn.cursor()
    
    print(f"\n=== Database Inspection: {filename} ===")
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        print(f"\nTable: {table_name}")
        
        # Get table schema
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        print("Columns:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'}")
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"Row count: {count}")
        
        # Show first few rows
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
            rows = cursor.fetchall()
            print("Sample data:")
            for i, row in enumerate(rows, 1):
                print(f"  Row {i}: {row}")
    
    conn.close()