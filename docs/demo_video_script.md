# Demo Video Script (3–5 Minutes)
**Title**: Food Delivery Analysis – Travel, Transport and Food  
**Target Duration**: ~4 minutes (~550 words)

---

### [0:00 – 0:45] 1. Problem Statement & Project Overview
> "Hi everyone! Today I'm presenting my end-to-end data analytics project: **Food Delivery Analysis – Travel, Transport and Food**, built using Python, Oracle SQL, and Power BI.
>
> In online food delivery, late orders don't just hurt logistics efficiency—they directly damage restaurant ratings and customer retention. Our goal was to analyze **1,500+ food delivery orders** across **25 restaurants and 5 cities** to answer five key questions: Which restaurants perform best? Where are delivery delays concentrated? How strongly do delivery delays impact ratings? What data quality issues exist in raw order logs? And how do we ensure our Python and SQL numbers match reproducibly?"

### [0:45 – 1:45] 2. Dataset & Python Data Cleaning Pipeline
> "Because public datasets lacked combined operational fields like estimated delivery time, distance, city, and partner together, we built a reproducible synthetic dataset (`data/raw/food_delivery.csv`) with **1,535 raw rows** containing realistic data quality anomalies.
>
> In `python/clean_data.py` and our Jupyter Notebook `notebooks/food_delivery_analysis.ipynb`, we systematically audited and cleaned the data:
> - Removed **35 duplicate orders** so revenue and order counts aren't inflated.
> - Found **75 missing ratings** and **18 invalid ratings** like `-1.0`, `6.5`, and `'Not given'`. Instead of fabricating fake ratings, we standardized invalid entries to `NULL` and tracked them via a `rating_status` column.
> - Imputed missing distances, order amounts, and delivery partners using restaurant- and category-level medians.
> - For delivery time outliers using the **IQR method** (upper fence: **66 minutes**), we did **not** blindly delete outliers: we **removed** 3 impossible records with `<= 0` minutes, **capped** 3 extreme telemetry glitches (`295–420` min) at the 99th percentile (`94` min), and **retained and flagged** 41 genuine severe delays for root-cause analysis. That left **1,497 clean orders**."

### [1:45 – 2:35] 3. Oracle SQL Star Schema & Cross-Platform Verification
> "Next, in the `sql/` folder, we designed a normalized **Oracle SQL Star Schema**—with `FACT_ORDERS` linked to `DIM_RESTAURANTS`, `DIM_CUSTOMERS`, `DIM_DELIVERY_PARTNERS`, and `DIM_DATE`—documented in our ER diagram and star-schema diagram.
>
> Using `03_analysis_queries.sql` and `04_create_views.sql`, we wrote 12 Oracle analytical queries using `JOIN`, `GROUP BY`, `HAVING`, `RANK()`, `LAG()`, and `CORR()`, plus Power BI-ready views.
>
> In `python/validation.py`, we also built an `oracledb` verification harness comparing Python Pandas against SQL across all 25 restaurants. For example, *Hyderabadi Zaika* matched at **26.42 min** and **4.73 rating**, and *Momo Junction* matched at **53.00 min** and **2.81 rating**, with zero discrepancy."

### [2:35 – 3:30] 4. Power BI Dashboard Architecture
> "For visualization, we designed a 4-page Power BI dashboard backed by our star-schema CSVs, Oracle views, and custom DAX measures in `powerbi/DAX_Measures.dax`:
> - **Page 1 (Executive Overview)** tracks **1,497 total orders**, **INR 585,477** revenue, **35.31 min** average delivery time, **4.17** rating, and **61.66%** delayed orders.
> - **Page 2 (Restaurant Performance)** highlights the **Top 10 restaurants** led by *Hyderabadi Zaika* (4.73) and *Sweet Cravings Bakery* (4.69), versus bottom performers like *Momo Junction* (2.81).
> - **Page 3 (Delivery Analysis)** compares partners and cities, with synced slicers for Date, City, Restaurant, Food Category, and Delivery Status.
> - **Page 4 (Data Quality)** gives full transparency into duplicates removed, missing ratings, and retained IQR outliers."

### [3:30 – 4:10] 5. Key Insights & Recommendations
> "Our analysis uncovered three major takeaways:
> 1. **Delivery delays strongly hurt ratings**: delivery delay minutes correlate at **`r = -0.69`** with restaurant ratings—orders under 25 minutes average **4.53**, whereas orders over 55 minutes drop to **3.09**.
> 2. **City and partner disparities**: Bengaluru (**73.2%** delayed) and Mumbai (**70.0%**) lag behind Hyderabad (**42.5%**), and partners like *QuickWheel Logistics* (**83.0%** delayed) perform nearly twice as poorly as *SwiftBite Fleet* (**43.0%**).
> 3. **Actionable next steps**: Rebalance orders toward faster delivery fleets, calibrate city and weekend ETA buffers, and audit kitchen prep times at high-delay restaurants.
>
> All code, SQL scripts, diagrams, and documentation are organized cleanly in GitHub. Thank you for watching!"
