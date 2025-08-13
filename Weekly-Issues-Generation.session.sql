-- Step 1: Drop everything
DROP SCHEMA public CASCADE;

-- Step 2: Recreate schema
CREATE SCHEMA public;
SET search_path TO public;


-- =========================================
-- BATCH MODULE DATABASE SCHEMA
-- Correct dependency order for PostgreSQL
-- =========================================


-- 1. Company
CREATE TABLE company (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 2. User
CREATE TABLE "user" (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE,
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 3. Location
CREATE TABLE location (
    id SERIAL PRIMARY KEY,
    fk_company_id INT NOT NULL REFERENCES company(id),
    location_name VARCHAR(255) NOT NULL,
    longitude FLOAT NOT NULL,
    latitude FLOAT NOT NULL,
    description TEXT,
    is_blocked BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 4. Product
CREATE TABLE product (
    id SERIAL PRIMARY KEY,
    fk_company_id INT NOT NULL REFERENCES company(id),
    product_name VARCHAR(100) NOT NULL,
    description TEXT,
    is_blocked BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 5. QC Template
CREATE TABLE qc_template (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    fk_company_id INT REFERENCES company(id) ON DELETE CASCADE,
    is_deleted BOOLEAN DEFAULT FALSE,
    fk_created_by INT NOT NULL REFERENCES "user"(id),
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 6. Quality Check
CREATE TABLE quality_check (
    id SERIAL PRIMARY KEY,
    fk_qc_template_id INT NOT NULL REFERENCES qc_template(id),
    field VARCHAR(255) NOT NULL,
    expected_value VARCHAR(255),
    is_deleted BOOLEAN DEFAULT FALSE,
    fk_created_by INT NOT NULL REFERENCES "user"(id),
    fk_company_id INT REFERENCES company(id) ON DELETE CASCADE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 7. Batch
CREATE TABLE batch (
    id SERIAL PRIMARY KEY,
    fk_qc_template_id INT REFERENCES qc_template(id),
    status VARCHAR(50) CHECK (status IN ('Pending For QC', 'Issue Reported', 'Ready To Transport', 'In Transit', 'Active', 'Completed')),
    quantity FLOAT,
    selled_quantity FLOAT,
    transport_quantity FLOAT,
    returned_quantity FLOAT,
    expired_quantity FLOAT,
    fk_chef_id INT NOT NULL REFERENCES "user"(id),
    shift VARCHAR(20) CHECK (shift IN ('Morning', 'AfterNoon', 'Night')),
    fk_location_id INT REFERENCES location(id),
    fk_product_id INT REFERENCES product(id),
    note TEXT,
    production_date DATE NOT NULL,
    production_time TIME NOT NULL,
    expiry_date DATE NOT NULL,
    batch_number VARCHAR(255) UNIQUE NOT NULL,
    fk_company_id INT NOT NULL REFERENCES company(id),
    qc_verification BOOLEAN DEFAULT TRUE,
    is_deleted BOOLEAN DEFAULT FALSE,
    fk_created_by INT NOT NULL REFERENCES "user"(id),
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 8. Chef Check Value
CREATE TABLE chef_check_value (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    fk_check_id INT REFERENCES quality_check(id),
    fk_chef_id INT NOT NULL REFERENCES "user"(id),
    value VARCHAR(255) NOT NULL,
    custom_check VARCHAR(255),
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 9. QC Check Value
CREATE TABLE qc_check_value (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    fk_check_id INT REFERENCES quality_check(id),
    fk_qc_user_id INT REFERENCES "user"(id),
    value VARCHAR(255),
    custom_check VARCHAR(255),
    custom_chef_check VARCHAR(255),
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 10. Batch History
CREATE TABLE batch_history (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT REFERENCES batch(id) ON DELETE CASCADE,
    batch_number VARCHAR(255) NOT NULL,
    sequence_number INT NOT NULL,
    quantity FLOAT NOT NULL,
    is_issue_reported BOOLEAN DEFAULT FALSE,
    is_received BOOLEAN DEFAULT FALSE,
    location VARCHAR(255),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE(fk_batch_id, sequence_number)
);

-- 11. Box
CREATE TABLE box (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT REFERENCES batch(id),
    sequence_number INT NOT NULL,
    UNIQUE(fk_batch_id, sequence_number)
);

-- 12. Box Event
CREATE TABLE box_event (
    id SERIAL PRIMARY KEY,
    fk_box_id INT REFERENCES box(id) ON DELETE CASCADE,
    event_type VARCHAR(50) CHECK (event_type IN ('created', 'transported', 'shop_received', 'issue_reported', 'repaired')),
    description TEXT,
    fk_created_by INT NOT NULL REFERENCES "user"(id),
    fk_company_id INT NOT NULL REFERENCES company(id),
    quantity FLOAT,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 13. Batch Issue
CREATE TABLE batch_issue (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    severity VARCHAR(20) CHECK (severity IN ('Low', 'Medium', 'High')) DEFAULT 'Low',
    fk_created_by INT NOT NULL REFERENCES "user"(id),
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 14. Critical Findings
CREATE TABLE critical_findings (
    id SERIAL PRIMARY KEY,
    issue_type VARCHAR(50) CHECK (issue_type IN ('Expired', 'Defect With Item', 'Other')),
    description TEXT,
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    action_taken VARCHAR(50) CHECK (action_taken IN ('Not For Sale', 'Returned', 'Callback')),
    fk_reported_by INT NOT NULL REFERENCES "user"(id),
    fk_company_id INT NOT NULL REFERENCES company(id),
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 15. Product Ingredient
CREATE TABLE product_ingredient (
    id SERIAL PRIMARY KEY,
    fk_company_id INT NOT NULL REFERENCES company(id),
    fk_product_id INT NOT NULL REFERENCES product(id),
    name VARCHAR(255) NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 16. Batch Product Ingredients
CREATE TABLE batch_product_ingredients (
    id SERIAL PRIMARY KEY,
    fk_company_id INT NOT NULL REFERENCES company(id),
    fk_product_id INT NOT NULL REFERENCES product(id),
    fk_batch_product_ingredient_id INT REFERENCES batch_product_ingredients(id),
    quantity DECIMAL NOT NULL,
    unit VARCHAR(50),
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 17. Batch Ingredient
CREATE TABLE batch_ingredient (
    id SERIAL PRIMARY KEY,
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    fk_product_ingredient_id INT NOT NULL REFERENCES product_ingredient(id),
    fk_company_id INT NOT NULL REFERENCES company(id),
    value VARCHAR(255) NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 18. Team Members
CREATE TABLE team_members (
    id SERIAL PRIMARY KEY,
    employee_name VARCHAR(255) NOT NULL,
    fk_company_id INT NOT NULL REFERENCES company(id),
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 19. Batch Team
CREATE TABLE batch_team (
    id SERIAL PRIMARY KEY,
    team_member_id INT NOT NULL REFERENCES team_members(id),
    fk_batch_id INT REFERENCES batch(id) ON DELETE CASCADE,
    createdAt TIMESTAMP,
    updatedAt TIMESTAMP
);

-- 20. Batch Quality Manager
CREATE TABLE batch_quality_manager (
    id SERIAL PRIMARY KEY,
    fk_company_id INT NOT NULL REFERENCES company(id),
    fk_batch_id INT NOT NULL REFERENCES batch(id),
    fk_user_id INT NOT NULL REFERENCES "user"(id),
    description TEXT,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 21. Nutritional Facts
CREATE TABLE nutritional_facts (
    id SERIAL PRIMARY KEY,
    fk_product_id INT NOT NULL REFERENCES product(id),
    fk_company_id INT NOT NULL REFERENCES company(id),
    calories FLOAT NOT NULL,
    label VARCHAR(255),
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 22. Nutritional Facts Value
CREATE TABLE nutritional_facts_value (
    id SERIAL PRIMARY KEY,
    fk_nutritional_facts_id INT NOT NULL REFERENCES nutritional_facts(id) ON DELETE CASCADE,
    fk_company_id INT NOT NULL REFERENCES company(id),
    field VARCHAR(255) NOT NULL,
    value FLOAT NOT NULL,
    unit VARCHAR(50) NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);



-- =========================================
-- SAMPLE DATA FOR BATCH MODULE SCHEMA
-- 5 rows per table, foreign keys respected
-- =========================================

-- 1. Company
INSERT INTO company (name, is_deleted, createdAt, updatedAt) VALUES
('FreshFoods Ltd', FALSE, NOW(), NOW()),
('GreenHarvest Inc', FALSE, NOW(), NOW()),
('UrbanEats Co', FALSE, NOW(), NOW()),
('NaturePure Foods', FALSE, NOW(), NOW()),
('HealthyBites', FALSE, NOW(), NOW());

-- 2. User
INSERT INTO "user" (name, email, is_deleted, createdAt, updatedAt) VALUES
('John Doe', 'john@example.com', FALSE, NOW(), NOW()),
('Jane Smith', 'jane@example.com', FALSE, NOW(), NOW()),
('Mike Brown', 'mike@example.com', FALSE, NOW(), NOW()),
('Emily Davis', 'emily@example.com', FALSE, NOW(), NOW()),
('Robert Wilson', 'robert@example.com', FALSE, NOW(), NOW());

-- 3. Location
INSERT INTO location (fk_company_id, location_name, longitude, latitude, description, is_blocked, createdAt, updatedAt) VALUES
(1, 'Central Kitchen', 77.5946, 12.9716, 'Main production hub', FALSE, NOW(), NOW()),
(1, 'Warehouse A', 77.7000, 13.0000, 'Primary storage', FALSE, NOW(), NOW()),
(2, 'Packing Unit', 78.4867, 17.3850, 'Unit for packing goods', FALSE, NOW(), NOW()),
(3, 'Distribution Center', 72.8777, 19.0760, 'For dispatch and delivery', FALSE, NOW(), NOW()),
(4, 'Cold Storage', 80.2707, 13.0827, 'Preserves perishable goods', FALSE, NOW(), NOW());

-- 4. Product
INSERT INTO product (fk_company_id, product_name, description, is_blocked, createdAt, updatedAt) VALUES
(1, 'Organic Bread', 'Whole wheat organic bread', FALSE, NOW(), NOW()),
(1, 'Fresh Salad', 'Mixed greens with dressing', FALSE, NOW(), NOW()),
(2, 'Fruit Juice', 'Freshly squeezed juice', FALSE, NOW(), NOW()),
(3, 'Vegan Burger', 'Plant-based burger patty', FALSE, NOW(), NOW()),
(4, 'Protein Bar', 'High protein snack bar', FALSE, NOW(), NOW());

-- 5. QC Template
INSERT INTO qc_template (name, fk_company_id, is_deleted, fk_created_by, createdAt, updatedAt) VALUES
('Bakery QC', 1, FALSE, 1, NOW(), NOW()),
('Salad QC', 1, FALSE, 2, NOW(), NOW()),
('Juice QC', 2, FALSE, 3, NOW(), NOW()),
('Burger QC', 3, FALSE, 4, NOW(), NOW()),
('Protein QC', 4, FALSE, 5, NOW(), NOW());

-- 6. Quality Check
INSERT INTO quality_check (fk_qc_template_id, field, expected_value, is_deleted, fk_created_by, fk_company_id, createdAt, updatedAt) VALUES
(1, 'Temperature', '25C', FALSE, 1, 1, NOW(), NOW()),
(1, 'Moisture', '5%', FALSE, 1, 1, NOW(), NOW()),
(2, 'Freshness', 'High', FALSE, 2, 1, NOW(), NOW()),
(3, 'Sugar Level', '8%', FALSE, 3, 2, NOW(), NOW()),
(4, 'Patty Weight', '120g', FALSE, 4, 3, NOW(), NOW());

-- 7. Batch
INSERT INTO batch (fk_qc_template_id, status, quantity, selled_quantity, transport_quantity, returned_quantity, expired_quantity, fk_chef_id, shift, fk_location_id, fk_product_id, note, production_date, production_time, expiry_date, batch_number, fk_company_id, qc_verification, is_deleted, fk_created_by, createdAt, updatedAt) VALUES
(1, 'Pending For QC', 100, 0, 0, 0, 0, 1, 'Morning', 1, 1, 'First batch', CURRENT_DATE, '08:00', CURRENT_DATE + INTERVAL '5 day', 'BATCH-001', 1, TRUE, FALSE, 1, NOW(), NOW()),
(2, 'Ready To Transport', 50, 20, 50, 0, 0, 2, 'AfterNoon', 2, 2, 'Salad batch', CURRENT_DATE, '12:00', CURRENT_DATE + INTERVAL '3 day', 'BATCH-002', 1, TRUE, FALSE, 2, NOW(), NOW()),
(3, 'In Transit', 200, 150, 200, 5, 0, 3, 'Night', 3, 3, 'Juice batch', CURRENT_DATE, '21:00', CURRENT_DATE + INTERVAL '7 day', 'BATCH-003', 2, TRUE, FALSE, 3, NOW(), NOW()),
(4, 'Issue Reported', 120, 80, 120, 10, 2, 4, 'Morning', 4, 4, 'Burger batch', CURRENT_DATE, '09:00', CURRENT_DATE + INTERVAL '5 day', 'BATCH-004', 3, TRUE, FALSE, 4, NOW(), NOW()),
(5, 'Completed', 300, 300, 300, 0, 0, 5, 'AfterNoon', 5, 5, 'Protein bar batch', CURRENT_DATE, '14:00', CURRENT_DATE + INTERVAL '12 day', 'BATCH-005', 4, TRUE, FALSE, 5, NOW(), NOW());

-- 8. Chef Check Value
INSERT INTO chef_check_value (fk_batch_id, fk_check_id, fk_chef_id, value, custom_check, is_deleted, createdAt, updatedAt) VALUES
(1, 1, 1, '26C', NULL, FALSE, NOW(), NOW()),
(1, 2, 1, '4%', NULL, FALSE, NOW(), NOW()),
(2, 3, 2, 'High', NULL, FALSE, NOW(), NOW()),
(3, 4, 3, '8%', NULL, FALSE, NOW(), NOW()),
(4, 5, 4, '118g', 'Manual recheck', FALSE, NOW(), NOW());

-- 9. QC Check Value
INSERT INTO qc_check_value (fk_batch_id, fk_check_id, fk_qc_user_id, value, custom_check, custom_chef_check, is_deleted, createdAt, updatedAt) VALUES
(1, 1, 2, '25C', NULL, NULL, FALSE, NOW(), NOW()),
(1, 2, 2, '5%', NULL, NULL, FALSE, NOW(), NOW()),
(2, 3, 3, 'High', NULL, NULL, FALSE, NOW(), NOW()),
(3, 4, 4, '8%', NULL, NULL, FALSE, NOW(), NOW()),
(4, 5, 5, '120g', NULL, 'Chef noted variation', FALSE, NOW(), NOW());

-- 10. Batch History
INSERT INTO batch_history (fk_batch_id, batch_number, sequence_number, quantity, is_issue_reported, is_received, location, created_at, updated_at) VALUES
(1, 'BATCH-001', 1, 100, FALSE, TRUE, 'Central Kitchen', NOW(), NOW()),
(2, 'BATCH-002', 1, 50, FALSE, TRUE, 'Warehouse A', NOW(), NOW()),
(3, 'BATCH-003', 1, 200, TRUE, FALSE, 'Packing Unit', NOW(), NOW()),
(4, 'BATCH-004', 1, 120, TRUE, FALSE, 'Distribution Center', NOW(), NOW()),
(5, 'BATCH-005', 1, 300, FALSE, TRUE, 'Cold Storage', NOW(), NOW());

-- 11. Box
INSERT INTO box (fk_batch_id, sequence_number) VALUES
(1, 1),
(2, 1),
(3, 1),
(4, 1),
(5, 1);

-- 12. Box Event
INSERT INTO box_event (fk_box_id, event_type, description, fk_created_by, fk_company_id, quantity, is_deleted, created_at, updated_at) VALUES
(1, 'created', 'Box created', 1, 1, 20, FALSE, NOW(), NOW()),
(2, 'transported', 'Moved to warehouse', 2, 1, 15, FALSE, NOW(), NOW()),
(3, 'shop_received', 'Received by shop', 3, 2, 50, FALSE, NOW(), NOW()),
(4, 'issue_reported', 'Damage during transport', 4, 3, 10, FALSE, NOW(), NOW()),
(5, 'repaired', 'Fixed damaged goods', 5, 4, 5, FALSE, NOW(), NOW());

-- 13. Batch Issue
INSERT INTO batch_issue (fk_batch_id, title, description, severity, fk_created_by, is_deleted, created_at, updated_at) VALUES
(1, 'Packaging Issue', 'Box seal broken', 'Medium', 1, FALSE, NOW(), NOW()),
(2, 'Delay', 'Late transport', 'Low', 2, FALSE, NOW(), NOW()),
(3, 'Spoiled Goods', 'Juice bottles spoiled', 'High', 3, FALSE, NOW(), NOW()),
(4, 'Damaged Patty', 'Burger patty damaged', 'High', 4, FALSE, NOW(), NOW()),
(5, 'Wrapper Tear', 'Protein bar wrapper tear', 'Low', 5, FALSE, NOW(), NOW());

-- 14. Critical Findings
INSERT INTO critical_findings (issue_type, description, fk_batch_id, action_taken, fk_reported_by, fk_company_id, is_deleted, createdAt, updatedAt) VALUES
('Expired', 'Batch expired before sale', 1, 'Returned', 1, 1, FALSE, NOW(), NOW()),
('Defect With Item', 'Seal defect', 2, 'Not For Sale', 2, 1, FALSE, NOW(), NOW()),
('Other', 'Unknown defect', 3, 'Callback', 3, 2, FALSE, NOW(), NOW()),
('Expired', 'Out of stock', 4, 'Returned', 4, 3, FALSE, NOW(), NOW()),
('Defect With Item', 'Mislabelled', 5, 'Not For Sale', 5, 4, FALSE, NOW(), NOW());
