# Data Quality Report — Food Delivery Analysis

> **Dataset Note**: This project uses a reproducibly generated **synthetic** dataset (`data/raw/food_delivery.csv`) created via `python/generate_dataset.py` (seed `42`) to model realistic food delivery operations and data-quality anomalies.

## 1. Executive Summary

- **Raw Dataset Rows**: `1535`
- **Duplicate Orders Removed**: `35`
- **Impossible Delivery Time Records Removed (`<= 0` min)**: `3`
- **Final Cleaned Dataset Rows**: `1497`
- **Unique Restaurants**: `25` across `5` cities

## 2. Missing Values: Before vs. After Cleaning

| Column (Standardized) | Missing Before Cleaning | Missing After Cleaning | Cleaning Action Taken |
|---|---:|---:|---|
| `order_id` | 0 | 0 | Verified non-null primary key |
| `restaurant_id` | 0 | 0 | Verified non-null |
| `restaurant_name` | 0 | 0 | Trimmed whitespace |
| `customer_id` | 0 | 0 | Verified non-null |
| `order_date` | 0 | 0 | Standardized to `YYYY-MM-DD` |
| `food_category` | 0 | 0 | Trimmed whitespace |
| `order_amount` | 12 | 0 | Imputed with restaurant/category median |
| `delivery_time` | 0 | 0 | Validated integer minutes |
| `restaurant_rating` | 75 (incl. `'Not given'`) | 93 (incl. 18 cleared invalid) | Preserved as `NULL` (never fabricated); tracked via `rating_status` |
| `delivery_partner` | 16 | 0 | Filled with `'Unassigned / Unknown'` |
| `delivery_status` | 0 | 0 | Re-validated against `delivery_time > estimated_delivery_time` |
| `city` | 0 | 0 | Trimmed whitespace |
| `distance_km` | 18 | 0 | Imputed with restaurant/city median |
| `estimated_delivery_time` | 0 | 0 | Validated integer minutes |

## 3. Duplicate Records

- Detected **35** duplicate `order_id` rows in the raw dataset.
- Retained the first occurrence (`keep='first'`) and removed all duplicate entries prior to metric calculations so revenue and order counts are not inflated.

## 4. Invalid Ratings Audit

- Found **75** missing or `'Not given'` ratings and **18** invalid ratings outside the valid `[1.0, 5.0]` scale or non-numeric.
- Invalid token breakdown: `{'-1.0': 3, 'Invalid': 3, '5.8': 3, '6.5': 3, '0.0': 3, '9.9': 3}`
- **Decision**: Invalid ratings were converted to `NULL` (`NaN`) rather than imputed with restaurant means, preventing artificial distortion of rating distributions while keeping those orders visible for missing-rating audits (`rating_status` column).

## 5. Delivery Time Outliers (IQR Method)

- **Q1 (25th percentile)**: `26.00` min
- **Q3 (75th percentile)**: `42.00` min
- **IQR (`Q3 - Q1`)**: `16.00` min
- **Lower Fence (`Q1 - 1.5 * IQR`)**: `2.00` min
- **Upper Fence (`Q3 + 1.5 * IQR`)**: `66.00` min
- **Total IQR Upper Outliers Detected**: `41` (plus `3` physically impossible `<= 0` min records)

### Outlier Treatment Decisions (Not Blindly Deleted)

1. **Removed (`3` records)**: Physically impossible negative or zero delivery times (`<= 0` min) were removed as corrupted logging records:
   - `ORD-11293` (Biryani Blues House): raw delivery time = `-15` min
   - `ORD-10224` (Tandoori Flames): raw delivery time = `0` min
   - `ORD-10898` (Kebab Factory): raw delivery time = `-5` min
2. **Capped (`3` records)**: Extreme telemetry glitches exceeding `180` minutes were winsorized/capped at the 99th percentile of realistic deliveries (`94` min) so they do not severely skew mean delivery time while preserving the delayed-order count:
   - `ORD-11390` (Saffron Curry Point, 5.26 km): raw delivery time = `420` min -> capped to `94` min
   - `ORD-10658` (Dosa Plaza Express, 9.23 km): raw delivery time = `295` min -> capped to `94` min
   - `ORD-11017` (Green Leaf Bowls, 8.28 km): raw delivery time = `360` min -> capped to `94` min
3. **Retained (`41` total flagged IQR outliers in cleaned data)**: Realistic severe delivery delays (`66.00 < delivery_time <= 180` min, plus the capped records flagged via `is_delivery_outlier = 1`) were **retained** because they represent genuine operational delays (long distances, traffic bottlenecks, and partner slowdowns) essential for root-cause analysis.

## 6. Schema & Type Standardization

- Standardized all column names to `snake_case`.
- Parsed `order_date` to ISO format (`YYYY-MM-DD`).
- Added derived columns: `delay_minutes`, `is_delayed`, `is_delivery_outlier`, `rating_status`, and `raw_delivery_time_note`.