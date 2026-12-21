-- TEST ONLY: simplified SQLite copy of 01_create_schema.sql (used when DB_URL=sqlite:///...)
DROP TABLE IF EXISTS Fact_Sales;
DROP TABLE IF EXISTS Dim_Customer;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Store;
DROP TABLE IF EXISTS Dim_Date;
CREATE TABLE Dim_Customer (customer_key INTEGER PRIMARY KEY AUTOINCREMENT, customer_id TEXT NOT NULL, customer_name TEXT NOT NULL, email TEXT, city TEXT NOT NULL, state TEXT NOT NULL, registration_date DATE, effective_date DATE NOT NULL, end_date DATE NOT NULL DEFAULT '9999-12-31', is_current INTEGER NOT NULL DEFAULT 1);
CREATE TABLE Dim_Product (product_key INTEGER PRIMARY KEY AUTOINCREMENT, product_id TEXT NOT NULL UNIQUE, product_name TEXT NOT NULL, category TEXT NOT NULL, list_price NUMERIC NOT NULL, supplier_name TEXT NOT NULL);
CREATE TABLE Dim_Store (store_key INTEGER PRIMARY KEY AUTOINCREMENT, store_id TEXT NOT NULL UNIQUE, store_name TEXT NOT NULL, city TEXT NOT NULL, state TEXT NOT NULL, store_manager TEXT);
CREATE TABLE Dim_Date (date_key INTEGER PRIMARY KEY, full_date DATE NOT NULL UNIQUE, day_of_month INTEGER NOT NULL, day_name TEXT NOT NULL, week_of_year INTEGER NOT NULL, month_num INTEGER NOT NULL, month_name TEXT NOT NULL, yyyy_mm TEXT NOT NULL, quarter_num INTEGER NOT NULL, year_num INTEGER NOT NULL, is_weekend INTEGER NOT NULL);
CREATE TABLE Fact_Sales (sales_key INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT NOT NULL, line_number INTEGER NOT NULL, customer_key INTEGER NOT NULL REFERENCES Dim_Customer(customer_key), product_key INTEGER NOT NULL REFERENCES Dim_Product(product_key), store_key INTEGER NOT NULL REFERENCES Dim_Store(store_key), date_key INTEGER NOT NULL REFERENCES Dim_Date(date_key), payment_mode TEXT NOT NULL, quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price NUMERIC NOT NULL, gross_amount NUMERIC NOT NULL, discount NUMERIC NOT NULL CHECK (discount >= 0), net_sales NUMERIC NOT NULL, UNIQUE (transaction_id, line_number))
