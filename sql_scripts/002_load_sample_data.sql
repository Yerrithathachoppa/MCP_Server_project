-- ============================================================
-- Sample Data for Logistics & ERP Migration Database
-- Project: MCP SQL Server Tools Demo
-- ============================================================

USE [test];
GO

-- ============================================================
-- PROJECT 1: CUSTOMER & POS DATA
-- ============================================================

-- Customer Master Data
INSERT INTO dbo.customer_master 
(customer_code, customer_name, customer_type, contact_name, email, phone, address_line1, city, state, postal_code, country, credit_limit, payment_terms)
VALUES
('CUST001', 'Acme Corporation', 'Enterprise', 'John Smith', 'john.smith@acme.com', '555-0101', '100 Main Street', 'New York', 'NY', '10001', 'USA', 500000.00, 45),
('CUST002', 'Global Retail Inc', 'Retail', 'Sarah Johnson', 'sarah.j@globalretail.com', '555-0102', '250 Commerce Blvd', 'Los Angeles', 'CA', '90001', 'USA', 250000.00, 30),
('CUST003', 'Metro Distributors', 'Distributor', 'Mike Brown', 'mbrown@metrodist.com', '555-0103', '500 Industrial Ave', 'Chicago', 'IL', '60601', 'USA', 750000.00, 60),
('CUST004', 'QuickMart Stores', 'Retail', 'Lisa Chen', 'lchen@quickmart.com', '555-0104', '75 Retail Plaza', 'Houston', 'TX', '77001', 'USA', 150000.00, 30),
('CUST005', 'Pacific Wholesale', 'Wholesale', 'David Lee', 'dlee@pacificwholesale.com', '555-0105', '800 Harbor Drive', 'Seattle', 'WA', '98101', 'USA', 1000000.00, 45),
('CUST006', 'Eastern Trading Co', 'Enterprise', 'Emma Wilson', 'ewilson@easterntrading.com', '555-0106', '300 Trade Center', 'Boston', 'MA', '02101', 'USA', 600000.00, 30),
('CUST007', 'Sunrise Markets', 'Retail', 'James Garcia', 'jgarcia@sunrisemkts.com', '555-0107', '150 Market Street', 'Miami', 'FL', '33101', 'USA', 200000.00, 30),
('CUST008', 'Mountain Supply Co', 'Distributor', 'Amy Rodriguez', 'arodriguez@mountainsupply.com', '555-0108', '900 Mountain Road', 'Denver', 'CO', '80201', 'USA', 450000.00, 45),
('CUST009', 'Valley Electronics', 'Wholesale', 'Robert Kim', 'rkim@valleyelec.com', '555-0109', '425 Tech Park', 'San Jose', 'CA', '95101', 'USA', 800000.00, 30),
('CUST010', 'Midwest Manufacturing', 'Enterprise', 'Jennifer Taylor', 'jtaylor@midwestmfg.com', '555-0110', '1200 Factory Lane', 'Detroit', 'MI', '48201', 'USA', 1500000.00, 60);
GO

-- POS Details
INSERT INTO dbo.pos_details 
(customer_id, pos_location_code, pos_location_name, store_type, region, manager_name, daily_capacity, opening_date)
VALUES
(2, 'POS-GR-001', 'Global Retail Downtown', 'Flagship', 'West', 'Tom Anderson', 500, '2020-01-15'),
(2, 'POS-GR-002', 'Global Retail Mall', 'Mall Store', 'West', 'Nancy White', 300, '2021-03-20'),
(2, 'POS-GR-003', 'Global Retail Express', 'Express', 'West', 'Chris Martin', 150, '2022-06-01'),
(4, 'POS-QM-001', 'QuickMart Central', 'Supermarket', 'South', 'Maria Santos', 800, '2019-08-10'),
(4, 'POS-QM-002', 'QuickMart North', 'Supermarket', 'South', 'Kevin Brown', 600, '2020-11-25'),
(7, 'POS-SM-001', 'Sunrise Main', 'Grocery', 'Southeast', 'Patricia Lopez', 400, '2018-05-01'),
(7, 'POS-SM-002', 'Sunrise Beach', 'Grocery', 'Southeast', 'Daniel Harris', 350, '2021-07-15');
GO

-- Migration Staging Data (simulating legacy system import)
INSERT INTO dbo.customer_migration_staging 
(legacy_customer_id, legacy_customer_name, legacy_address, legacy_phone, legacy_email, legacy_credit_limit, migration_status, batch_id)
VALUES
('OLD-1001', 'ACME CORP', '100 MAIN ST, NEW YORK NY 10001', '5550101', 'JOHN@ACME.COM', '500000', 'Loaded', 1),
('OLD-1002', 'GLOBAL RETAIL', '250 COMMERCE, LA CA 90001', '5550102', NULL, '250000', 'Loaded', 1),
('OLD-1003', 'METRO DIST LLC', '500 INDUSTRIAL, CHICAGO', '555-0103', 'MBROWN@METRO.COM', '750K', 'Mapped', 1),
('OLD-1004', 'QUICK-MART', '75 RETAIL PLZ HOUSTON TX', NULL, 'QMART@EMAIL.COM', '150000.00', 'Validated', 2),
('OLD-1005', 'PACIFIC WHOLE SALE', '800 HARBOR DR SEATTLE WA', '555.0105', 'CONTACT@PWS.COM', '1M', 'Pending', 2),
('OLD-1006', 'INVALID CUSTOMER', NULL, 'BAD-PHONE', 'NOT-AN-EMAIL', 'NOT-A-NUMBER', 'Error', 2);
UPDATE dbo.customer_migration_staging SET validation_errors = 'Invalid address, Invalid phone format, Invalid email format, Invalid credit limit' WHERE legacy_customer_id = 'OLD-1006';
UPDATE dbo.customer_migration_staging SET mapped_customer_id = 1 WHERE legacy_customer_id = 'OLD-1001';
UPDATE dbo.customer_migration_staging SET mapped_customer_id = 2 WHERE legacy_customer_id = 'OLD-1002';
UPDATE dbo.customer_migration_staging SET mapped_customer_id = 3 WHERE legacy_customer_id = 'OLD-1003';
GO

-- Mapping Rules
INSERT INTO dbo.mapping_rules 
(rule_name, source_system, source_field, target_system, target_field, transformation_type, transformation_logic, is_required)
VALUES
('Customer Name', 'Legacy', 'legacy_customer_name', 'ERP', 'customer_name', 'Direct', 'PROPER(TRIM(source))', 1),
('Customer Code', 'Legacy', 'legacy_customer_id', 'ERP', 'customer_code', 'Calculation', 'REPLACE(source, ''OLD-'', ''CUST'')', 1),
('Phone Format', 'Legacy', 'legacy_phone', 'ERP', 'phone', 'Calculation', 'FORMAT_PHONE(source, ''XXX-XXX-XXXX'')', 0),
('Email Lowercase', 'Legacy', 'legacy_email', 'ERP', 'email', 'Calculation', 'LOWER(TRIM(source))', 0),
('Credit Limit Parse', 'Legacy', 'legacy_credit_limit', 'ERP', 'credit_limit', 'Calculation', 'PARSE_CURRENCY(source)', 1),
('Address Split City', 'Legacy', 'legacy_address', 'ERP', 'city', 'Split', 'EXTRACT_CITY(source)', 0),
('Address Split State', 'Legacy', 'legacy_address', 'ERP', 'state', 'Split', 'EXTRACT_STATE(source)', 0),
('Default Country', 'Legacy', NULL, 'ERP', 'country', 'Default', NULL, 0);
UPDATE dbo.mapping_rules SET default_value = 'USA' WHERE rule_name = 'Default Country';
GO

-- ERP Load Files
INSERT INTO dbo.erp_load_files 
(file_name, file_type, file_path, record_count, file_size_kb, status, erp_batch_id, loaded_date)
VALUES
('customer_load_20260115.csv', 'Customer', 'C:\ERP\Loads\Customers\', 150, 45, 'Loaded', 'BATCH-2026-001', '2026-01-15 08:30:00'),
('customer_load_20260120.csv', 'Customer', 'C:\ERP\Loads\Customers\', 75, 22, 'Loaded', 'BATCH-2026-002', '2026-01-20 09:15:00'),
('supplier_load_20260118.csv', 'Supplier', 'C:\ERP\Loads\Suppliers\', 50, 18, 'Loaded', 'BATCH-2026-003', '2026-01-18 10:00:00'),
('inventory_load_20260125.csv', 'Inventory', 'C:\ERP\Loads\Inventory\', 500, 125, 'Validated', NULL, NULL),
('order_load_20260128.csv', 'Order', 'C:\ERP\Loads\Orders\', 200, 85, 'Generated', NULL, NULL);
GO

-- ============================================================
-- PROJECT 2: SUPPLIER DATA
-- ============================================================

-- Supplier Master
INSERT INTO dbo.supplier_master 
(supplier_code, supplier_name, supplier_type, contact_name, email, phone, address, city, country, tax_id, payment_terms, lead_time_days, quality_rating, is_approved)
VALUES
('SUP001', 'Premier Manufacturing Ltd', 'Manufacturer', 'Wang Wei', 'wang.wei@premier-mfg.com', '+86-21-5555-0001', '888 Industrial Zone', 'Shanghai', 'China', 'CN123456789', 60, 21, 4.50, 1),
('SUP002', 'EuroTech Components', 'Manufacturer', 'Hans Mueller', 'h.mueller@eurotech.de', '+49-89-5555-0002', '50 Technik Strasse', 'Munich', 'Germany', 'DE987654321', 45, 14, 4.75, 1),
('SUP003', 'American Steel Corp', 'Raw Material', 'Bob Johnson', 'bjohnson@amsteel.com', '555-0201', '1000 Steel Way', 'Pittsburgh', 'USA', '12-3456789', 30, 7, 4.25, 1),
('SUP004', 'Pacific Plastics', 'Raw Material', 'Kenji Tanaka', 'ktanaka@pacificplastics.jp', '+81-3-5555-0003', '100 Polymer Road', 'Tokyo', 'Japan', 'JP111222333', 45, 28, 4.00, 1),
('SUP005', 'QuickShip Logistics', 'Service', 'Maria Gonzalez', 'mgonzalez@quickship.com', '555-0202', '500 Freight Blvd', 'Dallas', 'USA', '98-7654321', 15, 3, 4.60, 1),
('SUP006', 'Budget Parts Inc', 'Distributor', 'Steve Clark', 'sclark@budgetparts.com', '555-0203', '200 Discount Drive', 'Phoenix', 'USA', '45-6789012', 30, 5, 3.25, 0),
('SUP007', 'TechSource Asia', 'Wholesaler', 'Li Ming', 'liming@techsource.cn', '+86-755-5555-0004', '200 Electronics Park', 'Shenzhen', 'China', 'CN998877665', 45, 18, 4.10, 1);
GO

-- Supplier Products
INSERT INTO dbo.supplier_products 
(supplier_id, product_code, product_name, category, unit_price, min_order_qty, lead_time_days)
VALUES
(1, 'ELEC-001', 'Circuit Board Type A', 'Electronics', 25.50, 100, 21),
(1, 'ELEC-002', 'Circuit Board Type B', 'Electronics', 35.75, 50, 21),
(1, 'ELEC-003', 'LED Display Module', 'Electronics', 85.00, 25, 28),
(2, 'MECH-001', 'Precision Gear Set', 'Mechanical', 120.00, 20, 14),
(2, 'MECH-002', 'Bearing Assembly', 'Mechanical', 45.50, 50, 14),
(3, 'RAW-001', 'Steel Sheet 4x8', 'Raw Material', 150.00, 10, 7),
(3, 'RAW-002', 'Aluminum Rod 1"', 'Raw Material', 25.00, 100, 7),
(4, 'RAW-003', 'ABS Pellets 25kg', 'Raw Material', 85.00, 20, 28),
(4, 'RAW-004', 'Polycarbonate Sheet', 'Raw Material', 95.00, 15, 28),
(7, 'ELEC-004', 'Power Supply Unit', 'Electronics', 55.00, 50, 18),
(7, 'ELEC-005', 'Cooling Fan Assembly', 'Electronics', 18.50, 100, 18);
GO

-- ============================================================
-- PROJECT 3: INVENTORY & TRANSACTIONS
-- ============================================================

-- Inventory
INSERT INTO dbo.inventory 
(product_code, product_name, category, warehouse_code, warehouse_name, quantity_on_hand, quantity_reserved, reorder_level, reorder_quantity, unit_cost, last_received_date, last_issued_date)
VALUES
('ELEC-001', 'Circuit Board Type A', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 500, 50, 100, 250, 25.50, '2026-01-25', '2026-01-28'),
('ELEC-002', 'Circuit Board Type B', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 250, 30, 50, 150, 35.75, '2026-01-20', '2026-01-27'),
('ELEC-003', 'LED Display Module', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 75, 10, 25, 50, 85.00, '2026-01-15', '2026-01-26'),
('MECH-001', 'Precision Gear Set', 'Mechanical', 'WH-WEST', 'West Coast Warehouse', 120, 20, 30, 60, 120.00, '2026-01-22', '2026-01-28'),
('MECH-002', 'Bearing Assembly', 'Mechanical', 'WH-WEST', 'West Coast Warehouse', 300, 45, 75, 150, 45.50, '2026-01-18', '2026-01-27'),
('RAW-001', 'Steel Sheet 4x8', 'Raw Material', 'WH-CENTRAL', 'Central Distribution', 50, 5, 20, 40, 150.00, '2026-01-10', '2026-01-25'),
('RAW-002', 'Aluminum Rod 1"', 'Raw Material', 'WH-CENTRAL', 'Central Distribution', 800, 100, 200, 400, 25.00, '2026-01-28', '2026-01-29'),
('RAW-003', 'ABS Pellets 25kg', 'Raw Material', 'WH-CENTRAL', 'Central Distribution', 150, 25, 50, 100, 85.00, '2026-01-12', '2026-01-24'),
('ELEC-004', 'Power Supply Unit', 'Electronics', 'WH-EAST', 'East Coast Warehouse', 200, 35, 50, 100, 55.00, '2026-01-23', '2026-01-28'),
('ELEC-005', 'Cooling Fan Assembly', 'Electronics', 'WH-WEST', 'West Coast Warehouse', 450, 60, 100, 200, 18.50, '2026-01-26', '2026-01-29');
GO

-- Orders
INSERT INTO dbo.orders 
(order_number, order_type, customer_id, order_date, required_date, shipped_date, status, subtotal, tax_amount, total_amount, created_by)
VALUES
('SO-2026-0001', 'Sales', 1, '2026-01-15', '2026-01-22', '2026-01-20', 'Delivered', 5500.00, 440.00, 5940.00, 'jsmith'),
('SO-2026-0002', 'Sales', 3, '2026-01-18', '2026-01-25', '2026-01-24', 'Shipped', 12500.00, 1000.00, 13500.00, 'mjones'),
('SO-2026-0003', 'Sales', 5, '2026-01-20', '2026-01-30', NULL, 'Processing', 8750.00, 700.00, 9450.00, 'asmith'),
('SO-2026-0004', 'Sales', 2, '2026-01-22', '2026-02-01', NULL, 'Confirmed', 3200.00, 256.00, 3456.00, 'jsmith'),
('SO-2026-0005', 'Sales', 8, '2026-01-25', '2026-02-05', NULL, 'Draft', 15000.00, 1200.00, 16200.00, 'bwilson'),
('PO-2026-0001', 'Purchase', NULL, '2026-01-10', '2026-01-31', '2026-01-28', 'Delivered', 25500.00, 0.00, 25500.00, 'procurement'),
('PO-2026-0002', 'Purchase', NULL, '2026-01-15', '2026-02-05', NULL, 'Confirmed', 18750.00, 0.00, 18750.00, 'procurement'),
('PO-2026-0003', 'Purchase', NULL, '2026-01-28', '2026-02-25', NULL, 'Draft', 42000.00, 0.00, 42000.00, 'procurement');
UPDATE dbo.orders SET supplier_id = 1 WHERE order_number = 'PO-2026-0001';
UPDATE dbo.orders SET supplier_id = 2 WHERE order_number = 'PO-2026-0002';
UPDATE dbo.orders SET supplier_id = 3 WHERE order_number = 'PO-2026-0003';
GO

-- Order Items
INSERT INTO dbo.order_items 
(order_id, line_number, product_code, product_name, quantity, unit_price, discount_percent, status)
VALUES
(1, 1, 'ELEC-001', 'Circuit Board Type A', 100, 35.00, 5.00, 'Delivered'),
(1, 2, 'ELEC-002', 'Circuit Board Type B', 50, 50.00, 5.00, 'Delivered'),
(2, 1, 'MECH-001', 'Precision Gear Set', 50, 150.00, 10.00, 'Shipped'),
(2, 2, 'MECH-002', 'Bearing Assembly', 100, 60.00, 5.00, 'Shipped'),
(3, 1, 'ELEC-003', 'LED Display Module', 25, 125.00, 0.00, 'Allocated'),
(3, 2, 'ELEC-004', 'Power Supply Unit', 75, 75.00, 5.00, 'Pending'),
(4, 1, 'ELEC-005', 'Cooling Fan Assembly', 200, 25.00, 10.00, 'Pending'),
(5, 1, 'RAW-001', 'Steel Sheet 4x8', 50, 200.00, 0.00, 'Pending'),
(5, 2, 'RAW-002', 'Aluminum Rod 1"', 200, 35.00, 5.00, 'Pending'),
(6, 1, 'ELEC-001', 'Circuit Board Type A', 500, 25.50, 0.00, 'Delivered'),
(6, 2, 'ELEC-002', 'Circuit Board Type B', 200, 35.75, 0.00, 'Delivered'),
(7, 1, 'MECH-001', 'Precision Gear Set', 100, 120.00, 0.00, 'Pending'),
(7, 2, 'MECH-002', 'Bearing Assembly', 150, 45.50, 0.00, 'Pending'),
(8, 1, 'RAW-001', 'Steel Sheet 4x8', 200, 150.00, 0.00, 'Pending'),
(8, 2, 'RAW-002', 'Aluminum Rod 1"', 600, 25.00, 0.00, 'Pending');
GO

-- Goods Received Notes (GRN)
INSERT INTO dbo.goods_received_notes 
(grn_number, po_number, supplier_id, received_date, warehouse_code, product_code, product_name, quantity_ordered, quantity_received, quantity_accepted, quantity_rejected, rejection_reason, unit_cost, status, inspected_by, inspection_date)
VALUES
('GRN-2026-0001', 'PO-2026-0001', 1, '2026-01-28', 'WH-EAST', 'ELEC-001', 'Circuit Board Type A', 500, 500, 498, 2, 'Damaged in transit', 25.50, 'Accepted', 'QC-Team', '2026-01-28'),
('GRN-2026-0002', 'PO-2026-0001', 1, '2026-01-28', 'WH-EAST', 'ELEC-002', 'Circuit Board Type B', 200, 200, 200, 0, NULL, 35.75, 'Accepted', 'QC-Team', '2026-01-28'),
('GRN-2026-0003', 'PO-2025-0050', 3, '2026-01-10', 'WH-CENTRAL', 'RAW-001', 'Steel Sheet 4x8', 100, 95, 90, 5, 'Surface defects', 150.00, 'Partial', 'QC-Team', '2026-01-10'),
('GRN-2026-0004', 'PO-2025-0055', 4, '2026-01-12', 'WH-CENTRAL', 'RAW-003', 'ABS Pellets 25kg', 200, 200, 200, 0, NULL, 85.00, 'Accepted', 'QC-Team', '2026-01-12'),
('GRN-2026-0005', 'PO-2025-0060', 7, '2026-01-26', 'WH-WEST', 'ELEC-005', 'Cooling Fan Assembly', 300, 300, 295, 5, 'Failed electrical test', 18.50, 'Accepted', 'QC-Team', '2026-01-27');
GO

-- Open Non-Conformance Reports
INSERT INTO dbo.open_nr 
(nr_number, nr_type, severity, reference_type, reference_number, supplier_id, product_code, description, root_cause, corrective_action, reported_date, due_date, status, reported_by, assigned_to, cost_impact)
VALUES
('NR-2026-0001', 'Quality', 'Major', 'GRN', 'GRN-2026-0001', 1, 'ELEC-001', '2 circuit boards damaged during shipping - bent pins and cracked solder joints', 'Inadequate packaging for international shipping', 'Supplier to implement foam inserts and anti-static packaging', '2026-01-28', '2026-02-10', 'In Progress', 'QC-Team', 'Supplier-Quality', 51.00),
('NR-2026-0002', 'Quantity', 'Minor', 'GRN', 'GRN-2026-0003', 3, 'RAW-001', 'Short shipment - 5 sheets missing from order', 'Warehouse picking error at supplier', 'Credit note issued, replacement scheduled', '2026-01-10', '2026-01-20', 'Closed', 'Receiving', 'Procurement', 750.00),
('NR-2026-0003', 'Quality', 'Critical', 'GRN', 'GRN-2026-0003', 3, 'RAW-001', '5 steel sheets with visible surface rust and pitting', 'Improper storage at supplier warehouse', 'Supplier audit scheduled, material rejected and returned', '2026-01-10', '2026-01-25', 'Pending Approval', 'QC-Team', 'Supplier-Quality', 750.00),
('NR-2026-0004', 'Quality', 'Minor', 'GRN', 'GRN-2026-0005', 7, 'ELEC-005', '5 cooling fans failed incoming electrical inspection', 'Component batch variation', 'Supplier implementing 100% testing', '2026-01-27', '2026-02-15', 'Open', 'QC-Team', 'Supplier-Quality', 92.50),
('NR-2026-0005', 'Documentation', 'Minor', 'PO', 'PO-2026-0002', 2, NULL, 'Missing Certificate of Conformance for gear sets', NULL, NULL, '2026-01-20', '2026-02-01', 'Open', 'QC-Team', 'Procurement', 0.00),
('NR-2026-0006', 'Delivery', 'Major', 'PO', 'PO-2025-0045', 6, 'MECH-002', 'Order delivered 2 weeks late causing production delay', 'Supplier capacity issues', 'Supplier removed from approved list pending review', '2026-01-05', '2026-01-15', 'Closed', 'Planning', 'Procurement', 5000.00);
UPDATE dbo.open_nr SET closed_date = '2026-01-18' WHERE nr_number = 'NR-2026-0002';
UPDATE dbo.open_nr SET closed_date = '2026-01-12' WHERE nr_number = 'NR-2026-0006';
GO

PRINT 'Sample data loaded successfully!';
GO

-- ============================================================
-- SUMMARY QUERIES FOR REPORTS
-- ============================================================

-- Customer Summary
SELECT 'Customer Summary' AS Report;
SELECT customer_type, COUNT(*) AS count, SUM(credit_limit) AS total_credit_limit
FROM dbo.customer_master GROUP BY customer_type;

-- Inventory Status
SELECT 'Inventory Status' AS Report;
SELECT category, COUNT(*) AS products, SUM(quantity_on_hand) AS total_qty, SUM(quantity_on_hand * unit_cost) AS total_value
FROM dbo.inventory GROUP BY category;

-- Open Orders by Status
SELECT 'Order Status' AS Report;
SELECT order_type, status, COUNT(*) AS count, SUM(total_amount) AS total_value
FROM dbo.orders GROUP BY order_type, status ORDER BY order_type, status;

-- Open NR Summary
SELECT 'Open NR Summary' AS Report;
SELECT status, severity, COUNT(*) AS count, SUM(cost_impact) AS total_cost_impact
FROM dbo.open_nr GROUP BY status, severity ORDER BY status, severity;

GO
