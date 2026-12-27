
-- ==========================================
-- LOGISTICS MANAGEMENT & ANALYTICS SYSTEM
-- Complete MySQL Database
-- ==========================================

CREATE DATABASE IF NOT EXISTS logistics_db;
USE logistics_db;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS expenses;
DROP TABLE IF EXISTS maintenance;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS tracking;
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS drivers;
DROP TABLE IF EXISTS warehouses;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS customers;

SET FOREIGN_KEY_CHECKS = 1;

-- ==========================================
-- 1. CUSTOMERS
-- ==========================================

CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    city VARCHAR(50),
    state VARCHAR(50),
    customer_type VARCHAR(30),
    registration_date DATE
);

INSERT INTO customers
(customer_name,email,phone,city,state,customer_type,registration_date)
VALUES
('Rahul Sharma','rahul@gmail.com','9876543210','Ahmedabad','Gujarat','Individual','2025-01-10'),
('Priya Patel','priya@gmail.com','9823456789','Surat','Gujarat','Business','2025-01-15'),
('Amit Singh','amit@gmail.com','9712345678','Vadodara','Gujarat','Individual','2025-02-05'),
('Neha Shah','neha@gmail.com','9901234567','Rajkot','Gujarat','Business','2025-02-12'),
('Vikas Kumar','vikas@gmail.com','9098765432','Mumbai','Maharashtra','Individual','2025-03-01'),
('Karan Mehta','karan@gmail.com','9876501234','Delhi','Delhi','Business','2025-03-10'),
('Sneha Joshi','sneha@gmail.com','9876123450','Pune','Maharashtra','Individual','2025-04-02'),
('Rohit Verma','rohit@gmail.com','9876541230','Jaipur','Rajasthan','Business','2025-04-15'),
('Anjali Desai','anjali@gmail.com','9876512340','Indore','Madhya Pradesh','Individual','2025-05-01'),
('Manish Gupta','manish@gmail.com','9876598760','Bangalore','Karnataka','Business','2025-05-12'),
('Pooja Shah','pooja@gmail.com','9876509876','Ahmedabad','Gujarat','Individual','2025-06-01'),
('Deepak Yadav','deepak@gmail.com','9876547890','Hyderabad','Telangana','Business','2025-06-15');

-- ==========================================
-- 2. EMPLOYEES
-- ==========================================

CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    department VARCHAR(50),
    designation VARCHAR(50),
    salary DECIMAL(10,2),
    joining_date DATE
);

INSERT INTO employees
(employee_name,email,phone,department,designation,salary,joining_date)
VALUES
('Jay Patel','jay@logistics.com','9876500001','Management','Manager',45000,'2024-01-10'),
('Aarav Shah','aarav@logistics.com','9876500002','Operations','Operations Executive',28000,'2024-03-15'),
('Meera Joshi','meera@logistics.com','9876500003','Finance','Accountant',32000,'2024-04-20'),
('Ravi Kumar','ravi@logistics.com','9876500004','Customer Support','Support Executive',24000,'2024-06-01'),
('Nisha Patel','nisha@logistics.com','9876500005','Analytics','Data Analyst',35000,'2025-01-05');

-- ==========================================
-- 3. DRIVERS
-- ==========================================

CREATE TABLE drivers (
    driver_id INT AUTO_INCREMENT PRIMARY KEY,
    driver_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    license_number VARCHAR(30) UNIQUE,
    experience_years INT,
    city VARCHAR(50),
    driver_status VARCHAR(30)
);

INSERT INTO drivers
(driver_name,phone,license_number,experience_years,city,driver_status)
VALUES
('Ramesh Patel','9876501111','GJ01DL1001',8,'Ahmedabad','Available'),
('Suresh Kumar','9876501112','GJ01DL1002',6,'Surat','On Delivery'),
('Mahesh Shah','9876501113','GJ01DL1003',10,'Vadodara','Available'),
('Dinesh Patel','9876501114','GJ01DL1004',5,'Rajkot','On Delivery'),
('Ravi Singh','9876501115','GJ01DL1005',7,'Mumbai','Available'),
('Amit Yadav','9876501116','GJ01DL1006',4,'Delhi','Available'),
('Kishan Desai','9876501117','GJ01DL1007',9,'Pune','On Delivery');

-- ==========================================
-- 4. VEHICLES
-- ==========================================

CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_number VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type VARCHAR(50),
    capacity_kg DECIMAL(10,2),
    fuel_type VARCHAR(30),
    fuel_efficiency DECIMAL(5,2),
    vehicle_status VARCHAR(30),
    purchase_date DATE
);

INSERT INTO vehicles
(vehicle_number,vehicle_type,capacity_kg,fuel_type,fuel_efficiency,vehicle_status,purchase_date)
VALUES
('GJ01AB1234','Truck',10000,'Diesel',5.50,'Active','2023-01-10'),
('GJ01CD5678','Truck',8000,'Diesel',6.00,'Active','2023-05-15'),
('GJ01EF9012','Van',2000,'Diesel',12.00,'Active','2024-01-20'),
('GJ01GH3456','Mini Truck',4000,'CNG',9.00,'Active','2024-03-12'),
('GJ01IJ7890','Van',1500,'Petrol',14.00,'Maintenance','2023-08-05'),
('MH01KL1234','Truck',12000,'Diesel',5.00,'Active','2022-11-20'),
('DL01MN5678','Mini Truck',3500,'CNG',8.50,'Active','2024-06-10');

-- ==========================================
-- 5. WAREHOUSES
-- ==========================================

CREATE TABLE warehouses (
    warehouse_id INT AUTO_INCREMENT PRIMARY KEY,
    warehouse_name VARCHAR(100),
    city VARCHAR(50),
    state VARCHAR(50),
    capacity_sqft INT,
    manager_name VARCHAR(100),
    warehouse_status VARCHAR(30)
);

INSERT INTO warehouses
(warehouse_name,city,state,capacity_sqft,manager_name,warehouse_status)
VALUES
('Ahmedabad Central Hub','Ahmedabad','Gujarat',25000,'Jay Patel','Active'),
('Surat Distribution Center','Surat','Gujarat',18000,'Aarav Shah','Active'),
('Mumbai Logistics Hub','Mumbai','Maharashtra',30000,'Ravi Kumar','Active'),
('Delhi Warehouse','Delhi','Delhi',35000,'Amit Yadav','Active'),
('Pune Storage Center','Pune','Maharashtra',20000,'Meera Joshi','Active'),
('Jaipur Warehouse','Jaipur','Rajasthan',15000,'Karan Mehta','Active'),
('Bangalore Distribution Hub','Bangalore','Karnataka',28000,'Nisha Patel','Active');

-- ==========================================
-- 6. SHIPMENTS
-- ==========================================

CREATE TABLE shipments (
    shipment_id INT AUTO_INCREMENT PRIMARY KEY,
    tracking_number VARCHAR(30) UNIQUE NOT NULL,
    customer_id INT NOT NULL,
    origin_warehouse INT,
    destination_warehouse INT,
    driver_id INT,
    vehicle_id INT,
    shipment_date DATE,
    expected_delivery DATE,
    actual_delivery DATE,
    shipment_weight DECIMAL(10,2),
    shipping_cost DECIMAL(10,2),
    shipment_status VARCHAR(30),
    priority VARCHAR(20),

    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (origin_warehouse) REFERENCES warehouses(warehouse_id),
    FOREIGN KEY (destination_warehouse) REFERENCES warehouses(warehouse_id),
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);

INSERT INTO shipments
(tracking_number,customer_id,origin_warehouse,destination_warehouse,
driver_id,vehicle_id,shipment_date,expected_delivery,actual_delivery,
shipment_weight,shipping_cost,shipment_status,priority)
VALUES
('SHP0001',1,1,3,1,1,'2026-01-02','2026-01-05','2026-01-05',120.50,2500,'Delivered','High'),
('SHP0002',2,2,4,2,2,'2026-01-04','2026-01-08','2026-01-09',80.00,1800,'Delivered','Medium'),
('SHP0003',3,1,2,3,3,'2026-01-08','2026-01-09','2026-01-09',25.00,450,'Delivered','Low'),
('SHP0004',4,3,5,4,4,'2026-01-12','2026-01-15',NULL,300.00,3200,'In Transit','High'),
('SHP0005',5,4,1,5,6,'2026-02-01','2026-02-05','2026-02-07',500.00,5500,'Delivered','Medium'),
('SHP0006',6,1,4,6,1,'2026-02-05','2026-02-09',NULL,200.00,2800,'Pending','High'),
('SHP0007',7,5,3,7,2,'2026-02-10','2026-02-13','2026-02-12',150.00,2200,'Delivered','Low'),
('SHP0008',8,6,1,1,3,'2026-03-01','2026-03-04',NULL,40.00,900,'Delayed','Medium'),
('SHP0009',9,1,7,3,4,'2026-03-05','2026-03-10','2026-03-09',350.00,4200,'Delivered','High'),
('SHP0010',10,7,5,5,6,'2026-03-12','2026-03-16',NULL,90.00,1500,'In Transit','Medium'),
('SHP0011',11,2,1,2,3,'2026-04-02','2026-04-04','2026-04-04',15.00,350,'Delivered','Low'),
('SHP0012',12,4,7,6,7,'2026-04-08','2026-04-13',NULL,600.00,6500,'Pending','High'),
('SHP0013',1,1,5,3,4,'2026-04-15','2026-04-19','2026-04-21',220.00,2900,'Delivered','Medium'),
('SHP0014',2,3,6,4,1,'2026-05-01','2026-05-05',NULL,75.00,1300,'Cancelled','Low'),
('SHP0015',3,5,2,7,2,'2026-05-10','2026-05-13','2026-05-13',180.00,2400,'Delivered','High'),
('SHP0016',4,1,3,1,1,'2026-06-01','2026-06-05','2026-06-04',90.00,1700,'Delivered','Medium'),
('SHP0017',5,2,4,2,2,'2026-06-05','2026-06-09',NULL,450.00,4900,'In Transit','High'),
('SHP0018',6,7,1,5,6,'2026-06-10','2026-06-15',NULL,55.00,1100,'Pending','Low'),
('SHP0019',7,3,5,7,4,'2026-07-01','2026-07-04','2026-07-06',130.00,2100,'Delivered','Medium'),
('SHP0020',8,4,6,6,7,'2026-07-05','2026-07-10',NULL,700.00,7200,'In Transit','High');

-- ==========================================
-- 7. TRACKING HISTORY
-- ==========================================

CREATE TABLE tracking (
    tracking_id INT AUTO_INCREMENT PRIMARY KEY,
    shipment_id INT NOT NULL,
    tracking_date DATETIME,
    current_location VARCHAR(100),
    shipment_status VARCHAR(30),
    remarks VARCHAR(255),

    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
);

INSERT INTO tracking
(shipment_id,tracking_date,current_location,shipment_status,remarks)
VALUES
(1,'2026-01-02 09:00:00','Ahmedabad','Booked','Shipment registered'),
(1,'2026-01-03 10:00:00','Surat','In Transit','Shipment dispatched'),
(1,'2026-01-05 15:00:00','Mumbai','Delivered','Successfully delivered'),
(2,'2026-01-04 10:00:00','Surat','Booked','Order received'),
(2,'2026-01-06 12:00:00','Jaipur','In Transit','Shipment moving'),
(2,'2026-01-09 16:00:00','Delhi','Delivered','Delivered to customer'),
(3,'2026-01-08 11:00:00','Ahmedabad','Booked','Shipment registered'),
(3,'2026-01-09 14:00:00','Surat','Delivered','Delivered successfully'),
(4,'2026-01-12 09:00:00','Mumbai','Booked','Shipment registered'),
(4,'2026-01-13 12:00:00','Pune','In Transit','Reached transit hub'),
(5,'2026-02-01 08:00:00','Delhi','Booked','Shipment registered'),
(5,'2026-02-07 16:00:00','Ahmedabad','Delivered','Delivery completed'),
(6,'2026-02-05 09:00:00','Ahmedabad','Booked','Shipment registered'),
(7,'2026-02-10 10:00:00','Pune','Booked','Shipment registered'),
(7,'2026-02-12 15:00:00','Mumbai','Delivered','Delivered early'),
(8,'2026-03-01 08:00:00','Jaipur','Booked','Shipment registered'),
(8,'2026-03-05 10:00:00','Ahmedabad','Delayed','Weather-related delay'),
(9,'2026-03-05 09:00:00','Ahmedabad','Booked','Shipment registered'),
(9,'2026-03-09 14:00:00','Bangalore','Delivered','Delivered successfully'),
(10,'2026-03-12 11:00:00','Bangalore','Booked','Shipment registered'),
(10,'2026-03-14 10:00:00','Pune','In Transit','Reached transit hub'),
(11,'2026-04-02 10:00:00','Surat','Booked','Shipment registered'),
(11,'2026-04-04 12:00:00','Ahmedabad','Delivered','Delivered successfully'),
(12,'2026-04-08 09:00:00','Delhi','Booked','Shipment registered'),
(13,'2026-04-15 10:00:00','Ahmedabad','Booked','Shipment registered'),
(13,'2026-04-21 16:00:00','Pune','Delivered','Delivered late'),
(14,'2026-05-01 09:00:00','Mumbai','Booked','Shipment registered'),
(14,'2026-05-02 10:00:00','Mumbai','Cancelled','Customer cancelled order'),
(15,'2026-05-10 09:00:00','Pune','Booked','Shipment registered'),
(15,'2026-05-13 14:00:00','Surat','Delivered','Delivered successfully'),
(16,'2026-06-01 09:00:00','Ahmedabad','Booked','Shipment registered'),
(16,'2026-06-04 14:00:00','Mumbai','Delivered','Delivered successfully'),
(17,'2026-06-05 09:00:00','Surat','Booked','Shipment registered'),
(17,'2026-06-07 11:00:00','Delhi','In Transit','Shipment moving'),
(18,'2026-06-10 09:00:00','Bangalore','Booked','Shipment registered'),
(19,'2026-07-01 09:00:00','Mumbai','Booked','Shipment registered'),
(19,'2026-07-06 15:00:00','Pune','Delivered','Delivered late'),
(20,'2026-07-05 09:00:00','Delhi','Booked','Shipment registered'),
(20,'2026-07-08 12:00:00','Jaipur','In Transit','Shipment moving');

-- ==========================================
-- 8. PAYMENTS
-- ==========================================

CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    shipment_id INT NOT NULL,
    payment_date DATE,
    payment_method VARCHAR(30),
    payment_amount DECIMAL(10,2),
    payment_status VARCHAR(30),
    transaction_reference VARCHAR(50) UNIQUE,

    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
);

INSERT INTO payments
(shipment_id,payment_date,payment_method,payment_amount,payment_status,transaction_reference)
VALUES
(1,'2026-01-02','UPI',2500,'Paid','TXN10001'),
(2,'2026-01-04','Card',1800,'Paid','TXN10002'),
(3,'2026-01-08','Cash',450,'Paid','TXN10003'),
(4,'2026-01-12','UPI',3200,'Paid','TXN10004'),
(5,'2026-02-01','Bank Transfer',5500,'Paid','TXN10005'),
(6,'2026-02-05','UPI',2800,'Pending','TXN10006'),
(7,'2026-02-10','Card',2200,'Paid','TXN10007'),
(8,'2026-03-01','Cash',900,'Pending','TXN10008'),
(9,'2026-03-05','UPI',4200,'Paid','TXN10009'),
(10,'2026-03-12','Card',1500,'Paid','TXN10010'),
(11,'2026-04-02','UPI',350,'Paid','TXN10011'),
(12,'2026-04-08','Bank Transfer',6500,'Pending','TXN10012'),
(13,'2026-04-15','Card',2900,'Paid','TXN10013'),
(14,'2026-05-01','UPI',1300,'Refunded','TXN10014'),
(15,'2026-05-10','Cash',2400,'Paid','TXN10015'),
(16,'2026-06-01','UPI',1700,'Paid','TXN10016'),
(17,'2026-06-05','Card',4900,'Pending','TXN10017'),
(18,'2026-06-10','Bank Transfer',1100,'Pending','TXN10018'),
(19,'2026-07-01','UPI',2100,'Paid','TXN10019'),
(20,'2026-07-05','Card',7200,'Pending','TXN10020');

-- ==========================================
-- 9. VEHICLE MAINTENANCE
-- ==========================================

CREATE TABLE maintenance (
    maintenance_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    maintenance_date DATE,
    maintenance_type VARCHAR(100),
    maintenance_cost DECIMAL(10,2),
    service_center VARCHAR(100),
    maintenance_status VARCHAR(30),

    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);

INSERT INTO maintenance
(vehicle_id,maintenance_date,maintenance_type,maintenance_cost,service_center,maintenance_status)
VALUES
(1,'2026-01-10','Oil Change',4500,'Ahmedabad Auto Care','Completed'),
(2,'2026-02-15','Brake Service',8500,'Surat Truck Service','Completed'),
(3,'2026-03-05','Tyre Replacement',12000,'City Vehicle Care','Completed'),
(5,'2026-04-10','Engine Repair',18000,'Ahmedabad Auto Care','In Progress'),
(6,'2026-05-12','General Service',6500,'Mumbai Truck Center','Completed'),
(7,'2026-06-18','Battery Replacement',5500,'Pune Auto Service','Completed');

-- ==========================================
-- 10. OPERATIONAL EXPENSES
-- ==========================================

CREATE TABLE expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT,
    expense_date DATE,
    expense_category VARCHAR(50),
    expense_amount DECIMAL(10,2),
    description VARCHAR(255),

    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);

INSERT INTO expenses
(vehicle_id,expense_date,expense_category,expense_amount,description)
VALUES
(1,'2026-01-05','Fuel',8500,'Monthly fuel expense'),
(2,'2026-01-10','Toll',2200,'Highway toll charges'),
(3,'2026-02-05','Fuel',3500,'Local delivery fuel'),
(4,'2026-02-12','Repair',4500,'Vehicle repair'),
(6,'2026-03-10','Fuel',12000,'Long distance fuel'),
(7,'2026-03-15','Toll',1800,'Route toll charges'),
(1,'2026-04-10','Fuel',9000,'Monthly fuel expense'),
(2,'2026-05-05','Driver Allowance',3000,'Driver travel allowance'),
(3,'2026-06-10','Fuel',4200,'Delivery fuel'),
(6,'2026-07-05','Toll',2800,'Highway toll charges');

-- ==========================================
-- 11. AUTHENTICATION USERS & PASSWORD RESET OTPS
-- ==========================================

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS password_reset_otps (
    otp_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    email VARCHAR(120) NOT NULL,
    otp_hash VARCHAR(255) NOT NULL,
    expires_at DATETIME NOT NULL,
    attempts INT NOT NULL DEFAULT 0,
    is_used TINYINT(1) NOT NULL DEFAULT 0,
    is_verified TINYINT(1) NOT NULL DEFAULT 0,
    verified_at DATETIME NULL,
    reset_token_hash VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ==========================================
-- DATABASE CREATION COMPLETED
-- ==========================================

SELECT 'LOGISTICS DATABASE CREATED SUCCESSFULLY' AS Message;

SHOW TABLES;
