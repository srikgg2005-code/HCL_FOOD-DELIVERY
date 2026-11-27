# Insights & Recommendations Summary — Food Delivery Analysis

> **Dataset Transparency**: All figures below are computed reproducibly from the cleaned **synthetic** dataset (`data/processed/food_delivery_cleaned.csv`, `1,497` valid orders across `25` restaurants and `5` cities). Where underlying operational telemetry (such as weather, kitchen preparation timestamps, or live GPS traffic logs) is absent from the dataset, potential causes are explicitly labeled as **possible explanations** rather than proven causes.

---

## 1. Executive KPIs

| Metric | Observed Value |
|---|---:|
| Total Cleaned Orders | **1,497** |
| Total Revenue | **INR 585,477.42** |
| Average Delivery Time | **35.31 min** |
| Average Restaurant Rating | **4.17 / 5.0** |
| Delayed Orders (`delivery_time > estimated_delivery_time`) | **923 (61.66%)** |
| Delivery Time vs. Rating Correlation (`Pearson r`) | **-0.5869** |
| Delay Minutes vs. Rating Correlation (`Pearson r`) | **-0.6886** |

---

## 2. Best-Performing Restaurants (Top 10 Ranking)

Ranked by average rating (descending), total order volume (descending), and average delivery time (ascending):

| Rank | Restaurant Name | City | Food Category | Orders | Avg Rating | Avg Delivery Time |
|---:|---|---|---|---:|---:|---:|
| 1 | **Hyderabadi Zaika** | Hyderabad | North Indian | 100 | 4.73 | 26.42 min |
| 2 | **Sweet Cravings Bakery** | Mumbai | Desserts & Beverages | 95 | 4.69 | 30.49 min |
| 3 | **Royal Mughlai Darbar** | Delhi | North Indian | 91 | 4.58 | 32.79 min |
| 4 | **Spice Garden Kitchen** | Bengaluru | North Indian | 73 | 4.58 | 32.77 min |
| 5 | **Madras Cafe** | Pune | South Indian | 51 | 4.57 | 27.96 min |
| 6 | **Urban Tandoor** | Mumbai | North Indian | 69 | 4.54 | 34.32 min |
| 7 | **Saffron Curry Point** | Pune | North Indian | 57 | 4.43 | 30.84 min |
| 8 | **Biryani Blues House** | Hyderabad | South Indian | 68 | 4.40 | 31.78 min |
| 9 | **Dosa Plaza Express** | Bengaluru | South Indian | 66 | 4.38 | 36.73 min |
| 10 | **Chai & Snacks Hub** | Hyderabad | Desserts & Beverages | 49 | 4.33 | 32.35 min |

---

## 3. Restaurants with Poor Ratings & Longest Delivery Times

The bottom 5 restaurants by average rating overlap heavily with the slowest average delivery times:

| Restaurant ID | Restaurant Name | City | Orders | Avg Rating | Avg Delivery Time | Delay Rate |
|---|---|---|---:|---:|---:|---:|
| `REST-009` | **Momo Junction** | Mumbai | 36 | **2.81** | **53.00 min** | **100.00%** |
| `REST-004` | **Burger Craft Co.** | Bengaluru | 51 | **3.00** | **47.04 min** | **98.04%** |
| `REST-015` | **Kebab Factory** | Delhi | 42 | **3.13** | **46.36 min** | **95.24%** |
| `REST-019` | **Noodle & Wok Express** | Hyderabad | 47 | **3.36** | **40.85 min** | **91.49%** |
| `REST-024` | **Taco Fiesta** | Pune | 29 | **3.60** | **37.45 min** | **79.31%** |

Other notable high-delay restaurants include `Dragonfly Kitchen` (Delhi: `41.71 min` avg, `90.38%` delayed, `3.67` rating) and `Coastal Spice` (Mumbai: `41.03 min` avg, `91.43%` delayed, `3.85` rating).

---

## 4. Main Patterns in Delayed Deliveries (Supported by Data)

1. **Geographic Disparity (City-Level Pattern)**:
   - **Bengaluru** (`38.12 min` avg, **73.20%** delay rate), **Mumbai** (`36.82 min`, **70.03%**), and **Delhi** (`37.06 min`, **69.87%**) experience substantially higher delay rates than **Pune** (`32.94 min`, `51.42%`) and **Hyderabad** (`31.32 min`, `42.50%`), even though average distances are nearly identical (`5.30–5.53 km` across all 5 cities).
2. **Delivery Partner Performance Gap**:
   - **QuickWheel Logistics** (`83.04%` delayed, `+9.25 min` avg delay) and **ZipRoute Partners** (`82.74%` delayed, `+9.54 min` avg delay) perform much worse than **SwiftBite Fleet** (`43.03%` delayed, `+0.30 min` avg delay) and **FlashDrop Delivery** (`45.88%` delayed, `+0.82 min` avg delay).
3. **Weekend Surge Pattern (Fri–Sun vs. Mon–Thu)**:
   - Weekend/Friday orders (`n = 731`) average **37.45 min** with a **70.86%** delay rate, compared to **33.26 min** and **52.87%** on Mon–Thu (`n = 766`).
4. **Distance & Severe Outlier Pattern**:
   - Distance correlates positively with delivery time (`r = +0.5871`). The **41** retained IQR delay outliers average **9.68 km** distance (vs. `5.30 km` for non-outliers) and **88.90 min** delivery time.

---

## 5. Possible Explanations for Delivery Delays

Because the dataset contains order-level attributes without kitchen-prep timestamps, rider-dispatch timestamps, live traffic feeds, or weather flags, the following root causes are **possible explanations** consistent with the observed patterns rather than directly proven causes:

- **Possible Explanation — Urban Traffic Congestion**: Bengaluru, Mumbai, and Delhi exhibit `~20–30` percentage points higher delay rates than Hyderabad despite virtually identical order distances (`~5.3–5.5 km`), pointing toward heavier road congestion or routing friction in those metros.
- **Possible Explanation — Partner Dispatch & Fleet Utilization**: ZipRoute Partners and QuickWheel Logistics show `~40` percentage points higher delay rates than SwiftBite Fleet, which may reflect insufficient rider density, suboptimal batching, or dispatch latency.
- **Possible Explanation — Kitchen Preparation Bottlenecks**: Restaurants such as Momo Junction (`53.00 min` avg) and Burger Craft Co. (`47.04 min` avg) remain severely delayed across partners, suggesting possible internal kitchen prep delays rather than logistics alone.
- **Possible Explanation — Peak Weekend Demand**: Higher Fri–Sun delay rates (`70.86%` vs. `52.87%`) may stem from simultaneous order spikes straining both kitchen throughput and rider availability.

---

## 6. Relationship Between Delivery Time and Customer Ratings

The dataset confirms a strong **negative correlation** between delivery duration/lateness and customer ratings:

- **Delivery Time vs. Rating**: `r = -0.5869`
- **Delay Minutes (`actual - estimated`) vs. Rating**: `r = -0.6886`

| Delivery Time Bucket | Orders | Delay Rate | Avg Rating |
|---|---:|---:|---:|
| `<= 25 min` | 335 | 6.87% | **4.53** |
| `26–40 min` | 741 | 68.56% | **4.26** |
| `41–55 min` | 334 | 91.32% | **3.88** |
| `> 55 min` | 87 | 100.00% | **3.09** |

Retained IQR outlier orders (`> 66 min`) drop to an average rating of **2.76** (compared to **4.21** for normal deliveries).

---

## 7. Business Recommendations

1. **Rebalance Delivery Partner Allocation**: Shift high-priority and long-distance orders in Bengaluru, Mumbai, and Delhi away from **QuickWheel Logistics** (`83.04%` delay) and **ZipRoute Partners** (`82.74%` delay) toward **SwiftBite Fleet** (`43.03%`) and **FlashDrop Delivery** (`45.88%`), and enforce SLA penalties/incentives.
2. **Recalibrate Estimated Delivery Times (ETAs)**: Because `61.66%` of orders exceed current ETAs—especially in Bengaluru (`73.20%`) and on Fri–Sun (`70.86%`)—incorporate city-specific traffic buffers and weekend rush multipliers into the ETA model. Setting honest ETAs can directly reduce perceived lateness (`delay_minutes`), which correlates strongly (`r = -0.6886`) with ratings.
3. **Audit Chronic Underperforming Restaurants**: Conduct operational reviews with **Momo Junction**, **Burger Craft Co.**, **Kebab Factory**, and **Noodle & Wok Express** to diagnose kitchen prep bottlenecks (e.g., splitting prep vs. transit timestamps in future logging).
4. **Strengthen Data Capture Governance**: Add mandatory range validation (`1.0–5.0`) on rating ingestion, block negative/zero (`<= 0`) or impossible (`> 180 min`) telemetry spikes at the API layer, and capture `prep_time_min` and `rider_wait_time_min` to separate kitchen vs. transport delays.
