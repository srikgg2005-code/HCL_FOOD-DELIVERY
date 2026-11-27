"""
Exploratory Data Analysis (EDA) for Food Delivery Analysis.

Generates summary statistics, Top 10 restaurant rankings, correlation metrics,
and publication-quality Matplotlib/Seaborn charts saved under docs/charts/.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def run_eda(cleaned_path: Path, charts_dir: Path) -> dict:
    """Run full EDA on the cleaned dataset and save visualization charts."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    plt.rcParams.update({"figure.dpi": 130, "savefig.bbox": "tight"})

    df = pd.read_csv(cleaned_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    # Core KPIs
    total_orders = len(df)
    total_revenue = float(df["order_amount"].sum())
    avg_delivery = float(df["delivery_time"].mean())
    avg_rating = float(df["restaurant_rating"].mean())
    delayed_orders = int(df["is_delayed"].sum())
    delay_rate = delayed_orders / total_orders * 100.0

    # Restaurant performance summary
    rest_summary = (
        df.groupby(["restaurant_id", "restaurant_name", "city", "food_category"], as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("order_amount", "sum"),
            avg_delivery_time=("delivery_time", "mean"),
            avg_rating=("restaurant_rating", "mean"),
            delayed_orders=("is_delayed", "sum"),
        )
    )
    rest_summary["delay_rate_pct"] = (rest_summary["delayed_orders"] / rest_summary["total_orders"] * 100).round(2)
    rest_summary["avg_delivery_time"] = rest_summary["avg_delivery_time"].round(2)
    rest_summary["avg_rating"] = rest_summary["avg_rating"].round(2)
    rest_summary["total_revenue"] = rest_summary["total_revenue"].round(2)

    top_10_restaurants = (
        rest_summary.sort_values(
            by=["avg_rating", "total_orders", "avg_delivery_time"],
            ascending=[False, False, True],
        )
        .head(10)
        .reset_index(drop=True)
    )
    top_10_restaurants["rank"] = top_10_restaurants.index + 1

    # Correlation between delivery time / delay and rating (valid ratings only)
    rated_df = df.dropna(subset=["restaurant_rating"])
    corr_delivery_rating = float(rated_df["delivery_time"].corr(rated_df["restaurant_rating"]))
    corr_delay_rating = float(rated_df["delay_minutes"].corr(rated_df["restaurant_rating"]))

    # 1. Chart: Delivery Time Distribution with IQR Upper Fence
    q1 = df["delivery_time"].quantile(0.25)
    q3 = df["delivery_time"].quantile(0.75)
    upper_fence = q3 + 1.5 * (q3 - q1)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(df["delivery_time"], bins=30, kde=True, color="#2563EB", ax=ax)
    ax.axvline(avg_delivery, color="#10B981", linestyle="--", linewidth=2, label=f"Mean: {avg_delivery:.1f} min")
    ax.axvline(upper_fence, color="#EF4444", linestyle=":", linewidth=2, label=f"IQR Upper Fence: {upper_fence:.1f} min")
    ax.set_title("Delivery Time Distribution (Cleaned Dataset)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Delivery Time (minutes)")
    ax.set_ylabel("Order Count")
    ax.legend()
    fig.savefig(charts_dir / "01_delivery_time_distribution.png")
    plt.close(fig)

    # 2. Chart: Top 10 Restaurants by Rating & Order Count
    fig, ax = plt.subplots(figsize=(10, 6))
    plot_top = top_10_restaurants.sort_values("avg_rating", ascending=True)
    bars = ax.barh(plot_top["restaurant_name"], plot_top["avg_rating"], color="#0F766E")
    ax.set_xlim(3.5, 5.1)
    ax.set_title("Top 10 Restaurants by Average Rating and Order Volume", fontsize=13, fontweight="bold")
    ax.set_xlabel("Average Rating (1.0 - 5.0)")
    for bar, (_, row) in zip(bars, plot_top.iterrows()):
        ax.text(
            bar.get_width() + 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{row['avg_rating']:.2f} ({int(row['total_orders'])} orders)",
            va="center",
            fontsize=9,
        )
    fig.savefig(charts_dir / "02_top10_restaurants.png")
    plt.close(fig)

    # 3. Chart: Delivery Time vs Restaurant Rating (Scatter + Trendline)
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.regplot(
        data=rated_df,
        x="delivery_time",
        y="restaurant_rating",
        scatter_kws={"alpha": 0.35, "s": 25, "color": "#3B82F6"},
        line_kws={"color": "#DC2626", "linewidth": 2},
        ax=ax,
    )
    ax.set_title(
        f"Delivery Time vs. Restaurant Rating (Pearson r = {corr_delivery_rating:.3f})",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xlabel("Delivery Time (minutes)")
    ax.set_ylabel("Restaurant Rating")
    fig.savefig(charts_dir / "03_rating_vs_delivery_time.png")
    plt.close(fig)

    # 4. Chart: City-wise Delivery Performance & Delay Rate
    city_perf = (
        df.groupby("city", as_index=False)
        .agg(
            avg_delivery_time=("delivery_time", "mean"),
            delay_rate=("is_delayed", lambda s: s.mean() * 100),
            orders=("order_id", "count"),
        )
        .sort_values("avg_delivery_time", ascending=False)
    )
    fig, ax1 = plt.subplots(figsize=(9, 5))
    sns.barplot(data=city_perf, x="city", y="avg_delivery_time", color="#4F46E5", ax=ax1)
    ax1.set_ylabel("Average Delivery Time (min)", color="#4F46E5")
    ax1.set_xlabel("City")
    ax1.set_title("City-wise Average Delivery Time and Delay Rate", fontsize=13, fontweight="bold")
    ax2 = ax1.twinx()
    ax2.plot(city_perf["city"], city_perf["delay_rate"], color="#F59E0B", marker="o", linewidth=2.5, label="Delay Rate (%)")
    ax2.set_ylabel("Delay Rate (%)", color="#B45309")
    ax2.grid(False)
    fig.savefig(charts_dir / "04_city_delivery_performance.png")
    plt.close(fig)

    # 5. Chart: Monthly Order Trend & Delayed Orders
    monthly = (
        df.groupby("order_month", as_index=False)
        .agg(total_orders=("order_id", "count"), delayed_orders=("is_delayed", "sum"))
        .sort_values("order_month")
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly["order_month"], monthly["total_orders"], marker="o", linewidth=2.2, color="#1D4ED8", label="Total Orders")
    ax.plot(monthly["order_month"], monthly["delayed_orders"], marker="s", linewidth=2.2, color="#EF4444", label="Delayed Orders")
    ax.set_title("Monthly Order Volume vs. Delayed Orders (2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Orders")
    plt.xticks(rotation=45)
    ax.legend()
    fig.savefig(charts_dir / "05_monthly_order_trend.png")
    plt.close(fig)

    # 6. Chart: Delivery Partner Performance (Avg Delay Minutes)
    partner_perf = (
        df.groupby("delivery_partner", as_index=False)
        .agg(
            avg_delivery_time=("delivery_time", "mean"),
            avg_delay_min=("delay_minutes", "mean"),
            delay_rate=("is_delayed", lambda s: s.mean() * 100),
            orders=("order_id", "count"),
        )
        .sort_values("delay_rate", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=partner_perf, x="delay_rate", y="delivery_partner", color="#EA580C", ax=ax)
    ax.set_title("Delivery Delay Rate (%) by Delivery Partner", fontsize=13, fontweight="bold")
    ax.set_xlabel("Delay Rate (%)")
    ax.set_ylabel("Delivery Partner")
    fig.savefig(charts_dir / "06_partner_delay_rate.png")
    plt.close(fig)

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "avg_delivery_time": round(avg_delivery, 2),
        "avg_rating": round(avg_rating, 2),
        "delayed_orders": delayed_orders,
        "delay_rate_pct": round(delay_rate, 2),
        "corr_delivery_rating": round(corr_delivery_rating, 4),
        "corr_delay_rating": round(corr_delay_rating, 4),
        "top_10_restaurants": top_10_restaurants,
        "rest_summary": rest_summary,
        "city_perf": city_perf,
        "partner_perf": partner_perf,
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    results = run_eda(
        cleaned_path=root / "data" / "processed" / "food_delivery_cleaned.csv",
        charts_dir=root / "docs" / "charts",
    )
    print(f"Total Orders: {results['total_orders']}")
    print(f"Total Revenue: {results['total_revenue']:,.2f}")
    print(f"Avg Delivery Time: {results['avg_delivery_time']} min")
    print(f"Avg Rating: {results['avg_rating']}")
    print(f"Delayed Orders: {results['delayed_orders']} ({results['delay_rate_pct']}%)")
    print(f"Correlation (delivery_time vs rating): {results['corr_delivery_rating']}")
    print("\nTop 10 Restaurants:")
    print(results["top_10_restaurants"][["rank", "restaurant_name", "city", "avg_rating", "total_orders", "avg_delivery_time"]].to_string(index=False))
