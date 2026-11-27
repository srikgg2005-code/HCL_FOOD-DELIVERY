# Power BI Dashboard Construction Guide — Food Delivery Analysis

> **Environment Note**: Microsoft Power BI Desktop is not installed in the automated build environment (`PBIDesktop.exe` not present), and `.pbix` is a proprietary binary container format. Therefore, no invalid or placeholder `.pbix` file was fabricated. Instead, this folder provides:
> 1. Normalized Star Schema CSV tables (`powerbi/data_model/*.csv`) AND Oracle SQL views (`sql/04_create_views.sql`).
> 2. Production DAX measures (`powerbi/DAX_Measures.dax`).
> 3. Data-driven visual mockups (`powerbi/screenshots/*.png`) rendered directly from the cleaned dataset.
> 4. Complete instructions below to assemble `powerbi/Food_Delivery_Analysis.pbix` in Power BI Desktop in under 15 minutes.

---

## 1. Data Source Connection & Star Schema Setup

1. Open **Power BI Desktop** (`Get Data`).
2. Choose **either**:
   - **Option A (Oracle Database)**: Connect to Oracle DB using `sql/01_create_tables.sql` + `sql/02_load_data.sql` and import `DIM_RESTAURANTS`, `DIM_CUSTOMERS`, `DIM_DELIVERY_PARTNERS`, `DIM_DATE`, `FACT_ORDERS`, and `DATA_QUALITY_SUMMARY` (or connect to `VW_PBI_*` views).
   - **Option B (Local CSV Star Schema)**: Import the 6 pre-normalized CSVs from `powerbi/data_model/`.
3. In **Model View**, verify the following **One-to-Many (`1:*`) single-direction** relationships (matching `docs/star_schema.png`):
   - `DIM_RESTAURANTS[restaurant_id]` (1) -> `FACT_ORDERS[restaurant_id]` (*)
   - `DIM_CUSTOMERS[customer_id]` (1) -> `FACT_ORDERS[customer_id]` (*)
   - `DIM_DELIVERY_PARTNERS[partner_id]` (1) -> `FACT_ORDERS[partner_id]` (*)
   - `DIM_DATE[date_key]` (1) -> `FACT_ORDERS[date_key]` (*)
   - Keep `DATA_QUALITY_SUMMARY` disconnected for Page 4 audit cards.
4. Mark `DIM_DATE` as the official **Date Table** (`full_date`) and create a **Date Hierarchy**: `year_num` -> `quarter_num` -> `month_name` -> `full_date` for drill-down.
5. Create a dedicated `_Measures` table (`Enter Data`) and paste all measures from `powerbi/DAX_Measures.dax`.

---

## 2. Global Theme & Slicers (Synced Across Pages 1–3)

- **Color Palette**:
  - Primary Navy: `#0F172A` / `#1D4ED8`
  - Positive / Accent Teal: `#0F766E`
  - Warning Amber: `#D97706`
  - Delay / Alert Red: `#DC2626`
  - Canvas Background: `#F8FAFC` with `#FFFFFF` cards (`8px` corner radius, subtle border `#E2E8F0`).
- **Left/Top Slicer Panel** (use `Sync Slicers` across Pages 1–3):
  1. `DIM_DATE[full_date]` (Between / Relative Date slicer)
  2. `DIM_RESTAURANTS[city]` (Dropdown / Tile)
  3. `DIM_RESTAURANTS[restaurant_name]` (Searchable Dropdown)
  4. `DIM_RESTAURANTS[food_category]` (Dropdown)
  5. `FACT_ORDERS[delivery_status]` (`On Time` / `Delayed`)

---

## 3. Page-by-Page Layout Specification

### Page 1: Executive Overview
- **Top KPI Row (5 Cards)**:
  - `[Total Orders]` | `[Total Revenue]` | `[Average Delivery Time (min)]` | `[Average Restaurant Rating]` | `[Delayed Orders]` (with `[Delay Rate %]` callout)
- **Middle Left (Line & Clustered Column Chart)**:
  - X-axis: `DIM_DATE` Hierarchy (`year_num` -> `month_name` -> `full_date` for drill-down)
  - Column Y-axis: `[Total Orders]`, `[Delayed Orders]`
  - Line Y-axis: `[Total Revenue]`
- **Middle Right (Donut Chart)**:
  - Legend: `FACT_ORDERS[delivery_status]`
  - Values: `[Total Orders]`
- **Bottom Visual (Clustered Bar Chart)**:
  - Y-axis: `DIM_RESTAURANTS[food_category]`
  - X-axis: `[Total Revenue]` and `[Total Orders]`

### Page 2: Restaurant Performance
- **Top Visual (Clustered Bar Chart — Top 10 Restaurants)**:
  - Y-axis: `DIM_RESTAURANTS[restaurant_name]`
  - X-axis: `[Average Restaurant Rating]`
  - Visual-level filter: `Top N` -> Top 10 by `[Average Restaurant Rating]` (tie-break via `[Total Orders]`)
- **Middle Right (Clustered Column Chart)**:
  - X-axis: `DIM_RESTAURANTS[restaurant_name]`
  - Y-axis: `[Average Delivery Time (min)]` with constant reference line at overall `[Average Delivery Time (min)]`
- **Bottom Table (Interactive Ranking Matrix)**:
  - Columns: `[Restaurant Rank]`, `restaurant_name`, `city`, `food_category`, `[Total Orders]`, `[Total Revenue]`, `[Average Restaurant Rating]`, `[Average Delivery Time (min)]`, `[Delay Rate %]`
  - Conditional formatting on `[Average Restaurant Rating]` (green-yellow-red gradient) and `[Delay Rate %]` (data bars).

### Page 3: Delivery Analysis
- **Top Left (Histogram / Column Chart)**:
  - Binned `FACT_ORDERS[delivery_time]` (5-minute bins) vs `[Total Orders]`
- **Top Right (Scatter Chart — Delivery Time vs Rating)**:
  - Details: `DIM_RESTAURANTS[restaurant_name]`
  - X-axis: `[Average Delivery Time (min)]`
  - Y-axis: `[Average Restaurant Rating]`
  - Size: `[Total Orders]`
  - Legend: `DIM_RESTAURANTS[city]`
- **Bottom Left (Clustered Bar Chart — Delivery Partner Performance)**:
  - Y-axis: `DIM_DELIVERY_PARTNERS[partner_name]`
  - X-axis: `[Delay Rate %]` and `[Average Delay (min)]`
- **Bottom Right (Clustered Column Chart — City-wise Delivery Performance)**:
  - X-axis: `DIM_RESTAURANTS[city]` (drill down to `restaurant_name`)
  - Y-axis: `[Average Delivery Time (min)]` & `[Delay Rate %]`

### Page 4: Data Quality
- **Top KPI Row (4 Audit Cards)**:
  - `[Raw Records Loaded]` | `[Duplicate Orders Removed]` | `[Missing Ratings Count]` (with `[Missing Ratings %]`) | `[Delivery Outliers Retained]`
- **Middle Left (Clustered Bar Chart)**:
  - Source: `DATA_QUALITY_SUMMARY`
  - Y-axis: `metric_name`, X-axis: `metric_value`, Legend: `stage`
- **Middle Right (Donut Chart)**:
  - Legend: `FACT_ORDERS[rating_status]` (`Valid`, `Missing`, `Invalid_Cleared`)
  - Values: `[Total Orders]`
- **Bottom Table (Outlier & Missing-Rating Inspector)**:
  - Columns: `order_id`, `restaurant_name`, `order_date`, `distance_km`, `delivery_time`, `estimated_delivery_time`, `rating_status`, `raw_delivery_time_note`
  - Slicer/Filter: `is_delivery_outlier = 1` or `rating_status <> "Valid"`.

---

## 4. Save Location

Save the completed workbook as:
`powerbi/Food_Delivery_Analysis.pbix`
