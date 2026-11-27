"""
Export normalized Star Schema CSVs for Power BI Desktop import (powerbi/data_model/)
and render 4 data-driven sample dashboard page previews (powerbi/screenshots/)
computed directly from the cleaned dataset.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def export_star_schema_csvs(cleaned_csv: Path, metrics_csv: Path, out_dir: Path) -> None:
    """Export normalized Star Schema tables matching Oracle DDL."""
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(cleaned_csv)
    df["order_dt"] = pd.to_datetime(df["order_date"])

    dim_restaurants = (
        df[["restaurant_id", "restaurant_name", "food_category", "city"]]
        .drop_duplicates()
        .sort_values("restaurant_id")
    )
    dim_customers = (
        df.groupby("customer_id", as_index=False)["city"]
        .min()
        .rename(columns={"city": "primary_city"})
        .sort_values("customer_id")
    )
    partners = sorted(df["delivery_partner"].unique())
    dim_partners = pd.DataFrame({
        "partner_id": [f"PART-{i+1:02d}" for i in range(len(partners))],
        "partner_name": partners,
    })

    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    dim_date = pd.DataFrame({
        "date_key": dates.strftime("%Y%m%d").astype(int),
        "full_date": dates.strftime("%Y-%m-%d"),
        "year_num": dates.year,
        "quarter_num": dates.quarter,
        "month_num": dates.month,
        "month_name": dates.strftime("%B"),
        "year_month": dates.strftime("%Y-%m"),
        "day_of_month": dates.day,
        "day_name": dates.strftime("%A"),
        "is_weekend": (dates.day_of_week >= 5).astype(int),
    })

    df = df.merge(dim_partners, left_on="delivery_partner", right_on="partner_name", how="left")
    df["date_key"] = df["order_dt"].dt.strftime("%Y%m%d").astype(int)

    fact_orders = df[[
        "order_id", "restaurant_id", "customer_id", "partner_id", "date_key",
        "order_date", "order_amount", "delivery_time", "estimated_delivery_time",
        "delay_minutes", "restaurant_rating", "delivery_status", "distance_km",
        "is_delayed", "is_delivery_outlier", "rating_status", "raw_delivery_time_note",
    ]]

    dim_restaurants.to_csv(out_dir / "dim_restaurants.csv", index=False)
    dim_customers.to_csv(out_dir / "dim_customers.csv", index=False)
    dim_partners.to_csv(out_dir / "dim_delivery_partners.csv", index=False)
    dim_date.to_csv(out_dir / "dim_date.csv", index=False)
    fact_orders.to_csv(out_dir / "fact_orders.csv", index=False)
    pd.read_csv(metrics_csv).to_csv(out_dir / "data_quality_summary.csv", index=False)


def draw_kpi_card(fig, rect, title, value, subtitle, accent="#1D4ED8"):
    ax = fig.add_axes(rect)
    ax.axis("off")
    card = FancyBboxPatch((0.02, 0.05), 0.96, 0.90, boxstyle="round,pad=0.02,rounding_size=0.06",
                          facecolor="white", edgecolor="#CBD5E1", linewidth=1.2)
    ax.add_patch(card)
    bar = FancyBboxPatch((0.02, 0.85), 0.96, 0.10, boxstyle="round,pad=0.01,rounding_size=0.03",
                         facecolor=accent, edgecolor=accent)
    ax.add_patch(bar)
    ax.text(0.08, 0.67, title, fontsize=10, color="#475569", fontweight="bold")
    ax.text(0.08, 0.36, value, fontsize=18, color="#0F172A", fontweight="bold")
    ax.text(0.08, 0.14, subtitle, fontsize=8.5, color="#64748B")


def render_dashboard_previews(cleaned_csv: Path, metrics_csv: Path, shots_dir: Path) -> None:
    """Render 4 Power BI-style dashboard page mockups from actual cleaned data."""
    shots_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(cleaned_csv)
    df["order_dt"] = pd.to_datetime(df["order_date"])
    df["year_month"] = df["order_dt"].dt.to_period("M").astype(str)
    dq = pd.read_csv(metrics_csv)

    total_orders = len(df)
    total_rev = df["order_amount"].sum()
    avg_del = df["delivery_time"].mean()
    avg_rat = df["restaurant_rating"].mean()
    delayed = int(df["is_delayed"].sum())
    delay_pct = delayed / total_orders * 100

    # --- PAGE 1: EXECUTIVE OVERVIEW ---
    fig = plt.figure(figsize=(15, 8.8), facecolor="#F1F5F9")
    fig.text(0.03, 0.95, "Food Delivery Analysis — Page 1: Executive Overview (Sample Preview)",
             fontsize=16, fontweight="bold", color="#0F172A")
    fig.text(0.03, 0.92, "Slicers: Date (2025) | City (All) | Restaurant (All) | Food Category (All) | Delivery Status (All)",
             fontsize=9.5, color="#475569")

    draw_kpi_card(fig, [0.03, 0.75, 0.18, 0.14], "Total Orders", f"{total_orders:,}", "Unique cleaned orders", "#1D4ED8")
    draw_kpi_card(fig, [0.22, 0.75, 0.18, 0.14], "Total Revenue", f"INR {total_rev:,.0f}", f"Avg Order: INR {total_rev/total_orders:,.0f}", "#0F766E")
    draw_kpi_card(fig, [0.41, 0.75, 0.18, 0.14], "Avg Delivery Time", f"{avg_del:.1f} min", f"Est: {df['estimated_delivery_time'].mean():.1f} min", "#4F46E5")
    draw_kpi_card(fig, [0.60, 0.75, 0.18, 0.14], "Avg Rating", f"{avg_rat:.2f} / 5.0", f"Rated: {df['restaurant_rating'].notna().sum():,}", "#D97706")
    draw_kpi_card(fig, [0.79, 0.75, 0.18, 0.14], "Delayed Orders", f"{delayed:,}", f"Delay Rate: {delay_pct:.1f}%", "#DC2626")

    ax1 = fig.add_axes([0.04, 0.10, 0.54, 0.58], facecolor="white")
    monthly = df.groupby("year_month", as_index=False).agg(orders=("order_id", "count"), delayed=("is_delayed", "sum"))
    x = np.arange(len(monthly))
    ax1.bar(x - 0.18, monthly["orders"], width=0.36, color="#1D4ED8", label="Total Orders")
    ax1.bar(x + 0.18, monthly["delayed"], width=0.36, color="#EF4444", label="Delayed Orders")
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly["year_month"], rotation=35, fontsize=8)
    ax1.set_title("Monthly Order Trend vs Delayed Orders", fontweight="bold")
    ax1.legend()

    ax2 = fig.add_axes([0.63, 0.41, 0.34, 0.27], facecolor="white")
    status_counts = df["delivery_status"].value_counts()
    ax2.pie(status_counts.values, labels=status_counts.index, autopct="%1.1f%%",
            colors=["#0F766E", "#DC2626"], wedgeprops={"width": 0.45})
    ax2.set_title("On-Time vs Delayed Share", fontweight="bold")

    ax3 = fig.add_axes([0.65, 0.10, 0.32, 0.24], facecolor="white")
    cat_rev = df.groupby("food_category")["order_amount"].sum().sort_values()
    ax3.barh(cat_rev.index, cat_rev.values / 1000, color="#4F46E5")
    ax3.set_xlabel("Revenue (INR Thousands)")
    ax3.set_title("Revenue by Food Category", fontweight="bold")

    fig.savefig(shots_dir / "page1_executive_overview.png", dpi=130)
    plt.close(fig)

    # --- PAGE 2: RESTAURANT PERFORMANCE ---
    rest = (
        df.groupby(["restaurant_name", "city"], as_index=False)
        .agg(orders=("order_id", "count"), avg_rating=("restaurant_rating", "mean"), avg_del=("delivery_time", "mean"), rev=("order_amount", "sum"))
    )
    top10 = rest.sort_values(["avg_rating", "orders", "avg_del"], ascending=[False, False, True]).head(10)

    fig = plt.figure(figsize=(15, 8.8), facecolor="#F1F5F9")
    fig.text(0.03, 0.95, "Food Delivery Analysis — Page 2: Restaurant Performance (Sample Preview)",
             fontsize=16, fontweight="bold", color="#0F172A")

    ax1 = fig.add_axes([0.16, 0.50, 0.36, 0.38], facecolor="white")
    t_plot = top10.sort_values("avg_rating")
    ax1.barh(t_plot["restaurant_name"], t_plot["avg_rating"], color="#0F766E")
    ax1.set_xlim(3.8, 5.0)
    ax1.set_title("Top 10 Restaurants by Average Rating", fontweight="bold")

    ax2 = fig.add_axes([0.58, 0.50, 0.38, 0.38], facecolor="white")
    slow10 = rest.sort_values("avg_del", ascending=False).head(10).sort_values("avg_del")
    ax2.barh(slow10["restaurant_name"], slow10["avg_del"], color="#DC2626")
    ax2.axvline(avg_del, color="#0F172A", linestyle="--", label=f"Overall Avg ({avg_del:.1f}m)")
    ax2.set_title("Top 10 Highest Avg Delivery Time Restaurants", fontweight="bold")
    ax2.legend()

    ax3 = fig.add_axes([0.04, 0.06, 0.92, 0.36], facecolor="white")
    ax3.axis("off")
    ax3.set_title("Top 10 Restaurant Ranking Table", fontweight="bold", loc="left")
    tbl_data = [
        [i + 1, r["restaurant_name"], r["city"], int(r["orders"]), f"{r['avg_rating']:.2f}", f"{r['avg_del']:.1f} min", f"INR {r['rev']:,.0f}"]
        for i, (_, r) in enumerate(top10.iterrows())
    ]
    tbl = ax3.table(
        cellText=tbl_data,
        colLabels=["Rank", "Restaurant", "City", "Orders", "Avg Rating", "Avg Delivery", "Revenue"],
        loc="center", cellLoc="center"
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.45)

    fig.savefig(shots_dir / "page2_restaurant_performance.png", dpi=130)
    plt.close(fig)

    # --- PAGE 3: DELIVERY ANALYSIS ---
    fig = plt.figure(figsize=(15, 8.8), facecolor="#F1F5F9")
    fig.text(0.03, 0.95, "Food Delivery Analysis — Page 3: Delivery Analysis (Sample Preview)",
             fontsize=16, fontweight="bold", color="#0F172A")

    ax1 = fig.add_axes([0.05, 0.53, 0.42, 0.35], facecolor="white")
    ax1.hist(df["delivery_time"], bins=24, color="#2563EB", edgecolor="white")
    ax1.set_title("Delivery Time Distribution (Minutes)", fontweight="bold")
    ax1.set_xlabel("Delivery Time (min)")

    ax2 = fig.add_axes([0.54, 0.53, 0.42, 0.35], facecolor="white")
    ax2.scatter(rest["avg_del"], rest["avg_rating"], s=rest["orders"] * 2.5, alpha=0.75, color="#0F766E")
    ax2.set_title("Restaurant Avg Delivery Time vs Avg Rating", fontweight="bold")
    ax2.set_xlabel("Avg Delivery Time (min)")
    ax2.set_ylabel("Avg Rating")

    ax3 = fig.add_axes([0.15, 0.08, 0.32, 0.35], facecolor="white")
    p_perf = df.groupby("delivery_partner")["is_delayed"].mean().sort_values() * 100
    ax3.barh(p_perf.index, p_perf.values, color="#EA580C")
    ax3.set_title("Delay Rate (%) by Delivery Partner", fontweight="bold")
    ax3.set_xlabel("Delay Rate (%)")

    ax4 = fig.add_axes([0.54, 0.08, 0.42, 0.35], facecolor="white")
    c_perf = df.groupby("city").agg(avg_del=("delivery_time", "mean"), delay_pct=("is_delayed", lambda s: s.mean() * 100))
    ax4.bar(c_perf.index, c_perf["delay_pct"], color="#B91C1C")
    ax4.set_title("City-wise Delay Rate (%)", fontweight="bold")
    ax4.set_ylabel("Delay Rate (%)")

    fig.savefig(shots_dir / "page3_delivery_analysis.png", dpi=130)
    plt.close(fig)

    # --- PAGE 4: DATA QUALITY ---
    fig = plt.figure(figsize=(15, 8.8), facecolor="#F1F5F9")
    fig.text(0.03, 0.95, "Food Delivery Analysis — Page 4: Data Quality & Governance (Sample Preview)",
             fontsize=16, fontweight="bold", color="#0F172A")

    m_map = dict(zip(dq["metric_name"], dq["metric_value"]))
    draw_kpi_card(fig, [0.03, 0.74, 0.22, 0.14], "Raw Records", f"{m_map['Raw Records Loaded']:,}", "Before deduplication", "#1E293B")
    draw_kpi_card(fig, [0.27, 0.74, 0.22, 0.14], "Duplicates Removed", f"{m_map['Duplicate Orders Removed']:,}", "Kept first order_id", "#D97706")
    draw_kpi_card(fig, [0.51, 0.74, 0.22, 0.14], "Missing Ratings (NULL)", f"{m_map['Missing Ratings (Cleaned Dataset)']:,}", "Preserved unbiased averages", "#DC2626")
    draw_kpi_card(fig, [0.75, 0.74, 0.22, 0.14], "Retained IQR Outliers", f"{m_map['Genuine Severe Delay Outliers Retained']:,}", "Flagged for delay analysis", "#0F766E")

    ax1 = fig.add_axes([0.24, 0.10, 0.38, 0.56], facecolor="white")
    dq_sub = dq.iloc[2:12].iloc[::-1]
    ax1.barh(dq_sub["metric_name"], dq_sub["metric_value"], color="#3B82F6")
    ax1.set_title("Data Quality Audit Counts", fontweight="bold")

    ax2 = fig.add_axes([0.67, 0.18, 0.30, 0.44], facecolor="white")
    r_stat = df["rating_status"].value_counts()
    ax2.pie(r_stat.values, labels=r_stat.index, autopct="%1.1f%%",
            colors=["#10B981", "#F59E0B", "#EF4444"], wedgeprops={"width": 0.45})
    ax2.set_title("Rating Status Breakdown", fontweight="bold")

    fig.savefig(shots_dir / "page4_data_quality.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    cleaned = root / "data" / "processed" / "food_delivery_cleaned.csv"
    metrics = root / "data" / "processed" / "data_quality_metrics.csv"
    export_star_schema_csvs(cleaned, metrics, root / "powerbi" / "data_model")
    render_dashboard_previews(cleaned, metrics, root / "powerbi" / "screenshots")
    print("Exported Power BI star-schema CSVs and 4 dashboard preview screenshots.")
