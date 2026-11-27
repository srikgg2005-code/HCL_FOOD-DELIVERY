-- =============================================================================
-- File: sql/04_create_views.sql
-- Project: Food Delivery Analysis - Travel, Transport and Food
-- Target RDBMS: Oracle Database (Oracle SQL Developer)
-- Description: Creates Power BI-ready analytical views on top of the Star Schema.
-- =============================================================================

-- 1. Denormalized Order Analytics View (useful for ad-hoc Power BI checks)
CREATE OR REPLACE VIEW vw_pbi_orders_enriched AS
SELECT
    f.order_id,
    f.order_date,
    d.year_num,
    d.quarter_num,
    d.month_num,
    d.month_name,
    d.year_month,
    d.day_name,
    d.is_weekend,
    r.restaurant_id,
    r.restaurant_name,
    r.food_category,
    r.city,
    f.customer_id,
    p.partner_id,
    p.partner_name AS delivery_partner,
    f.order_amount,
    f.distance_km,
    f.estimated_delivery_time,
    f.delivery_time,
    f.delay_minutes,
    f.delivery_status,
    f.is_delayed,
    f.is_delivery_outlier,
    f.restaurant_rating,
    f.rating_status,
    f.raw_delivery_time_note
FROM fact_orders f
JOIN dim_restaurants r ON f.restaurant_id = r.restaurant_id
JOIN dim_delivery_partners p ON f.partner_id = p.partner_id
JOIN dim_date d ON f.date_key = d.date_key;

-- 2. Restaurant Performance & Ranking View
CREATE OR REPLACE VIEW vw_pbi_restaurant_performance AS
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.food_category,
    COUNT(f.order_id) AS total_orders,
    ROUND(SUM(f.order_amount), 2) AS total_revenue,
    ROUND(AVG(f.order_amount), 2) AS avg_order_amount,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time,
    ROUND(AVG(f.estimated_delivery_time), 2) AS avg_estimated_time,
    ROUND(AVG(f.delay_minutes), 2) AS avg_delay_minutes,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    COUNT(f.restaurant_rating) AS rated_orders,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating,
    RANK() OVER (
        ORDER BY
            ROUND(AVG(f.restaurant_rating), 2) DESC,
            COUNT(f.order_id) DESC,
            ROUND(AVG(f.delivery_time), 2) ASC
    ) AS restaurant_rank
FROM dim_restaurants r
JOIN fact_orders f ON r.restaurant_id = f.restaurant_id
GROUP BY
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.food_category;

-- 3. City & Delivery Partner Performance View
CREATE OR REPLACE VIEW vw_pbi_city_partner_performance AS
SELECT
    r.city,
    p.partner_name AS delivery_partner,
    COUNT(f.order_id) AS total_orders,
    ROUND(AVG(f.distance_km), 2) AS avg_distance_km,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time,
    ROUND(AVG(f.delay_minutes), 2) AS avg_delay_minutes,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating
FROM fact_orders f
JOIN dim_restaurants r ON f.restaurant_id = r.restaurant_id
JOIN dim_delivery_partners p ON f.partner_id = p.partner_id
GROUP BY r.city, p.partner_name;

-- 4. Monthly Trend View
CREATE OR REPLACE VIEW vw_pbi_monthly_trends AS
SELECT
    d.year_num,
    d.month_num,
    d.year_month,
    d.month_name,
    COUNT(f.order_id) AS total_orders,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    ROUND(SUM(f.order_amount), 2) AS total_revenue,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating
FROM fact_orders f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year_num, d.month_num, d.year_month, d.month_name;

-- 5. Data Quality Audit View
CREATE OR REPLACE VIEW vw_pbi_data_quality AS
SELECT
    metric_name,
    stage,
    metric_value,
    notes
FROM data_quality_summary;
