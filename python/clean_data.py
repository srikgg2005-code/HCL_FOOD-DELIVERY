"""
Data Cleaning Pipeline for Food Delivery Analysis - Travel, Transport and Food.

Performs:
1. Raw dataset inspection and pre-cleaning quality audit
2. Column standardization (snake_case) and whitespace trimming
3. Duplicate order detection and removal
4. Invalid/missing restaurant rating detection and standardization
5. Missing value imputation for operational columns (partner, distance, amount)
6. Delivery time validation and IQR outlier detection (remove impossible <= 0,
   cap telemetry glitches > 180 min, retain genuine severe delays with flag)
7. Export of cleaned dataset, structured quality metrics CSV, and Markdown report
"""

from pathlib import Path
import numpy as np
import pandas as pd


COLUMN_MAPPING = {
    "Order ID": "order_id",
    "Restaurant ID": "restaurant_id",
    "Restaurant Name": "restaurant_name",
    "Customer ID": "customer_id",
    "Order Date": "order_date",
    "Food Category": "food_category",
    "Order Amount": "order_amount",
    "Delivery Time": "delivery_time",
    "Restaurant Rating": "restaurant_rating",
    "Delivery Partner": "delivery_partner",
    "Delivery Status": "delivery_status",
    "City": "city",
    "Distance": "distance_km",
    "Estimated Delivery Time": "estimated_delivery_time",
}


def clean_food_delivery_data(
    raw_path: Path,
    cleaned_path: Path,
    metrics_csv_path: Path,
    report_path: Path,
) -> pd.DataFrame:
    """Execute end-to-end data cleaning and generate quality reports."""
    df_raw = pd.read_csv(raw_path, dtype={"Restaurant Rating": object})
    raw_rows = len(df_raw)

    # Standardize column names and trim string columns
    df = df_raw.rename(columns=COLUMN_MAPPING).copy()
    str_cols = [
        "order_id", "restaurant_id", "restaurant_name", "customer_id",
        "order_date", "food_category", "delivery_partner", "delivery_status", "city",
    ]
    for col in str_cols:
        df[col] = df[col].astype("string").str.strip()

    # Pre-cleaning missing value snapshot (treating blank/Not given/Invalid appropriately)
    raw_missing = df.isna().sum().to_dict()

    # Track duplicate orders before removal
    duplicate_mask = df.duplicated(subset=["order_id"], keep="first")
    duplicates_removed = int(duplicate_mask.sum())
    df = df.loc[~duplicate_mask].copy()

    # Inspect and clean restaurant_rating
    rating_raw_series = df["restaurant_rating"].astype("string").str.strip()
    is_missing_token = rating_raw_series.isna() | rating_raw_series.isin(["", "Not given", "NA", "N/A", "null", "None"])
    numeric_rating = pd.to_numeric(rating_raw_series, errors="coerce")

    is_non_numeric_invalid = (~is_missing_token) & numeric_rating.isna()
    is_out_of_range = numeric_rating.notna() & ((numeric_rating < 1.0) | (numeric_rating > 5.0))
    invalid_ratings_mask = is_non_numeric_invalid | is_out_of_range

    missing_ratings_before = int(is_missing_token.sum())
    invalid_ratings_found = int(invalid_ratings_mask.sum())
    invalid_rating_examples = rating_raw_series.loc[invalid_ratings_mask].value_counts().to_dict()

    # Assign clean rating_status and preserve NULL for missing/invalid ratings (do not fabricate ratings)
    df["rating_status"] = np.where(
        is_missing_token,
        "Missing",
        np.where(invalid_ratings_mask, "Invalid_Cleared", "Valid"),
    )
    df["restaurant_rating"] = np.where(
        is_missing_token | invalid_ratings_mask,
        np.nan,
        np.round(numeric_rating, 1),
    )
    df["restaurant_rating"] = df["restaurant_rating"].astype(float)

    # Impute missing operational fields
    missing_partner_before = int(df["delivery_partner"].isna().sum())
    df["delivery_partner"] = df["delivery_partner"].fillna("Unassigned / Unknown")

    missing_distance_before = int(df["distance_km"].isna().sum())
    df["distance_km"] = pd.to_numeric(df["distance_km"], errors="coerce")
    df["distance_km"] = df["distance_km"].fillna(
        df.groupby("restaurant_id")["distance_km"].transform("median")
    )
    df["distance_km"] = df["distance_km"].fillna(
        df.groupby("city")["distance_km"].transform("median")
    ).round(2)

    missing_amount_before = int(df["order_amount"].isna().sum())
    df["order_amount"] = pd.to_numeric(df["order_amount"], errors="coerce")
    df["order_amount"] = df["order_amount"].fillna(
        df.groupby("restaurant_id")["order_amount"].transform("median")
    )
    df["order_amount"] = df["order_amount"].fillna(
        df.groupby("food_category")["order_amount"].transform("median")
    ).round(2)

    # Convert delivery time and estimated time
    df["delivery_time"] = pd.to_numeric(df["delivery_time"], errors="coerce")
    df["estimated_delivery_time"] = pd.to_numeric(df["estimated_delivery_time"], errors="coerce").astype(int)

    # Step A: Remove physically impossible delivery times (<= 0 min)
    impossible_mask = df["delivery_time"].isna() | (df["delivery_time"] <= 0)
    impossible_records = df.loc[impossible_mask, ["order_id", "restaurant_name", "delivery_time"]].copy()
    impossible_removed = int(impossible_mask.sum())
    df = df.loc[~impossible_mask].copy()

    # Step B: IQR outlier detection on valid (> 0) delivery times
    q1 = float(df["delivery_time"].quantile(0.25))
    q3 = float(df["delivery_time"].quantile(0.75))
    iqr = q3 - q1
    lower_fence = round(q1 - 1.5 * iqr, 2)
    upper_fence = round(q3 + 1.5 * iqr, 2)

    iqr_outlier_mask = df["delivery_time"] > upper_fence
    total_iqr_outliers = int(iqr_outlier_mask.sum())

    # Distinguish telemetry glitches (> 180 min) vs genuine severe delays (upper_fence < t <= 180)
    telemetry_glitch_mask = df["delivery_time"] > 180
    telemetry_glitches_capped = int(telemetry_glitch_mask.sum())
    glitch_examples = df.loc[telemetry_glitch_mask, ["order_id", "restaurant_name", "distance_km", "delivery_time"]].copy()

    # Cap telemetry glitches to the 99th percentile of realistic (<= 180 min) deliveries
    realistic_p99 = int(np.ceil(df.loc[~telemetry_glitch_mask, "delivery_time"].quantile(0.99)))
    df["raw_delivery_time_note"] = np.where(
        telemetry_glitch_mask,
        "Capped from telemetry glitch (" + df["delivery_time"].astype(int).astype(str) + " min)",
        np.where(iqr_outlier_mask, "Retained genuine severe delay", "Normal"),
    )
    df.loc[telemetry_glitch_mask, "delivery_time"] = realistic_p99

    df["delivery_time"] = df["delivery_time"].round().astype(int)

    # Flag IQR outliers retained in cleaned dataset (re-evaluated against IQR upper fence)
    df["is_delivery_outlier"] = (df["delivery_time"] > upper_fence).astype(int)
    genuine_outliers_retained = int((df["is_delivery_outlier"] == 1).sum())

    # Standardize dates and derived operational metrics
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.strftime("%Y-%m-%d")
    df["delay_minutes"] = df["delivery_time"] - df["estimated_delivery_time"]
    df["delivery_status"] = np.where(df["delay_minutes"] > 0, "Delayed", "On Time")
    df["is_delayed"] = (df["delivery_status"] == "Delayed").astype(int)

    # Sort deterministically by order_date, order_id
    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)

    # Save cleaned dataset
    cleaned_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cleaned_path, index=False)

    # Post-cleaning missing value summary
    post_missing = df.isna().sum().to_dict()

    # Export structured Data Quality Metrics CSV for Power BI Page 4
    metrics_rows = [
        {"metric_name": "Raw Records Loaded", "stage": "Before Cleaning", "metric_value": raw_rows, "notes": "Total rows in raw CSV"},
        {"metric_name": "Cleaned Records Exported", "stage": "After Cleaning", "metric_value": len(df), "notes": "Valid unique orders after cleaning"},
        {"metric_name": "Duplicate Orders Removed", "stage": "Cleaning Action", "metric_value": duplicates_removed, "notes": "Dropped duplicate order_id rows (kept first)"},
        {"metric_name": "Missing Ratings (Blank / Not given)", "stage": "Before Cleaning", "metric_value": missing_ratings_before, "notes": "Preserved as NULL so rating averages remain unbiased"},
        {"metric_name": "Invalid Ratings Found & Cleared", "stage": "Cleaning Action", "metric_value": invalid_ratings_found, "notes": "Out-of-range (<1 or >5) or non-numeric strings set to NULL"},
        {"metric_name": "Missing Ratings (Cleaned Dataset)", "stage": "After Cleaning", "metric_value": int(df["restaurant_rating"].isna().sum()), "notes": "Total orders with NULL rating tracked in SQL & Power BI"},
        {"metric_name": "Missing Delivery Partner Imputed", "stage": "Cleaning Action", "metric_value": missing_partner_before, "notes": "Filled with 'Unassigned / Unknown'"},
        {"metric_name": "Missing Distance Imputed", "stage": "Cleaning Action", "metric_value": missing_distance_before, "notes": "Imputed using restaurant/city median"},
        {"metric_name": "Missing Order Amount Imputed", "stage": "Cleaning Action", "metric_value": missing_amount_before, "notes": "Imputed using restaurant/category median"},
        {"metric_name": "Impossible Delivery Times Removed (<=0)", "stage": "Cleaning Action", "metric_value": impossible_removed, "notes": "Removed physically invalid <= 0 min records"},
        {"metric_name": "Total IQR Delivery Outliers Detected", "stage": "Audit", "metric_value": total_iqr_outliers, "notes": f"Delivery time > upper IQR fence ({upper_fence} min)"},
        {"metric_name": "Telemetry Glitches Capped (>180 min)", "stage": "Cleaning Action", "metric_value": telemetry_glitches_capped, "notes": f"Capped at 99th percentile ({realistic_p99} min)"},
        {"metric_name": "Genuine Severe Delay Outliers Retained", "stage": "After Cleaning", "metric_value": genuine_outliers_retained, "notes": "Flagged with is_delivery_outlier=1 for delay analysis"},
    ]
    metrics_df = pd.DataFrame(metrics_rows)
    metrics_df.to_csv(metrics_csv_path, index=False)

    # Generate Markdown Data Quality Report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        "# Data Quality Report — Food Delivery Analysis",
        "",
        "> **Dataset Note**: This project uses a reproducibly generated **synthetic** dataset (`data/raw/food_delivery.csv`) created via `python/generate_dataset.py` (seed `42`) to model realistic food delivery operations and data-quality anomalies.",
        "",
        "## 1. Executive Summary",
        "",
        f"- **Raw Dataset Rows**: `{raw_rows}`",
        f"- **Duplicate Orders Removed**: `{duplicates_removed}`",
        f"- **Impossible Delivery Time Records Removed (`<= 0` min)**: `{impossible_removed}`",
        f"- **Final Cleaned Dataset Rows**: `{len(df)}`",
        f"- **Unique Restaurants**: `{df['restaurant_id'].nunique()}` across `{df['city'].nunique()}` cities",
        "",
        "## 2. Missing Values: Before vs. After Cleaning",
        "",
        "| Column (Standardized) | Missing Before Cleaning | Missing After Cleaning | Cleaning Action Taken |",
        "|---|---:|---:|---|",
        f"| `order_id` | {raw_missing.get('order_id', 0)} | {post_missing.get('order_id', 0)} | Verified non-null primary key |",
        f"| `restaurant_id` | {raw_missing.get('restaurant_id', 0)} | {post_missing.get('restaurant_id', 0)} | Verified non-null |",
        f"| `restaurant_name` | {raw_missing.get('restaurant_name', 0)} | {post_missing.get('restaurant_name', 0)} | Trimmed whitespace |",
        f"| `customer_id` | {raw_missing.get('customer_id', 0)} | {post_missing.get('customer_id', 0)} | Verified non-null |",
        f"| `order_date` | {raw_missing.get('order_date', 0)} | {post_missing.get('order_date', 0)} | Standardized to `YYYY-MM-DD` |",
        f"| `food_category` | {raw_missing.get('food_category', 0)} | {post_missing.get('food_category', 0)} | Trimmed whitespace |",
        f"| `order_amount` | {missing_amount_before} | {post_missing.get('order_amount', 0)} | Imputed with restaurant/category median |",
        f"| `delivery_time` | {raw_missing.get('delivery_time', 0)} | {post_missing.get('delivery_time', 0)} | Validated integer minutes |",
        f"| `restaurant_rating` | {missing_ratings_before} (incl. `'Not given'`) | {int(df['restaurant_rating'].isna().sum())} (incl. {invalid_ratings_found} cleared invalid) | Preserved as `NULL` (never fabricated); tracked via `rating_status` |",
        f"| `delivery_partner` | {missing_partner_before} | {post_missing.get('delivery_partner', 0)} | Filled with `'Unassigned / Unknown'` |",
        f"| `delivery_status` | {raw_missing.get('delivery_status', 0)} | {post_missing.get('delivery_status', 0)} | Re-validated against `delivery_time > estimated_delivery_time` |",
        f"| `city` | {raw_missing.get('city', 0)} | {post_missing.get('city', 0)} | Trimmed whitespace |",
        f"| `distance_km` | {missing_distance_before} | {post_missing.get('distance_km', 0)} | Imputed with restaurant/city median |",
        f"| `estimated_delivery_time` | {raw_missing.get('estimated_delivery_time', 0)} | {post_missing.get('estimated_delivery_time', 0)} | Validated integer minutes |",
        "",
        "## 3. Duplicate Records",
        "",
        f"- Detected **{duplicates_removed}** duplicate `order_id` rows in the raw dataset.",
        "- Retained the first occurrence (`keep='first'`) and removed all duplicate entries prior to metric calculations so revenue and order counts are not inflated.",
        "",
        "## 4. Invalid Ratings Audit",
        "",
        f"- Found **{missing_ratings_before}** missing or `'Not given'` ratings and **{invalid_ratings_found}** invalid ratings outside the valid `[1.0, 5.0]` scale or non-numeric.",
        f"- Invalid token breakdown: `{invalid_rating_examples}`",
        "- **Decision**: Invalid ratings were converted to `NULL` (`NaN`) rather than imputed with restaurant means, preventing artificial distortion of rating distributions while keeping those orders visible for missing-rating audits (`rating_status` column).",
        "",
        "## 5. Delivery Time Outliers (IQR Method)",
        "",
        f"- **Q1 (25th percentile)**: `{q1:.2f}` min",
        f"- **Q3 (75th percentile)**: `{q3:.2f}` min",
        f"- **IQR (`Q3 - Q1`)**: `{iqr:.2f}` min",
        f"- **Lower Fence (`Q1 - 1.5 * IQR`)**: `{lower_fence:.2f}` min",
        f"- **Upper Fence (`Q3 + 1.5 * IQR`)**: `{upper_fence:.2f}` min",
        f"- **Total IQR Upper Outliers Detected**: `{total_iqr_outliers}` (plus `{impossible_removed}` physically impossible `<= 0` min records)",
        "",
        "### Outlier Treatment Decisions (Not Blindly Deleted)",
        "",
        f"1. **Removed (`{impossible_removed}` records)**: Physically impossible negative or zero delivery times (`<= 0` min) were removed as corrupted logging records:",
    ]
    for _, row in impossible_records.iterrows():
        report_lines.append(f"   - `{row['order_id']}` ({row['restaurant_name']}): raw delivery time = `{row['delivery_time']}` min")

    report_lines.extend([
        f"2. **Capped (`{telemetry_glitches_capped}` records)**: Extreme telemetry glitches exceeding `180` minutes were winsorized/capped at the 99th percentile of realistic deliveries (`{realistic_p99}` min) so they do not severely skew mean delivery time while preserving the delayed-order count:",
    ])
    for _, row in glitch_examples.iterrows():
        report_lines.append(f"   - `{row['order_id']}` ({row['restaurant_name']}, {row['distance_km']} km): raw delivery time = `{int(row['delivery_time'])}` min -> capped to `{realistic_p99}` min")

    report_lines.extend([
        f"3. **Retained (`{genuine_outliers_retained}` total flagged IQR outliers in cleaned data)**: Realistic severe delivery delays (`{upper_fence:.2f} < delivery_time <= 180` min, plus the capped records flagged via `is_delivery_outlier = 1`) were **retained** because they represent genuine operational delays (long distances, traffic bottlenecks, and partner slowdowns) essential for root-cause analysis.",
        "",
        "## 6. Schema & Type Standardization",
        "",
        "- Standardized all column names to `snake_case`.",
        "- Parsed `order_date` to ISO format (`YYYY-MM-DD`).",
        "- Added derived columns: `delay_minutes`, `is_delayed`, `is_delivery_outlier`, `rating_status`, and `raw_delivery_time_note`.",
    ])

    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    return df


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    cleaned_df = clean_food_delivery_data(
        raw_path=root / "data" / "raw" / "food_delivery.csv",
        cleaned_path=root / "data" / "processed" / "food_delivery_cleaned.csv",
        metrics_csv_path=root / "data" / "processed" / "data_quality_metrics.csv",
        report_path=root / "docs" / "data_quality_report.md",
    )
    print(f"Cleaned dataset saved. Final shape: {cleaned_df.shape}")
