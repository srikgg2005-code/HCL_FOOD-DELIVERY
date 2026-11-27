# Food Delivery Analysis – Travel, Transport and Food

An end-to-end data analytics and data engineering portfolio project analyzing food delivery operations across **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **Oracle SQL (Star Schema & Analytical Views)**, and **Microsoft Power BI**.

> **Dataset Transparency Note**: This project uses a reproducibly generated **synthetic** dataset (`python/generate_dataset.py`, fixed seed `42`) designed to simulate realistic food delivery operations and common data-quality issues. It does not represent proprietary real-world company data.

---

## 1. Problem Statement

Online food delivery platforms balance speed, partner logistics, and restaurant preparation quality. Late deliveries and corrupted order records distort operational KPIs and reduce customer satisfaction. This project builds a reproducible pipeline to clean messy order data, model it into an Oracle Star Schema, cross-verify metrics between Python and SQL, and surface actionable insights in Power BI.

## 2. Project Objectives

- Evaluate **restaurant performance** and customer ratings across 25 restaurants and 5 cities.
- Measure **average delivery times** and identify patterns in **delayed deliveries**.
- Rank the **Top 10 restaurants** by rating, order volume, and speed.
- Quantify the **relationship between delivery time / delays and customer ratings**.
- Audit and remediate **data quality issues** (duplicates, missing values, invalid ratings, and IQR outliers) without blindly deleting valid operational extremes.

## 3. Technologies Used

| Layer | Tools & Libraries |
|---|---|
| **Data Generation & Cleaning** | Python 3.12, Pandas, NumPy |
| **Exploratory Data Analysis** | Jupyter Notebook, Matplotlib, Seaborn |
| **Database & SQL Analytics** | Oracle SQL (DDL, `INSERT ALL`, `MERGE`, `RANK()`, `LAG()`, `CORR()`, Views) |
| **DB Connectivity & Verification** | `oracledb` (thin mode) + local ANSI-SQLite verification harness |
| **Business Intelligence** | Microsoft Power BI (Star Schema, DAX Measures, 4-Page Dashboard) |
| **Version Control** | Git & GitHub |

## 4. Dataset Source & Schema

- **Raw Dataset**: [`data/raw/food_delivery.csv`](data/raw/food_delivery.csv) — **1,535 raw records** (synthetic, generated via [`python/generate_dataset.py`](python/generate_dataset.py)).
- **Cleaned Dataset**: [`data/processed/food_delivery_cleaned.csv`](data/processed/food_delivery_cleaned.csv) — **1,497 clean records** across **25 restaurants**, **5 cities** (Bengaluru, Mumbai, Delhi, Hyderabad, Pune), **6 food categories**, and **6 delivery partners** across full year 2025.

## 5. Data Cleaning Process

Implemented in [`python/clean_data.py`](python/clean_data.py) and [`notebooks/food_delivery_analysis.ipynb`](notebooks/food_delivery_analysis.ipynb) (see full audit in [`docs/data_quality_report.md`](docs/data_quality_report.md)):

1. **Column & Type Standardization**: Mapped all columns to `snake_case`, trimmed strings, and parsed ISO dates (`YYYY-MM-DD`).
2. **Duplicate Removal**: Identified and removed **35** duplicate `order_id` rows (retaining first occurrence).
3. **Rating Validation**: Flagged **75** missing/`Not given` ratings and **18** invalid ratings (`-1.0`, `0.0`, `5.8`, `6.5`, `9.9`, `Invalid`). Preserved them as `NULL` (`rating_status` column) rather than fabricating ratings.
4. **Operational Imputation**: Filled **16** missing delivery partners with `'Unassigned / Unknown'`, and imputed **18** missing distances and **12** missing order amounts using restaurant/category medians.
5. **Nuanced IQR Outlier Handling** (`Q1 = 26.0`, `Q3 = 42.0`, `Upper Fence = 66.0 min`):
   - **Removed (`3` rows)**: Physically impossible delivery times `<= 0` min (`-15`, `-5`, `0`).
   - **Capped (`3` rows)**: Extreme telemetry glitches `> 180` min (`295`, `360`, `420`) capped to the 99th percentile (`94` min).
   - **Retained & Flagged (`41` rows)**: Genuine severe delays (`66 < delivery_time <= 180` min, plus capped glitches) kept with `is_delivery_outlier = 1` for delay root-cause analysis.

## 6. Database Schema (Oracle SQL)

Oracle-compatible DDL, DML, analytical queries, and Power BI views live in [`sql/`](sql/):

- [`sql/01_create_tables.sql`](sql/01_create_tables.sql): Star schema (`FACT_ORDERS`, `DIM_RESTAURANTS`, `DIM_CUSTOMERS`, `DIM_DELIVERY_PARTNERS`, `DIM_DATE`, `STG_FOOD_DELIVERY`, `DATA_QUALITY_SUMMARY`) with PKs, FKs, CHECK constraints, and indexes.
- [`sql/02_load_data.sql`](sql/02_load_data.sql): Populates `DIM_DATE` via `CONNECT BY LEVEL`, loads staging via Oracle `INSERT ALL`, and populates dimensions and facts.
- [`sql/03_analysis_queries.sql`](sql/03_analysis_queries.sql): All 12 analytical queries (KPIs, Top 10 `RANK()`, delay leaders, missing ratings, IQR outliers, monthly `LAG()` trends, city metrics, and `CORR()` rating relationship).
- [`sql/04_create_views.sql`](sql/04_create_views.sql): 5 Power BI-ready views (`VW_PBI_*`).

| ER Diagram | Star Schema |
|---|---|
| ![ER Diagram](docs/er_diagram.png) | ![Star Schema](docs/star_schema.png) |

## 7. Python vs. SQL Verification

[`python/validation.py`](python/validation.py) connects to Oracle via `oracledb` (using `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` env vars—never hardcoded) or runs a local ANSI-SQLite Star Schema proxy when an Oracle server is not running locally. All **25/25** restaurants matched with `0.0000` delivery-time difference and `<= 0.0001` rating difference (see [`docs/verification_report.md`](docs/verification_report.md)).

## 8. Power BI Dashboard Features

> **Build Limitation Note**: Power BI Desktop was not installed in the automated environment, so no synthetic `.pbix` binary was fabricated. Instead, [`powerbi/data_model/`](powerbi/data_model/), [`powerbi/DAX_Measures.dax`](powerbi/DAX_Measures.dax), [`powerbi/Power_BI_Dashboard_Guide.md`](powerbi/Power_BI_Dashboard_Guide.md), and 4 data-driven sample screenshots are provided to assemble `Food_Delivery_Analysis.pbix` in Power BI Desktop.

- **Page 1 — Executive Overview**: Total Orders, Revenue, Avg Delivery Time, Avg Rating, Delayed Orders, Monthly Trend, Category Revenue.
- **Page 2 — Restaurant Performance**: Top 10 ranking, Rating comparison, Slowest restaurants vs. average benchmark.
- **Page 3 — Delivery Analysis**: Delivery time distribution, Rating vs. Delivery scatter, Partner delay rates, City-wise delay breakdown.
- **Page 4 — Data Quality**: Raw vs. cleaned audit counts, Duplicate removal, Missing/Invalid rating breakdown, Retained outliers.
- **Interactive Slicers**: Date, City, Restaurant, Food Category, Delivery Status.

### Sample Dashboard Screenshots

| Page 1: Executive Overview | Page 2: Restaurant Performance |
|---|---|
| ![Page 1](powerbi/screenshots/page1_executive_overview.png) | ![Page 2](powerbi/screenshots/page2_restaurant_performance.png) |

| Page 3: Delivery Analysis | Page 4: Data Quality |
|---|---|
| ![Page 3](powerbi/screenshots/page3_delivery_analysis.png) | ![Page 4](powerbi/screenshots/page4_data_quality.png) |

## 9. Key Insights

Full details in [`docs/insights_summary.md`](docs/insights_summary.md):

- **Strong Negative Rating Impact**: Delivery time (`r = -0.5869`) and delay minutes (`r = -0.6886`) strongly reduce ratings (`4.53` avg rating for `<= 25 min` vs. `3.09` for `> 55 min`).
- **Top Performers**: *Hyderabadi Zaika* (`4.73`, `26.42 min`) and *Sweet Cravings Bakery* (`4.69`, `30.49 min`) lead the Top 10 ranking.
- **Delay Hotspots**: Bengaluru (`73.20%` delayed) and Mumbai (`70.03%`) lag Hyderabad (`42.50%`), while *QuickWheel Logistics* (`83.04%`) and *ZipRoute Partners* (`82.74%`) have nearly double the delay rate of *SwiftBite Fleet* (`43.03%`).
- **Weekend Pressure**: Fri–Sun orders experience `70.86%` delays (`37.45 min` avg) vs. `52.87%` on Mon–Thu (`33.26 min` avg).

## 10. How to Run the Project

```bash
# 1. Clone and install dependencies
git clone <your-repo-url>
cd food-delivery-analysis
pip install -r requirements.txt

# 2. Generate raw data, clean it, run EDA, verify, and build diagrams
python python/generate_dataset.py
python python/clean_data.py
python python/exploratory_analysis.py
python python/validation.py
python python/generate_diagrams.py
python python/export_powerbi_model.py

# 3. (Optional) Execute against a live Oracle Database
# Set credentials via environment variables (never commit secrets):
#   ORACLE_USER=... ORACLE_PASSWORD=... ORACLE_DSN=localhost:1521/XEPDB1
# Run sql/01_create_tables.sql and sql/02_load_data.sql in Oracle SQL Developer,
# then re-run:
python python/validation.py

# 4. Launch interactive localhost web dashboard (4-page live preview on http://localhost:8501)
python python/serve_dashboard.py

# 5. Launch Jupyter Notebook
jupyter notebook notebooks/food_delivery_analysis.ipynb
```

## 11. Project Limitations & Future Improvements

- **Limitations**:
  - Uses synthetic data (`seed=42`) rather than live proprietary food-delivery feeds.
  - Raw logs lack separate `kitchen_prep_time` vs. `rider_transit_time` timestamps, weather conditions, and GPS traffic metrics, so underlying causes of city/restaurant delays are framed as possible explanations rather than proven causes.
  - Oracle SQL scripts and Power BI DAX/views were validated syntactically and via local ANSI SQLite / Python previews because Oracle DB Server and Power BI Desktop were not installed in the build environment.
- **Future Improvements**:
  - Add kitchen-prep vs. pickup-to-drop timestamps to isolate restaurant vs. courier bottlenecks.
  - Train a delay-prediction ML model (XGBoost/LightGBM) using time-of-day, distance, and partner features.
  - Automate live Oracle ingestion with Apache Airflow and Power BI Service scheduled refresh.
