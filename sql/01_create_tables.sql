-- =============================================================================
-- File: sql/01_create_tables.sql
-- Project: Food Delivery Analysis - Travel, Transport and Food
-- Target RDBMS: Oracle Database 19c / 21c / 23ai (Oracle SQL Developer)
-- Description: Creates a Star Schema (Dimensions + Fact Table) and a Staging
--              table with Primary Keys, Foreign Keys, and Check Constraints.
-- =============================================================================

SET DEFINE OFF;

-- Clean up existing objects safely (idempotent execution)
BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'FACT_ORDERS', 'DIM_RESTAURANTS', 'DIM_CUSTOMERS',
            'DIM_DELIVERY_PARTNERS', 'DIM_DATE',
            'STG_FOOD_DELIVERY', 'DATA_QUALITY_SUMMARY'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- -----------------------------------------------------------------------------
-- 1. Staging Table (Receives cleaned CSV rows before Star Schema load)
-- -----------------------------------------------------------------------------
CREATE TABLE stg_food_delivery (
    order_id                 VARCHAR2(20)   NOT NULL,
    restaurant_id            VARCHAR2(20)   NOT NULL,
    restaurant_name          VARCHAR2(100)  NOT NULL,
    customer_id              VARCHAR2(20)   NOT NULL,
    order_date               DATE           NOT NULL,
    food_category            VARCHAR2(50)   NOT NULL,
    order_amount             NUMBER(10, 2)  NOT NULL,
    delivery_time            NUMBER(5)      NOT NULL,
    restaurant_rating        NUMBER(3, 1),
    delivery_partner         VARCHAR2(60)   NOT NULL,
    delivery_status          VARCHAR2(20)   NOT NULL,
    city                     VARCHAR2(50)   NOT NULL,
    distance_km              NUMBER(6, 2)   NOT NULL,
    estimated_delivery_time  NUMBER(5)      NOT NULL,
    rating_status            VARCHAR2(30)   NOT NULL,
    raw_delivery_time_note   VARCHAR2(120),
    is_delivery_outlier      NUMBER(1)      NOT NULL,
    delay_minutes            NUMBER(5)      NOT NULL,
    is_delayed               NUMBER(1)      NOT NULL
);

-- -----------------------------------------------------------------------------
-- 2. Dimension Table: DIM_RESTAURANTS
-- -----------------------------------------------------------------------------
CREATE TABLE dim_restaurants (
    restaurant_id    VARCHAR2(20)   NOT NULL,
    restaurant_name  VARCHAR2(100)  NOT NULL,
    food_category    VARCHAR2(50)   NOT NULL,
    city             VARCHAR2(50)   NOT NULL,
    CONSTRAINT pk_dim_restaurants PRIMARY KEY (restaurant_id)
);

-- -----------------------------------------------------------------------------
-- 3. Dimension Table: DIM_CUSTOMERS
-- -----------------------------------------------------------------------------
CREATE TABLE dim_customers (
    customer_id      VARCHAR2(20)   NOT NULL,
    primary_city     VARCHAR2(50)   NOT NULL,
    CONSTRAINT pk_dim_customers PRIMARY KEY (customer_id)
);

-- -----------------------------------------------------------------------------
-- 4. Dimension Table: DIM_DELIVERY_PARTNERS
-- -----------------------------------------------------------------------------
CREATE TABLE dim_delivery_partners (
    partner_id       VARCHAR2(20)   NOT NULL,
    partner_name     VARCHAR2(60)   NOT NULL,
    CONSTRAINT pk_dim_delivery_partners PRIMARY KEY (partner_id),
    CONSTRAINT uq_partner_name UNIQUE (partner_name)
);

-- -----------------------------------------------------------------------------
-- 5. Dimension Table: DIM_DATE
-- -----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key         NUMBER(8)      NOT NULL,
    full_date        DATE           NOT NULL,
    year_num         NUMBER(4)      NOT NULL,
    quarter_num      NUMBER(1)      NOT NULL,
    month_num        NUMBER(2)      NOT NULL,
    month_name       VARCHAR2(15)   NOT NULL,
    year_month       VARCHAR2(7)    NOT NULL,
    day_of_month     NUMBER(2)      NOT NULL,
    day_name         VARCHAR2(15)   NOT NULL,
    is_weekend       NUMBER(1)      NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT uq_dim_date_full UNIQUE (full_date),
    CONSTRAINT ck_dim_date_weekend CHECK (is_weekend IN (0, 1))
);

-- -----------------------------------------------------------------------------
-- 6. Fact Table: FACT_ORDERS
-- -----------------------------------------------------------------------------
CREATE TABLE fact_orders (
    order_id                 VARCHAR2(20)   NOT NULL,
    restaurant_id            VARCHAR2(20)   NOT NULL,
    customer_id              VARCHAR2(20)   NOT NULL,
    partner_id               VARCHAR2(20)   NOT NULL,
    date_key                 NUMBER(8)      NOT NULL,
    order_date               DATE           NOT NULL,
    order_amount             NUMBER(10, 2)  NOT NULL,
    delivery_time            NUMBER(5)      NOT NULL,
    estimated_delivery_time  NUMBER(5)      NOT NULL,
    delay_minutes            NUMBER(5)      NOT NULL,
    restaurant_rating        NUMBER(3, 1),
    delivery_status          VARCHAR2(20)   NOT NULL,
    distance_km              NUMBER(6, 2)   NOT NULL,
    is_delayed               NUMBER(1)      NOT NULL,
    is_delivery_outlier      NUMBER(1)      NOT NULL,
    rating_status            VARCHAR2(30)   NOT NULL,
    raw_delivery_time_note   VARCHAR2(120),
    CONSTRAINT pk_fact_orders PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_restaurant FOREIGN KEY (restaurant_id)
        REFERENCES dim_restaurants (restaurant_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id)
        REFERENCES dim_customers (customer_id),
    CONSTRAINT fk_orders_partner FOREIGN KEY (partner_id)
        REFERENCES dim_delivery_partners (partner_id),
    CONSTRAINT fk_orders_date FOREIGN KEY (date_key)
        REFERENCES dim_date (date_key),
    CONSTRAINT ck_orders_amount CHECK (order_amount > 0),
    CONSTRAINT ck_orders_delivery_time CHECK (delivery_time > 0),
    CONSTRAINT ck_orders_est_time CHECK (estimated_delivery_time > 0),
    CONSTRAINT ck_orders_distance CHECK (distance_km > 0),
    CONSTRAINT ck_orders_rating CHECK (
        restaurant_rating IS NULL OR (restaurant_rating >= 1.0 AND restaurant_rating <= 5.0)
    ),
    CONSTRAINT ck_orders_status CHECK (delivery_status IN ('On Time', 'Delayed')),
    CONSTRAINT ck_orders_delayed CHECK (is_delayed IN (0, 1)),
    CONSTRAINT ck_orders_outlier CHECK (is_delivery_outlier IN (0, 1))
);

-- Indexes to optimize analytical joins and Power BI DirectQuery / Import refreshes
CREATE INDEX idx_fact_orders_rest ON fact_orders (restaurant_id);
CREATE INDEX idx_fact_orders_date ON fact_orders (date_key);
CREATE INDEX idx_fact_orders_partner ON fact_orders (partner_id);
CREATE INDEX idx_fact_orders_status ON fact_orders (delivery_status);

-- -----------------------------------------------------------------------------
-- 7. Audit Table: DATA_QUALITY_SUMMARY (for Power BI Page 4)
-- -----------------------------------------------------------------------------
CREATE TABLE data_quality_summary (
    metric_name   VARCHAR2(100)  NOT NULL,
    stage         VARCHAR2(40)   NOT NULL,
    metric_value  NUMBER(10)     NOT NULL,
    notes         VARCHAR2(255)
);

COMMIT;
