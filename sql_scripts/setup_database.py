"""Setup logistics database tables and sample data."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("SQL_SERVER", "localhost")
os.environ.setdefault("SQL_TRUSTED_CONNECTION", "true")

from mcp_sql_server.config import load_config
from mcp_sql_server.db.connection import get_connection

cfg = load_config()

# All table creation and data loading as separate statements
statements = [
    # ============================================================
    # PROJECT 1: CUSTOMER & POS MIGRATION
    # ============================================================
    
    # Customer Master Data
    "IF OBJECT_ID('dbo.customer_master', 'U') IS NOT NULL DROP TABLE dbo.customer_master",
    """CREATE TABLE dbo.customer_master (
        customer_id INT IDENTITY(1,1) PRIMARY KEY,
        customer_code VARCHAR(20) NOT NULL UNIQUE,
        customer_name NVARCHAR(200) NOT NULL,
        customer_type VARCHAR(20) NOT NULL,
        contact_name NVARCHAR(100),
        email VARCHAR(100),
        phone VARCHAR(20),
        address_line1 NVARCHAR(200),
        city NVARCHAR(100),
        state VARCHAR(50),
        postal_code VARCHAR(20),
        country VARCHAR(50) DEFAULT 'USA',
        credit_limit DECIMAL(15,2) DEFAULT 0,
        payment_terms INT DEFAULT 30,
        is_active BIT DEFAULT 1,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    # POS Details
    "IF OBJECT_ID('dbo.pos_details', 'U') IS NOT NULL DROP TABLE dbo.pos_details",
    """CREATE TABLE dbo.pos_details (
        pos_id INT IDENTITY(1,1) PRIMARY KEY,
        customer_id INT NOT NULL,
        pos_location_code VARCHAR(20) NOT NULL,
        pos_location_name NVARCHAR(200),
        store_type VARCHAR(50),
        region VARCHAR(50),
        manager_name NVARCHAR(100),
        daily_capacity INT,
        opening_date DATE,
        is_active BIT DEFAULT 1,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    # Migration Staging
    "IF OBJECT_ID('dbo.customer_migration_staging', 'U') IS NOT NULL DROP TABLE dbo.customer_migration_staging",
    """CREATE TABLE dbo.customer_migration_staging (
        staging_id INT IDENTITY(1,1) PRIMARY KEY,
        legacy_customer_id VARCHAR(50),
        legacy_customer_name NVARCHAR(200),
        legacy_address NVARCHAR(500),
        legacy_phone VARCHAR(50),
        legacy_email VARCHAR(100),
        legacy_credit_limit VARCHAR(50),
        raw_data NVARCHAR(MAX),
        migration_status VARCHAR(20) DEFAULT 'Pending',
        validation_errors NVARCHAR(MAX),
        mapped_customer_id INT,
        batch_id INT,
        created_date DATETIME DEFAULT GETDATE(),
        processed_date DATETIME
    )""",
    
    # Mapping Rules
    "IF OBJECT_ID('dbo.mapping_rules', 'U') IS NOT NULL DROP TABLE dbo.mapping_rules",
    """CREATE TABLE dbo.mapping_rules (
        rule_id INT IDENTITY(1,1) PRIMARY KEY,
        rule_name VARCHAR(100) NOT NULL,
        source_system VARCHAR(50) NOT NULL,
        source_field VARCHAR(100) NOT NULL,
        target_system VARCHAR(50) NOT NULL,
        target_field VARCHAR(100) NOT NULL,
        transformation_type VARCHAR(50),
        transformation_logic NVARCHAR(MAX),
        default_value NVARCHAR(200),
        is_required BIT DEFAULT 0,
        is_active BIT DEFAULT 1,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    # ERP Load Files
    "IF OBJECT_ID('dbo.erp_load_files', 'U') IS NOT NULL DROP TABLE dbo.erp_load_files",
    """CREATE TABLE dbo.erp_load_files (
        load_id INT IDENTITY(1,1) PRIMARY KEY,
        file_name VARCHAR(200) NOT NULL,
        file_type VARCHAR(50),
        file_path VARCHAR(500),
        record_count INT,
        file_size_kb INT,
        status VARCHAR(20) DEFAULT 'Generated',
        erp_batch_id VARCHAR(50),
        generated_date DATETIME DEFAULT GETDATE(),
        loaded_date DATETIME,
        error_message NVARCHAR(MAX)
    )""",
    
    # ============================================================
    # PROJECT 2: SUPPLIER MANAGEMENT
    # ============================================================
    
    "IF OBJECT_ID('dbo.supplier_master', 'U') IS NOT NULL DROP TABLE dbo.supplier_master",
    """CREATE TABLE dbo.supplier_master (
        supplier_id INT IDENTITY(1,1) PRIMARY KEY,
        supplier_code VARCHAR(20) NOT NULL UNIQUE,
        supplier_name NVARCHAR(200) NOT NULL,
        supplier_type VARCHAR(50),
        contact_name NVARCHAR(100),
        email VARCHAR(100),
        phone VARCHAR(20),
        address NVARCHAR(500),
        city NVARCHAR(100),
        country VARCHAR(50),
        tax_id VARCHAR(50),
        payment_terms INT DEFAULT 30,
        lead_time_days INT DEFAULT 7,
        quality_rating DECIMAL(3,2),
        is_approved BIT DEFAULT 0,
        is_active BIT DEFAULT 1,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    "IF OBJECT_ID('dbo.supplier_products', 'U') IS NOT NULL DROP TABLE dbo.supplier_products",
    """CREATE TABLE dbo.supplier_products (
        supplier_product_id INT IDENTITY(1,1) PRIMARY KEY,
        supplier_id INT NOT NULL,
        product_code VARCHAR(50) NOT NULL,
        product_name NVARCHAR(200) NOT NULL,
        category VARCHAR(100),
        unit_price DECIMAL(15,2),
        min_order_qty INT DEFAULT 1,
        lead_time_days INT,
        is_active BIT DEFAULT 1,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    # ============================================================
    # PROJECT 3: INVENTORY & TRANSACTIONS
    # ============================================================
    
    "IF OBJECT_ID('dbo.inventory', 'U') IS NOT NULL DROP TABLE dbo.inventory",
    """CREATE TABLE dbo.inventory (
        inventory_id INT IDENTITY(1,1) PRIMARY KEY,
        product_code VARCHAR(50) NOT NULL,
        product_name NVARCHAR(200) NOT NULL,
        category VARCHAR(100),
        warehouse_code VARCHAR(20) NOT NULL,
        warehouse_name NVARCHAR(100),
        quantity_on_hand INT DEFAULT 0,
        quantity_reserved INT DEFAULT 0,
        reorder_level INT DEFAULT 10,
        reorder_quantity INT DEFAULT 100,
        unit_cost DECIMAL(15,2),
        last_received_date DATE,
        last_issued_date DATE,
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    "IF OBJECT_ID('dbo.order_items', 'U') IS NOT NULL DROP TABLE dbo.order_items",
    "IF OBJECT_ID('dbo.orders', 'U') IS NOT NULL DROP TABLE dbo.orders",
    """CREATE TABLE dbo.orders (
        order_id INT IDENTITY(1,1) PRIMARY KEY,
        order_number VARCHAR(20) NOT NULL UNIQUE,
        order_type VARCHAR(20),
        customer_id INT,
        supplier_id INT,
        order_date DATE NOT NULL,
        required_date DATE,
        shipped_date DATE,
        status VARCHAR(20) DEFAULT 'Draft',
        subtotal DECIMAL(15,2) DEFAULT 0,
        tax_amount DECIMAL(15,2) DEFAULT 0,
        total_amount DECIMAL(15,2) DEFAULT 0,
        notes NVARCHAR(500),
        created_by VARCHAR(50),
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    """CREATE TABLE dbo.order_items (
        item_id INT IDENTITY(1,1) PRIMARY KEY,
        order_id INT NOT NULL,
        line_number INT NOT NULL,
        product_code VARCHAR(50) NOT NULL,
        product_name NVARCHAR(200),
        quantity INT NOT NULL,
        unit_price DECIMAL(15,2) NOT NULL,
        discount_percent DECIMAL(5,2) DEFAULT 0,
        status VARCHAR(20) DEFAULT 'Pending',
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    "IF OBJECT_ID('dbo.goods_received_notes', 'U') IS NOT NULL DROP TABLE dbo.goods_received_notes",
    """CREATE TABLE dbo.goods_received_notes (
        grn_id INT IDENTITY(1,1) PRIMARY KEY,
        grn_number VARCHAR(20) NOT NULL UNIQUE,
        po_number VARCHAR(20),
        supplier_id INT,
        received_date DATE NOT NULL,
        warehouse_code VARCHAR(20),
        product_code VARCHAR(50) NOT NULL,
        product_name NVARCHAR(200),
        quantity_ordered INT,
        quantity_received INT NOT NULL,
        quantity_accepted INT,
        quantity_rejected INT DEFAULT 0,
        rejection_reason NVARCHAR(500),
        unit_cost DECIMAL(15,2),
        status VARCHAR(20) DEFAULT 'Received',
        inspected_by VARCHAR(50),
        inspection_date DATE,
        notes NVARCHAR(500),
        created_date DATETIME DEFAULT GETDATE()
    )""",
    
    "IF OBJECT_ID('dbo.open_nr', 'U') IS NOT NULL DROP TABLE dbo.open_nr",
    """CREATE TABLE dbo.open_nr (
        nr_id INT IDENTITY(1,1) PRIMARY KEY,
        nr_number VARCHAR(20) NOT NULL UNIQUE,
        nr_type VARCHAR(50),
        severity VARCHAR(20),
        reference_type VARCHAR(50),
        reference_number VARCHAR(50),
        supplier_id INT,
        product_code VARCHAR(50),
        description NVARCHAR(MAX),
        root_cause NVARCHAR(MAX),
        corrective_action NVARCHAR(MAX),
        reported_date DATE NOT NULL,
        due_date DATE,
        closed_date DATE,
        status VARCHAR(20) DEFAULT 'Open',
        reported_by VARCHAR(50),
        assigned_to VARCHAR(50),
        cost_impact DECIMAL(15,2) DEFAULT 0,
        created_date DATETIME DEFAULT GETDATE()
    )""",
]

# Sample data inserts
data_statements = [
    # Customer Master Data
    """INSERT INTO dbo.customer_master (customer_code, customer_name, customer_type, contact_name, email, phone, address_line1, city, state, postal_code, credit_limit, payment_terms)
    VALUES
    ('CUST001', 'Acme Corporation', 'Enterprise', 'John Smith', 'john.smith@acme.com', '555-0101', '100 Main Street', 'New York', 'NY', '10001', 500000.00, 45),
    ('CUST002', 'Global Retail Inc', 'Retail', 'Sarah Johnson', 'sarah.j@globalretail.com', '555-0102', '250 Commerce Blvd', 'Los Angeles', 'CA', '90001', 250000.00, 30),
    ('CUST003', 'Metro Distributors', 'Distributor', 'Mike Brown', 'mbrown@metrodist.com', '555-0103', '500 Industrial Ave', 'Chicago', 'IL', '60601', 750000.00, 60),
    ('CUST004', 'QuickMart Stores', 'Retail', 'Lisa Chen', 'lchen@quickmart.com', '555-0104', '75 Retail Plaza', 'Houston', 'TX', '77001', 150000.00, 30),
    ('CUST005', 'Pacific Wholesale', 'Wholesale', 'David Lee', 'dlee@pacificwholesale.com', '555-0105', '800 Harbor Drive', 'Seattle', 'WA', '98101', 1000000.00, 45)""",
    
    # POS Details
    """INSERT INTO dbo.pos_details (customer_id, pos_location_code, pos_location_name, store_type, region, manager_name, daily_capacity, opening_date)
    VALUES
    (2, 'POS-GR-001', 'Global Retail Downtown', 'Flagship', 'West', 'Tom Anderson', 500, '2020-01-15'),
    (2, 'POS-GR-002', 'Global Retail Mall', 'Mall Store', 'West', 'Nancy White', 300, '2021-03-20'),
    (4, 'POS-QM-001', 'QuickMart Central', 'Supermarket', 'South', 'Maria Santos', 800, '2019-08-10')""",
    
    # Migration Staging
    """INSERT INTO dbo.customer_migration_staging (legacy_customer_id, legacy_customer_name, legacy_address, legacy_phone, legacy_email, legacy_credit_limit, migration_status, batch_id)
    VALUES
    ('OLD-1001', 'ACME CORP', '100 MAIN ST, NEW YORK NY 10001', '5550101', 'JOHN@ACME.COM', '500000', 'Loaded', 1),
    ('OLD-1002', 'GLOBAL RETAIL', '250 COMMERCE, LA CA 90001', '5550102', NULL, '250000', 'Mapped', 1),
    ('OLD-1003', 'INVALID CUSTOMER', NULL, 'BAD-PHONE', 'NOT-AN-EMAIL', 'NOT-A-NUMBER', 'Error', 2)""",
    
    # Mapping Rules
    """INSERT INTO dbo.mapping_rules (rule_name, source_system, source_field, target_system, target_field, transformation_type, transformation_logic, is_required)
    VALUES
    ('Customer Name', 'Legacy', 'legacy_customer_name', 'ERP', 'customer_name', 'Direct', 'PROPER(TRIM(source))', 1),
    ('Customer Code', 'Legacy', 'legacy_customer_id', 'ERP', 'customer_code', 'Calculation', 'REPLACE(source, OLD-, CUST)', 1),
    ('Phone Format', 'Legacy', 'legacy_phone', 'ERP', 'phone', 'Calculation', 'FORMAT_PHONE(source)', 0)""",
    
    # ERP Load Files
    """INSERT INTO dbo.erp_load_files (file_name, file_type, file_path, record_count, file_size_kb, status, erp_batch_id, loaded_date)
    VALUES
    ('customer_load_20260115.csv', 'Customer', 'C:/ERP/Loads/', 150, 45, 'Loaded', 'BATCH-2026-001', '2026-01-15'),
    ('supplier_load_20260118.csv', 'Supplier', 'C:/ERP/Loads/', 50, 18, 'Loaded', 'BATCH-2026-003', '2026-01-18'),
    ('inventory_load_20260125.csv', 'Inventory', 'C:/ERP/Loads/', 500, 125, 'Validated', NULL, NULL)""",
    
    # Supplier Master
    """INSERT INTO dbo.supplier_master (supplier_code, supplier_name, supplier_type, contact_name, email, phone, address, city, country, payment_terms, lead_time_days, quality_rating, is_approved)
    VALUES
    ('SUP001', 'Premier Manufacturing Ltd', 'Manufacturer', 'Wang Wei', 'wang.wei@premier-mfg.com', '+86-21-5555-0001', '888 Industrial Zone', 'Shanghai', 'China', 60, 21, 4.50, 1),
    ('SUP002', 'EuroTech Components', 'Manufacturer', 'Hans Mueller', 'h.mueller@eurotech.de', '+49-89-5555-0002', '50 Technik Strasse', 'Munich', 'Germany', 45, 14, 4.75, 1),
    ('SUP003', 'American Steel Corp', 'Raw Material', 'Bob Johnson', 'bjohnson@amsteel.com', '555-0201', '1000 Steel Way', 'Pittsburgh', 'USA', 30, 7, 4.25, 1)""",
    
    # Supplier Products
    """INSERT INTO dbo.supplier_products (supplier_id, product_code, product_name, category, unit_price, min_order_qty, lead_time_days)
    VALUES
    (1, 'ELEC-001', 'Circuit Board Type A', 'Electronics', 25.50, 100, 21),
    (1, 'ELEC-002', 'Circuit Board Type B', 'Electronics', 35.75, 50, 21),
    (2, 'MECH-001', 'Precision Gear Set', 'Mechanical', 120.00, 20, 14),
    (3, 'RAW-001', 'Steel Sheet 4x8', 'Raw Material', 150.00, 10, 7)""",
    
    # Inventory
    """INSERT INTO dbo.inventory (product_code, product_name, category, warehouse_code, warehouse_name, quantity_on_hand, quantity_reserved, reorder_level, reorder_quantity, unit_cost, last_received_date)
    VALUES
    ('ELEC-001', 'Circuit Board Type A', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 500, 50, 100, 250, 25.50, '2026-01-25'),
    ('ELEC-002', 'Circuit Board Type B', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 250, 30, 50, 150, 35.75, '2026-01-20'),
    ('MECH-001', 'Precision Gear Set', 'Mechanical', 'WH-WEST', 'West Coast Warehouse', 120, 20, 30, 60, 120.00, '2026-01-22'),
    ('RAW-001', 'Steel Sheet 4x8', 'Raw Material', 'WH-CENTRAL', 'Central Distribution', 50, 5, 20, 40, 150.00, '2026-01-10')""",
    
    # Orders
    """INSERT INTO dbo.orders (order_number, order_type, customer_id, order_date, required_date, shipped_date, status, subtotal, tax_amount, total_amount, created_by)
    VALUES
    ('SO-2026-0001', 'Sales', 1, '2026-01-15', '2026-01-22', '2026-01-20', 'Delivered', 5500.00, 440.00, 5940.00, 'jsmith'),
    ('SO-2026-0002', 'Sales', 3, '2026-01-18', '2026-01-25', NULL, 'Processing', 12500.00, 1000.00, 13500.00, 'mjones'),
    ('SO-2026-0003', 'Sales', 5, '2026-01-20', '2026-01-30', NULL, 'Confirmed', 8750.00, 700.00, 9450.00, 'asmith'),
    ('PO-2026-0001', 'Purchase', NULL, '2026-01-10', '2026-01-31', '2026-01-28', 'Delivered', 25500.00, 0.00, 25500.00, 'procurement')""",
    
    # Order Items
    """INSERT INTO dbo.order_items (order_id, line_number, product_code, product_name, quantity, unit_price, discount_percent, status)
    VALUES
    (1, 1, 'ELEC-001', 'Circuit Board Type A', 100, 35.00, 5.00, 'Delivered'),
    (1, 2, 'ELEC-002', 'Circuit Board Type B', 50, 50.00, 5.00, 'Delivered'),
    (2, 1, 'MECH-001', 'Precision Gear Set', 50, 150.00, 10.00, 'Processing'),
    (3, 1, 'RAW-001', 'Steel Sheet 4x8', 25, 200.00, 0.00, 'Pending')""",
    
    # GRN
    """INSERT INTO dbo.goods_received_notes (grn_number, po_number, supplier_id, received_date, warehouse_code, product_code, product_name, quantity_ordered, quantity_received, quantity_accepted, quantity_rejected, rejection_reason, unit_cost, status, inspected_by, inspection_date)
    VALUES
    ('GRN-2026-0001', 'PO-2026-0001', 1, '2026-01-28', 'WH-EAST', 'ELEC-001', 'Circuit Board Type A', 500, 500, 498, 2, 'Damaged in transit', 25.50, 'Accepted', 'QC-Team', '2026-01-28'),
    ('GRN-2026-0002', 'PO-2026-0001', 1, '2026-01-28', 'WH-EAST', 'ELEC-002', 'Circuit Board Type B', 200, 200, 200, 0, NULL, 35.75, 'Accepted', 'QC-Team', '2026-01-28')""",
    
    # Open NR
    """INSERT INTO dbo.open_nr (nr_number, nr_type, severity, reference_type, reference_number, supplier_id, product_code, description, root_cause, corrective_action, reported_date, due_date, status, reported_by, assigned_to, cost_impact)
    VALUES
    ('NR-2026-0001', 'Quality', 'Major', 'GRN', 'GRN-2026-0001', 1, 'ELEC-001', '2 circuit boards damaged during shipping', 'Inadequate packaging', 'Supplier to implement foam inserts', '2026-01-28', '2026-02-10', 'In Progress', 'QC-Team', 'Supplier-Quality', 51.00),
    ('NR-2026-0002', 'Quantity', 'Minor', 'GRN', 'GRN-2026-0003', 3, 'RAW-001', 'Short shipment - 5 sheets missing', 'Warehouse picking error', 'Credit note issued', '2026-01-10', '2026-01-20', 'Closed', 'Receiving', 'Procurement', 750.00),
    ('NR-2026-0003', 'Documentation', 'Minor', 'PO', 'PO-2026-0002', 2, NULL, 'Missing Certificate of Conformance', NULL, NULL, '2026-01-20', '2026-02-01', 'Open', 'QC-Team', 'Procurement', 0.00)""",
]

print("Creating tables...")
with get_connection(cfg, database_override="test") as conn:
    conn.autocommit = True
    cur = conn.cursor()
    
    for i, sql in enumerate(statements, 1):
        try:
            cur.execute(sql)
            print(f"  [{i}/{len(statements)}] OK")
        except Exception as e:
            print(f"  [{i}/{len(statements)}] Error: {e}")

print("\nLoading sample data...")
with get_connection(cfg, database_override="test") as conn:
    conn.autocommit = True
    cur = conn.cursor()
    
    for i, sql in enumerate(data_statements, 1):
        try:
            cur.execute(sql)
            print(f"  [{i}/{len(data_statements)}] OK - {cur.rowcount} rows")
        except Exception as e:
            print(f"  [{i}/{len(data_statements)}] Error: {e}")

print("\nDone!")
