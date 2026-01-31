-- ============================================================
-- Logistics & ERP Migration Database Schema
-- Project: MCP SQL Server Tools Demo
-- ============================================================

USE [test];
GO

-- ============================================================
-- PROJECT 1: CUSTOMER & POS MIGRATION
-- ============================================================

-- Customer Master Data
IF OBJECT_ID('dbo.customer_master', 'U') IS NOT NULL DROP TABLE dbo.customer_master;
CREATE TABLE dbo.customer_master (
    customer_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_code VARCHAR(20) NOT NULL UNIQUE,
    customer_name NVARCHAR(200) NOT NULL,
    customer_type VARCHAR(20) NOT NULL CHECK (customer_type IN ('Retail', 'Wholesale', 'Distributor', 'Enterprise')),
    contact_name NVARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address_line1 NVARCHAR(200),
    address_line2 NVARCHAR(200),
    city NVARCHAR(100),
    state VARCHAR(50),
    postal_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    credit_limit DECIMAL(15,2) DEFAULT 0,
    payment_terms INT DEFAULT 30,
    is_active BIT DEFAULT 1,
    created_date DATETIME DEFAULT GETDATE(),
    modified_date DATETIME DEFAULT GETDATE()
);
GO

-- POS (Point of Sale) Details
IF OBJECT_ID('dbo.pos_details', 'U') IS NOT NULL DROP TABLE dbo.pos_details;
CREATE TABLE dbo.pos_details (
    pos_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES dbo.customer_master(customer_id),
    pos_location_code VARCHAR(20) NOT NULL,
    pos_location_name NVARCHAR(200),
    store_type VARCHAR(50),
    region VARCHAR(50),
    manager_name NVARCHAR(100),
    daily_capacity INT,
    opening_date DATE,
    is_active BIT DEFAULT 1,
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- Migration Staging (Old System Data)
IF OBJECT_ID('dbo.customer_migration_staging', 'U') IS NOT NULL DROP TABLE dbo.customer_migration_staging;
CREATE TABLE dbo.customer_migration_staging (
    staging_id INT IDENTITY(1,1) PRIMARY KEY,
    legacy_customer_id VARCHAR(50),
    legacy_customer_name NVARCHAR(200),
    legacy_address NVARCHAR(500),
    legacy_phone VARCHAR(50),
    legacy_email VARCHAR(100),
    legacy_credit_limit VARCHAR(50),
    raw_data NVARCHAR(MAX),
    migration_status VARCHAR(20) DEFAULT 'Pending' CHECK (migration_status IN ('Pending', 'Validated', 'Mapped', 'Loaded', 'Error')),
    validation_errors NVARCHAR(MAX),
    mapped_customer_id INT,
    batch_id INT,
    created_date DATETIME DEFAULT GETDATE(),
    processed_date DATETIME
);
GO

-- Business Mapping Rules
IF OBJECT_ID('dbo.mapping_rules', 'U') IS NOT NULL DROP TABLE dbo.mapping_rules;
CREATE TABLE dbo.mapping_rules (
    rule_id INT IDENTITY(1,1) PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    source_system VARCHAR(50) NOT NULL,
    source_field VARCHAR(100) NOT NULL,
    target_system VARCHAR(50) NOT NULL,
    target_field VARCHAR(100) NOT NULL,
    transformation_type VARCHAR(50) CHECK (transformation_type IN ('Direct', 'Lookup', 'Calculation', 'Concatenate', 'Split', 'Default')),
    transformation_logic NVARCHAR(MAX),
    default_value NVARCHAR(200),
    is_required BIT DEFAULT 0,
    is_active BIT DEFAULT 1,
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- ERP Load Files Tracking
IF OBJECT_ID('dbo.erp_load_files', 'U') IS NOT NULL DROP TABLE dbo.erp_load_files;
CREATE TABLE dbo.erp_load_files (
    load_id INT IDENTITY(1,1) PRIMARY KEY,
    file_name VARCHAR(200) NOT NULL,
    file_type VARCHAR(50) CHECK (file_type IN ('Customer', 'Supplier', 'Product', 'Order', 'Inventory')),
    file_path VARCHAR(500),
    record_count INT,
    file_size_kb INT,
    status VARCHAR(20) DEFAULT 'Generated' CHECK (status IN ('Generated', 'Validated', 'Uploaded', 'Loaded', 'Failed')),
    erp_batch_id VARCHAR(50),
    generated_date DATETIME DEFAULT GETDATE(),
    loaded_date DATETIME,
    error_message NVARCHAR(MAX)
);
GO

-- ============================================================
-- PROJECT 2: SUPPLIER MANAGEMENT
-- ============================================================

-- Supplier Master
IF OBJECT_ID('dbo.supplier_master', 'U') IS NOT NULL DROP TABLE dbo.supplier_master;
CREATE TABLE dbo.supplier_master (
    supplier_id INT IDENTITY(1,1) PRIMARY KEY,
    supplier_code VARCHAR(20) NOT NULL UNIQUE,
    supplier_name NVARCHAR(200) NOT NULL,
    supplier_type VARCHAR(50) CHECK (supplier_type IN ('Manufacturer', 'Distributor', 'Wholesaler', 'Raw Material', 'Service')),
    contact_name NVARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address NVARCHAR(500),
    city NVARCHAR(100),
    country VARCHAR(50),
    tax_id VARCHAR(50),
    payment_terms INT DEFAULT 30,
    lead_time_days INT DEFAULT 7,
    quality_rating DECIMAL(3,2) CHECK (quality_rating BETWEEN 0 AND 5),
    is_approved BIT DEFAULT 0,
    is_active BIT DEFAULT 1,
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- Supplier Products
IF OBJECT_ID('dbo.supplier_products', 'U') IS NOT NULL DROP TABLE dbo.supplier_products;
CREATE TABLE dbo.supplier_products (
    supplier_product_id INT IDENTITY(1,1) PRIMARY KEY,
    supplier_id INT NOT NULL REFERENCES dbo.supplier_master(supplier_id),
    product_code VARCHAR(50) NOT NULL,
    product_name NVARCHAR(200) NOT NULL,
    category VARCHAR(100),
    unit_price DECIMAL(15,2),
    min_order_qty INT DEFAULT 1,
    lead_time_days INT,
    is_active BIT DEFAULT 1,
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- ============================================================
-- PROJECT 3: INVENTORY & TRANSACTIONS
-- ============================================================

-- Product Inventory
IF OBJECT_ID('dbo.inventory', 'U') IS NOT NULL DROP TABLE dbo.inventory;
CREATE TABLE dbo.inventory (
    inventory_id INT IDENTITY(1,1) PRIMARY KEY,
    product_code VARCHAR(50) NOT NULL,
    product_name NVARCHAR(200) NOT NULL,
    category VARCHAR(100),
    warehouse_code VARCHAR(20) NOT NULL,
    warehouse_name NVARCHAR(100),
    quantity_on_hand INT DEFAULT 0,
    quantity_reserved INT DEFAULT 0,
    quantity_available AS (quantity_on_hand - quantity_reserved),
    reorder_level INT DEFAULT 10,
    reorder_quantity INT DEFAULT 100,
    unit_cost DECIMAL(15,2),
    last_received_date DATE,
    last_issued_date DATE,
    created_date DATETIME DEFAULT GETDATE(),
    modified_date DATETIME DEFAULT GETDATE()
);
GO

-- Orders Header
IF OBJECT_ID('dbo.orders', 'U') IS NOT NULL DROP TABLE dbo.orders;
CREATE TABLE dbo.orders (
    order_id INT IDENTITY(1,1) PRIMARY KEY,
    order_number VARCHAR(20) NOT NULL UNIQUE,
    order_type VARCHAR(20) CHECK (order_type IN ('Sales', 'Purchase', 'Transfer', 'Return')),
    customer_id INT,
    supplier_id INT,
    order_date DATE NOT NULL,
    required_date DATE,
    shipped_date DATE,
    status VARCHAR(20) DEFAULT 'Draft' CHECK (status IN ('Draft', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled')),
    subtotal DECIMAL(15,2) DEFAULT 0,
    tax_amount DECIMAL(15,2) DEFAULT 0,
    total_amount DECIMAL(15,2) DEFAULT 0,
    notes NVARCHAR(500),
    created_by VARCHAR(50),
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- Order Items
IF OBJECT_ID('dbo.order_items', 'U') IS NOT NULL DROP TABLE dbo.order_items;
CREATE TABLE dbo.order_items (
    item_id INT IDENTITY(1,1) PRIMARY KEY,
    order_id INT NOT NULL REFERENCES dbo.orders(order_id),
    line_number INT NOT NULL,
    product_code VARCHAR(50) NOT NULL,
    product_name NVARCHAR(200),
    quantity INT NOT NULL,
    unit_price DECIMAL(15,2) NOT NULL,
    discount_percent DECIMAL(5,2) DEFAULT 0,
    line_total AS (quantity * unit_price * (1 - discount_percent/100)),
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'Allocated', 'Picked', 'Shipped', 'Delivered', 'Cancelled')),
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- Goods Received Notes (GRN / RNV)
IF OBJECT_ID('dbo.goods_received_notes', 'U') IS NOT NULL DROP TABLE dbo.goods_received_notes;
CREATE TABLE dbo.goods_received_notes (
    grn_id INT IDENTITY(1,1) PRIMARY KEY,
    grn_number VARCHAR(20) NOT NULL UNIQUE,
    po_number VARCHAR(20),
    supplier_id INT REFERENCES dbo.supplier_master(supplier_id),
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
    total_value AS (quantity_accepted * unit_cost),
    status VARCHAR(20) DEFAULT 'Received' CHECK (status IN ('Received', 'Inspected', 'Accepted', 'Partial', 'Rejected')),
    inspected_by VARCHAR(50),
    inspection_date DATE,
    notes NVARCHAR(500),
    created_date DATETIME DEFAULT GETDATE()
);
GO

-- Open Non-Conformance Reports (Open NR)
IF OBJECT_ID('dbo.open_nr', 'U') IS NOT NULL DROP TABLE dbo.open_nr;
CREATE TABLE dbo.open_nr (
    nr_id INT IDENTITY(1,1) PRIMARY KEY,
    nr_number VARCHAR(20) NOT NULL UNIQUE,
    nr_type VARCHAR(50) CHECK (nr_type IN ('Quality', 'Quantity', 'Damage', 'Documentation', 'Delivery', 'Other')),
    severity VARCHAR(20) CHECK (severity IN ('Critical', 'Major', 'Minor')),
    reference_type VARCHAR(50),
    reference_number VARCHAR(50),
    supplier_id INT REFERENCES dbo.supplier_master(supplier_id),
    product_code VARCHAR(50),
    description NVARCHAR(MAX),
    root_cause NVARCHAR(MAX),
    corrective_action NVARCHAR(MAX),
    reported_date DATE NOT NULL,
    due_date DATE,
    closed_date DATE,
    status VARCHAR(20) DEFAULT 'Open' CHECK (status IN ('Open', 'In Progress', 'Pending Approval', 'Closed', 'Cancelled')),
    reported_by VARCHAR(50),
    assigned_to VARCHAR(50),
    cost_impact DECIMAL(15,2) DEFAULT 0,
    created_date DATETIME DEFAULT GETDATE()
);
GO

PRINT 'All tables created successfully!';
GO
