-- Task 3 + 4: Star schema for MySQL 8
CREATE DATABASE IF NOT EXISTS Retail_Sales_DWH CHARACTER SET utf8mb4;
USE Retail_Sales_DWH;

DROP TABLE IF EXISTS Fact_Sales;
DROP TABLE IF EXISTS Dim_Customer;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Store;
DROP TABLE IF EXISTS Dim_Date;

CREATE TABLE Dim_Customer (
    customer_key      INT          NOT NULL AUTO_INCREMENT,
    customer_id       VARCHAR(10)  NOT NULL,            -- business (natural) key
    customer_name     VARCHAR(100) NOT NULL,
    email             VARCHAR(150) NULL,
    city              VARCHAR(60)  NOT NULL,
    state             VARCHAR(60)  NOT NULL,
    registration_date DATE         NULL,
    effective_date    DATE         NOT NULL,            -- SCD Type 2 columns
    end_date          DATE         NOT NULL DEFAULT '9999-12-31',
    is_current        TINYINT(1)   NOT NULL DEFAULT 1,
    PRIMARY KEY (customer_key),
    KEY idx_customer_bk (customer_id, is_current)
) ENGINE=InnoDB;

CREATE TABLE Dim_Product (
    product_key   INT           NOT NULL AUTO_INCREMENT,
    product_id    VARCHAR(10)   NOT NULL,
    product_name  VARCHAR(100)  NOT NULL,
    category      VARCHAR(60)   NOT NULL,
    list_price    DECIMAL(12,2) NOT NULL,
    supplier_name VARCHAR(100)  NOT NULL,
    PRIMARY KEY (product_key),
    UNIQUE KEY uq_product_id (product_id)
) ENGINE=InnoDB;

CREATE TABLE Dim_Store (
    store_key     INT          NOT NULL AUTO_INCREMENT,
    store_id      VARCHAR(10)  NOT NULL,
    store_name    VARCHAR(100) NOT NULL,
    city          VARCHAR(60)  NOT NULL,
    state         VARCHAR(60)  NOT NULL,
    store_manager VARCHAR(100) NULL,
    PRIMARY KEY (store_key),
    UNIQUE KEY uq_store_id (store_id)
) ENGINE=InnoDB;

CREATE TABLE Dim_Date (
    date_key     INT         NOT NULL,                  -- yyyymmdd
    full_date    DATE        NOT NULL,
    day_of_month TINYINT     NOT NULL,
    day_name     VARCHAR(10) NOT NULL,
    week_of_year TINYINT     NOT NULL,
    month_num    TINYINT     NOT NULL,
    month_name   VARCHAR(10) NOT NULL,
    yyyy_mm   CHAR(7)     NOT NULL,                  -- yyyy-mm
    quarter_num  TINYINT     NOT NULL,
    year_num     SMALLINT    NOT NULL,
    is_weekend   TINYINT(1)  NOT NULL,
    PRIMARY KEY (date_key),
    UNIQUE KEY uq_full_date (full_date)
) ENGINE=InnoDB;

-- Grain: ONE ROW PER PRODUCT LINE WITHIN A SALES TRANSACTION
CREATE TABLE Fact_Sales (
    sales_key      BIGINT        NOT NULL AUTO_INCREMENT,
    transaction_id VARCHAR(15)   NOT NULL,              -- degenerate dimension
    line_number    SMALLINT      NOT NULL,
    customer_key   INT           NOT NULL,
    product_key    INT           NOT NULL,
    store_key      INT           NOT NULL,
    date_key       INT           NOT NULL,
    payment_mode   VARCHAR(20)   NOT NULL,
    quantity       INT           NOT NULL,
    unit_price     DECIMAL(12,2) NOT NULL,              -- price AT TIME OF SALE
    gross_amount   DECIMAL(14,2) NOT NULL,
    discount       DECIMAL(12,2) NOT NULL,
    net_sales      DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (sales_key),
    UNIQUE KEY uq_txn_line (transaction_id, line_number),   -- makes reloads idempotent
    CONSTRAINT fk_fs_customer FOREIGN KEY (customer_key) REFERENCES Dim_Customer(customer_key),
    CONSTRAINT fk_fs_product  FOREIGN KEY (product_key)  REFERENCES Dim_Product(product_key),
    CONSTRAINT fk_fs_store    FOREIGN KEY (store_key)    REFERENCES Dim_Store(store_key),
    CONSTRAINT fk_fs_date     FOREIGN KEY (date_key)     REFERENCES Dim_Date(date_key),
    CONSTRAINT chk_qty  CHECK (quantity > 0),
    CONSTRAINT chk_disc CHECK (discount >= 0),
    KEY idx_fs_date (date_key), KEY idx_fs_product (product_key), KEY idx_fs_store (store_key), KEY idx_fs_customer (customer_key)
) ENGINE=InnoDB;
