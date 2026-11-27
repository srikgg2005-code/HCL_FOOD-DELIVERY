"""
Generate a realistic synthetic Food Delivery dataset for the project:
'Food Delivery Analysis - Travel, Transport and Food'

NOTE: This is a synthetic dataset created solely for educational and portfolio
demonstration purposes. It does not represent real-world proprietary data.
"""

from pathlib import Path
import numpy as np
import pandas as pd

RANDOM_SEED = 42


def build_restaurants() -> list[dict]:
    """Return metadata for 25 synthetic restaurants across 5 Indian cities."""
    return [
        # Bengaluru
        {"restaurant_id": "REST-001", "restaurant_name": "Spice Garden Kitchen", "city": "Bengaluru", "food_category": "North Indian", "base_rating": 4.7, "delay_bias": -2.0, "avg_price": 460},
        {"restaurant_id": "REST-002", "restaurant_name": "Dosa Plaza Express", "city": "Bengaluru", "food_category": "South Indian", "base_rating": 4.6, "delay_bias": -1.5, "avg_price": 260},
        {"restaurant_id": "REST-003", "restaurant_name": "Wok Street Asia", "city": "Bengaluru", "food_category": "Chinese", "base_rating": 4.2, "delay_bias": 4.0, "avg_price": 410},
        {"restaurant_id": "REST-004", "restaurant_name": "Burger Craft Co.", "city": "Bengaluru", "food_category": "Fast Food", "base_rating": 3.5, "delay_bias": 13.0, "avg_price": 330},
        {"restaurant_id": "REST-005", "restaurant_name": "Green Leaf Bowls", "city": "Bengaluru", "food_category": "Desserts & Beverages", "base_rating": 4.5, "delay_bias": 0.0, "avg_price": 290},
        # Mumbai
        {"restaurant_id": "REST-006", "restaurant_name": "Urban Tandoor", "city": "Mumbai", "food_category": "North Indian", "base_rating": 4.6, "delay_bias": -1.0, "avg_price": 520},
        {"restaurant_id": "REST-007", "restaurant_name": "Bella Napoli Pizza", "city": "Mumbai", "food_category": "Italian", "base_rating": 4.4, "delay_bias": 2.5, "avg_price": 580},
        {"restaurant_id": "REST-008", "restaurant_name": "Coastal Spice", "city": "Mumbai", "food_category": "South Indian", "base_rating": 4.1, "delay_bias": 5.0, "avg_price": 430},
        {"restaurant_id": "REST-009", "restaurant_name": "Momo Junction", "city": "Mumbai", "food_category": "Fast Food", "base_rating": 3.4, "delay_bias": 15.0, "avg_price": 240},
        {"restaurant_id": "REST-010", "restaurant_name": "Sweet Cravings Bakery", "city": "Mumbai", "food_category": "Desserts & Beverages", "base_rating": 4.8, "delay_bias": -3.0, "avg_price": 310},
        # Delhi
        {"restaurant_id": "REST-011", "restaurant_name": "Royal Mughlai Darbar", "city": "Delhi", "food_category": "North Indian", "base_rating": 4.7, "delay_bias": -2.0, "avg_price": 550},
        {"restaurant_id": "REST-012", "restaurant_name": "Punjabi Dhaba Express", "city": "Delhi", "food_category": "North Indian", "base_rating": 4.3, "delay_bias": 3.0, "avg_price": 390},
        {"restaurant_id": "REST-013", "restaurant_name": "Dragonfly Kitchen", "city": "Delhi", "food_category": "Chinese", "base_rating": 3.9, "delay_bias": 7.5, "avg_price": 420},
        {"restaurant_id": "REST-014", "restaurant_name": "The Pasta Bowl", "city": "Delhi", "food_category": "Italian", "base_rating": 4.5, "delay_bias": 0.5, "avg_price": 510},
        {"restaurant_id": "REST-015", "restaurant_name": "Kebab Factory", "city": "Delhi", "food_category": "Fast Food", "base_rating": 3.6, "delay_bias": 11.5, "avg_price": 360},
        # Hyderabad
        {"restaurant_id": "REST-016", "restaurant_name": "Hyderabadi Zaika", "city": "Hyderabad", "food_category": "North Indian", "base_rating": 4.8, "delay_bias": -3.5, "avg_price": 440},
        {"restaurant_id": "REST-017", "restaurant_name": "Biryani Blues House", "city": "Hyderabad", "food_category": "South Indian", "base_rating": 4.6, "delay_bias": -1.0, "avg_price": 400},
        {"restaurant_id": "REST-018", "restaurant_name": "Chettinad Mess", "city": "Hyderabad", "food_category": "South Indian", "base_rating": 4.2, "delay_bias": 2.0, "avg_price": 280},
        {"restaurant_id": "REST-019", "restaurant_name": "Noodle & Wok Express", "city": "Hyderabad", "food_category": "Chinese", "base_rating": 3.7, "delay_bias": 9.5, "avg_price": 350},
        {"restaurant_id": "REST-020", "restaurant_name": "Chai & Snacks Hub", "city": "Hyderabad", "food_category": "Desserts & Beverages", "base_rating": 4.4, "delay_bias": 1.0, "avg_price": 190},
        # Pune
        {"restaurant_id": "REST-021", "restaurant_name": "Saffron Curry Point", "city": "Pune", "food_category": "North Indian", "base_rating": 4.5, "delay_bias": -0.5, "avg_price": 410},
        {"restaurant_id": "REST-022", "restaurant_name": "Crust & Crumb", "city": "Pune", "food_category": "Italian", "base_rating": 4.4, "delay_bias": 1.5, "avg_price": 490},
        {"restaurant_id": "REST-023", "restaurant_name": "Madras Cafe", "city": "Pune", "food_category": "South Indian", "base_rating": 4.6, "delay_bias": -2.0, "avg_price": 230},
        {"restaurant_id": "REST-024", "restaurant_name": "Taco Fiesta", "city": "Pune", "food_category": "Fast Food", "base_rating": 3.8, "delay_bias": 8.0, "avg_price": 340},
        {"restaurant_id": "REST-025", "restaurant_name": "Tandoori Flames", "city": "Pune", "food_category": "North Indian", "base_rating": 4.0, "delay_bias": 6.0, "avg_price": 450},
    ]


def generate_raw_dataset(output_path: Path, n_orders: int = 1500) -> pd.DataFrame:
    """Generate synthetic raw food delivery dataset with realistic anomalies."""
    rng = np.random.default_rng(RANDOM_SEED)
    restaurants = build_restaurants()
    rest_weights = np.array([
        1.4, 1.3, 1.0, 0.8, 1.1,
        1.3, 1.1, 1.0, 0.85, 1.35,
        1.45, 1.1, 0.9, 1.1, 0.85,
        1.5, 1.35, 1.0, 0.8, 1.05,
        1.2, 1.1, 1.25, 0.85, 0.95,
    ])
    rest_weights = rest_weights / rest_weights.sum()

    partners = [
        "SwiftBite Fleet",
        "MetroDash Express",
        "QuickWheel Logistics",
        "UrbanRider Co.",
        "ZipRoute Partners",
        "FlashDrop Delivery",
    ]
    partner_bias = {
        "SwiftBite Fleet": -4.0,
        "MetroDash Express": -1.5,
        "QuickWheel Logistics": 4.5,
        "UrbanRider Co.": 0.5,
        "ZipRoute Partners": 6.0,
        "FlashDrop Delivery": -3.0,
    }
    city_traffic_bias = {
        "Bengaluru": 3.5,
        "Mumbai": 2.5,
        "Delhi": 1.0,
        "Hyderabad": -2.5,
        "Pune": -1.5,
    }

    # Customers mapped primarily to cities
    customer_ids = [f"CUST-{1001 + i}" for i in range(150)]
    cities_list = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"]
    cust_city = {cid: cities_list[i % len(cities_list)] for i, cid in enumerate(customer_ids)}

    # Date distribution across 2025 with higher volume in Oct-Dec & weekends
    all_dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    date_weights = np.array([
        (1.25 if d.day_of_week >= 4 else 0.95) * (1.20 if d.month in (10, 11, 12) else 1.0)
        for d in all_dates
    ])
    date_weights /= date_weights.sum()

    rows = []
    for i in range(n_orders):
        order_id = f"ORD-{10001 + i}"
        rest = restaurants[rng.choice(len(restaurants), p=rest_weights)]
        city = rest["city"]

        # Pick customer mostly from same city
        city_customers = [c for c, ct in cust_city.items() if ct == city]
        customer_id = rng.choice(city_customers)
        order_date = pd.Timestamp(rng.choice(all_dates, p=date_weights))
        partner = rng.choice(partners)

        distance = float(np.round(np.clip(rng.gamma(shape=2.6, scale=1.8) + 0.6, 0.8, 15.0), 2))
        est_delivery = int(np.round(18 + 2.4 * distance + rng.normal(0, 1.5)))
        est_delivery = max(20, min(est_delivery, 55))

        # Delivery time includes restaurant prep bias, city traffic, partner bias, weekend rush
        weekend_rush = 2.5 if order_date.day_of_week >= 4 else -1.5
        noise = rng.normal(0, 5.5)
        delivery_time = int(np.round(
            est_delivery
            + rest["delay_bias"]
            + city_traffic_bias[city]
            + partner_bias[partner]
            + weekend_rush
            + noise
        ))
        delivery_time = max(14, delivery_time)

        # Realistic order amount around restaurant average price
        order_amount = float(np.round(max(120.0, rng.normal(rest["avg_price"], rest["avg_price"] * 0.28)), 2))

        delay_diff = delivery_time - est_delivery
        delivery_status = "Delayed" if delay_diff > 0 else "On Time"

        # Rating inversely impacted by delivery delay
        delay_penalty = 0.0
        if delay_diff > 20:
            delay_penalty = 0.85
        elif delay_diff > 10:
            delay_penalty = 0.45
        elif delay_diff > 3:
            delay_penalty = 0.15

        raw_rating = rest["base_rating"] - delay_penalty + rng.normal(0, 0.28)
        rating = float(np.round(np.clip(raw_rating, 1.0, 5.0), 1))

        rows.append({
            "Order ID": order_id,
            "Restaurant ID": rest["restaurant_id"],
            "Restaurant Name": rest["restaurant_name"],
            "Customer ID": customer_id,
            "Order Date": order_date.strftime("%Y-%m-%d"),
            "Food Category": rest["food_category"],
            "Order Amount": order_amount,
            "Delivery Time": delivery_time,
            "Restaurant Rating": rating,
            "Delivery Partner": partner,
            "Delivery Status": delivery_status,
            "City": city,
            "Distance": distance,
            "Estimated Delivery Time": est_delivery,
        })

    df = pd.DataFrame(rows)

    # Convert Restaurant Rating to object to allow realistic messy raw tokens
    df["Restaurant Rating"] = df["Restaurant Rating"].astype(object)

    # 1. Inject genuine severe delay outliers (28 rows: 74 to 112 mins for high-distance/delayed orders)
    severe_idx = rng.choice(df.index, size=28, replace=False)
    for idx in severe_idx:
        dist_val = max(float(df.loc[idx, "Distance"]), 8.5)
        df.loc[idx, "Distance"] = round(dist_val, 2)
        severe_time = int(rng.integers(74, 113))
        df.loc[idx, "Delivery Time"] = severe_time
        df.loc[idx, "Delivery Status"] = "Delayed"
        df.loc[idx, "Restaurant Rating"] = round(float(np.clip(rng.uniform(1.8, 3.2), 1.0, 5.0)), 1)

    # 2. Inject corrupted / impossible delivery time outliers (6 rows)
    available_idx = np.setdiff1d(df.index, severe_idx)
    corrupt_idx = rng.choice(available_idx, size=6, replace=False)
    corrupt_values = [-15, -5, 0, 295, 360, 420]
    for idx, val in zip(corrupt_idx, corrupt_values):
        df.loc[idx, "Delivery Time"] = val

    # 3. Inject missing ratings (75 rows: NaN or "Not given")
    avail_rating_idx = np.setdiff1d(df.index, np.concatenate([severe_idx, corrupt_idx]))
    missing_rating_idx = rng.choice(avail_rating_idx, size=75, replace=False)
    for j, idx in enumerate(missing_rating_idx):
        df.loc[idx, "Restaurant Rating"] = "Not given" if j % 3 == 0 else np.nan

    # 4. Inject invalid out-of-range ratings (18 rows)
    avail_invalid_idx = np.setdiff1d(avail_rating_idx, missing_rating_idx)
    invalid_rating_idx = rng.choice(avail_invalid_idx, size=18, replace=False)
    invalid_vals = [-1.0, 0.0, 5.8, 6.5, 9.9, "Invalid"]
    for j, idx in enumerate(invalid_rating_idx):
        df.loc[idx, "Restaurant Rating"] = invalid_vals[j % len(invalid_vals)]

    # 5. Inject missing values in Delivery Partner (16), Distance (18), Order Amount (12)
    miss_partner_idx = rng.choice(df.index, size=16, replace=False)
    df.loc[miss_partner_idx, "Delivery Partner"] = np.nan

    miss_dist_idx = rng.choice(np.setdiff1d(df.index, severe_idx), size=18, replace=False)
    df.loc[miss_dist_idx, "Distance"] = np.nan

    miss_amt_idx = rng.choice(df.index, size=12, replace=False)
    df.loc[miss_amt_idx, "Order Amount"] = np.nan

    # 6. Inject 35 duplicate order rows (25 exact + 10 slight whitespace variations)
    dup_source_idx = rng.choice(df.index, size=35, replace=False)
    dup_rows = df.loc[dup_source_idx].copy()
    df_raw = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle raw rows slightly while keeping reproducible order
    df_raw = df_raw.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_raw.to_csv(output_path, index=False)
    return df_raw


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "food_delivery.csv"
    df_out = generate_raw_dataset(raw_path)
    print(f"Generated synthetic raw dataset at: {raw_path}")
    print(f"Shape: {df_out.shape}")
