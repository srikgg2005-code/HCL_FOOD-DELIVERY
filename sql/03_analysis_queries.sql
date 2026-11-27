-- =============================================================================
-- File: sql/03_analysis_queries.sql
-- Project: Food Delivery Analysis - Travel, Transport and Food
-- Target RDBMS: Oracle Database (Oracle SQL Developer)
-- Description: Analytical SQL queries covering all 12 required business and
--              data-quality questions using JOIN, GROUP BY, HAVING, Subqueries,
--              and Analytical Window Functions.
-- =============================================================================

-- 1. Total number of orders
SELECT
    COUNT(*) AS total_orders
FROM fact_orders;

-- 2. Total revenue
SELECT
    ROUND(SUM(order_amount), 2) AS total_revenue,
    ROUND(AVG(order_amount), 2) AS avg_order_value
FROM fact_orders;

-- 3. Average delivery time (and delay statistics)
SELECT
    ROUND(AVG(delivery_time), 2) AS avg_delivery_time_min,
    ROUND(AVG(estimated_delivery_time), 2) AS avg_estimated_time_min,
    ROUND(AVG(delay_minutes), 2) AS avg_delay_min,
    SUM(is_delayed) AS total_delayed_orders,
    ROUND(SUM(is_delayed) * 100.0 / COUNT(*), 2) AS delay_rate_pct
FROM fact_orders;

-- 4. Average rating per restaurant
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.food_category,
    COUNT(f.order_id) AS total_orders,
    COUNT(f.restaurant_rating) AS rated_orders,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_restaurant_rating
FROM dim_restaurants r
JOIN fact_orders f
    ON r.restaurant_id = f.restaurant_id
GROUP BY
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.food_category
ORDER BY
    avg_restaurant_rating DESC NULLS LAST;

-- 5. Average delivery time per restaurant
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    COUNT(f.order_id) AS total_orders,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time_min,
    ROUND(AVG(f.estimated_delivery_time), 2) AS avg_estimated_time_min,
    ROUND(AVG(f.delay_minutes), 2) AS avg_delay_min
FROM dim_restaurants r
JOIN fact_orders f
    ON r.restaurant_id = f.restaurant_id
GROUP BY
    r.restaurant_id,
    r.restaurant_name,
    r.city
ORDER BY
    avg_delivery_time_min ASC;

-- 6. Top 10 restaurants by rating and order count (using RANK() analytical function)
SELECT *
FROM (
    SELECT
        r.restaurant_id,
        r.restaurant_name,
        r.city,
        r.food_category,
        COUNT(f.order_id) AS total_orders,
        ROUND(AVG(f.restaurant_rating), 2) AS avg_rating,
        ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time_min,
        ROUND(SUM(f.order_amount), 2) AS total_revenue,
        RANK() OVER (
            ORDER BY
                ROUND(AVG(f.restaurant_rating), 2) DESC,
                COUNT(f.order_id) DESC,
                ROUND(AVG(f.delivery_time), 2) ASC
        ) AS performance_rank
    FROM dim_restaurants r
    JOIN fact_orders f
        ON r.restaurant_id = f.restaurant_id
    GROUP BY
        r.restaurant_id,
        r.restaurant_name,
        r.city,
        r.food_category
    HAVING COUNT(f.order_id) >= 20
)
WHERE performance_rank <= 10
ORDER BY performance_rank;

-- 7. Restaurants with the highest delivery delays
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    COUNT(f.order_id) AS total_orders,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    ROUND(AVG(f.delay_minutes), 2) AS avg_delay_min,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating
FROM dim_restaurants r
JOIN fact_orders f
    ON r.restaurant_id = f.restaurant_id
GROUP BY
    r.restaurant_id,
    r.restaurant_name,
    r.city
HAVING SUM(f.is_delayed) > 0
ORDER BY
    delay_rate_pct DESC,
    avg_delay_min DESC;

-- 8. Orders with missing ratings (preserved as NULL for transparency)
SELECT
    f.order_id,
    r.restaurant_name,
    r.city,
    f.order_date,
    f.delivery_time,
    f.delivery_status,
    f.rating_status
FROM fact_orders f
JOIN dim_restaurants r
    ON f.restaurant_id = r.restaurant_id
WHERE f.restaurant_rating IS NULL
ORDER BY f.order_date DESC, f.order_id;

-- Summary count of missing/cleared ratings by status
SELECT
    rating_status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
FROM fact_orders
GROUP BY rating_status
ORDER BY order_count DESC;

-- 9. Orders with unusually long delivery times (IQR outliers flagged during cleaning)
SELECT
    f.order_id,
    r.restaurant_name,
    r.city,
    p.partner_name,
    f.order_date,
    f.distance_km,
    f.estimated_delivery_time,
    f.delivery_time,
    f.delay_minutes,
    f.restaurant_rating,
    f.raw_delivery_time_note
FROM fact_orders f
JOIN dim_restaurants r
    ON f.restaurant_id = r.restaurant_id
JOIN dim_delivery_partners p
    ON f.partner_id = p.partner_id
WHERE f.is_delivery_outlier = 1
ORDER BY f.delivery_time DESC;

-- 10. Monthly order trends (with Month-over-Month change using LAG)
SELECT
    d.year_num,
    d.month_num,
    d.year_month,
    COUNT(f.order_id) AS total_orders,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    ROUND(SUM(f.order_amount), 2) AS monthly_revenue,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time_min,
    LAG(COUNT(f.order_id)) OVER (ORDER BY d.year_num, d.month_num) AS prev_month_orders
FROM fact_orders f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY
    d.year_num,
    d.month_num,
    d.year_month
ORDER BY
    d.year_num,
    d.month_num;

-- 11. City-wise delivery performance
SELECT
    r.city,
    COUNT(f.order_id) AS total_orders,
    ROUND(SUM(f.order_amount), 2) AS total_revenue,
    ROUND(AVG(f.distance_km), 2) AS avg_distance_km,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time_min,
    ROUND(AVG(f.delay_minutes), 2) AS avg_delay_min,
    SUM(f.is_delayed) AS delayed_orders,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating
FROM fact_orders f
JOIN dim_restaurants r
    ON f.restaurant_id = r.restaurant_id
GROUP BY r.city
ORDER BY delay_rate_pct DESC;

-- 12. Relationship between delivery time and restaurant ratings
-- (a) Grouped by delivery time buckets and delay status
SELECT
    CASE
        WHEN f.delivery_time <= 25 THEN '1. Fast (<= 25 min)'
        WHEN f.delivery_time <= 40 THEN '2. Moderate (26-40 min)'
        WHEN f.delivery_time <= 55 THEN '3. Slow (41-55 min)'
        ELSE '4. Very Slow (> 55 min)'
    END AS delivery_time_bucket,
    COUNT(f.order_id) AS total_orders,
    COUNT(f.restaurant_rating) AS rated_orders,
    ROUND(AVG(f.delivery_time), 2) AS avg_delivery_time_min,
    ROUND(AVG(f.restaurant_rating), 2) AS avg_rating,
    ROUND(SUM(f.is_delayed) * 100.0 / COUNT(f.order_id), 2) AS delay_rate_pct
FROM fact_orders f
GROUP BY
    CASE
        WHEN f.delivery_time <= 25 THEN '1. Fast (<= 25 min)'
        WHEN f.delivery_time <= 40 THEN '2. Moderate (26-40 min)'
        WHEN f.delivery_time <= 55 THEN '3. Slow (41-55 min)'
        ELSE '4. Very Slow (> 55 min)'
    END
ORDER BY delivery_time_bucket;

-- (b) Pearson correlation coefficient using Oracle CORR() analytical function
SELECT
    ROUND(CORR(delivery_time, restaurant_rating), 4) AS corr_delivery_time_rating,
    ROUND(CORR(delay_minutes, restaurant_rating), 4) AS corr_delay_minutes_rating
FROM fact_orders
WHERE restaurant_rating IS NOT NULL;
