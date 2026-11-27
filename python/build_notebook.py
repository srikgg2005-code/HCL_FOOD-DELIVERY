"""
Build the Jupyter Notebook `notebooks/food_delivery_analysis.ipynb` cleanly
using nbformat so it covers all 10 required cleaning & EDA steps with charts.
"""

from pathlib import Path
import nbformat as nbf


def build_notebook(nb_path: Path) -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Food Delivery Analysis — Travel, Transport and Food\n\n"
            "## Objective\n"
            "Analyze synthetic food delivery operations data (`data/raw/food_delivery.csv`) to evaluate:\n"
            "- Restaurant performance and customer ratings\n"
            "- Average delivery times and delay patterns\n"
            "- Top 10 restaurants by rating and order volume\n"
            "- Correlation between delivery time and restaurant ratings\n"
            "- Data-quality anomalies (duplicates, missing values, invalid ratings, IQR delivery outliers)\n\n"
            "> **Note on Dataset**: This dataset was reproducibly generated via `python/generate_dataset.py` (seed `42`) as a synthetic dataset modeling realistic food delivery operations. It is not claimed to be real-world proprietary data."
        ),
        nbf.v4.new_code_cell(
            "import sys\n"
            "from pathlib import Path\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n\n"
            "PROJECT_ROOT = Path('..').resolve()\n"
            "sys.path.append(str(PROJECT_ROOT / 'python'))\n\n"
            "sns.set_theme(style='whitegrid', palette='deep')\n"
            "pd.set_option('display.max_columns', 20)\n"
            "print('Project Root:', PROJECT_ROOT)"
        ),
        nbf.v4.new_markdown_cell("## Step 1 & 2: Load and Inspect Raw Dataset & Missing Values"),
        nbf.v4.new_code_cell(
            "raw_path = PROJECT_ROOT / 'data' / 'raw' / 'food_delivery.csv'\n"
            "df_raw = pd.read_csv(raw_path, dtype={'Restaurant Rating': object})\n"
            "print(f'Raw Shape: {df_raw.shape}')\n"
            "display(df_raw.head())\n"
            "print('\\nMissing values (NaN) per raw column:')\n"
            "print(df_raw.isna().sum())"
        ),
        nbf.v4.new_markdown_cell("## Step 3 & 4: Detect Duplicate Orders and Invalid/Missing Ratings"),
        nbf.v4.new_code_cell(
            "dup_count = df_raw.duplicated(subset=['Order ID'], keep='first').sum()\n"
            "print(f'Duplicate Order ID rows found: {dup_count}')\n\n"
            "rating_str = df_raw['Restaurant Rating'].astype('string').str.strip()\n"
            "rating_num = pd.to_numeric(rating_str, errors='coerce')\n"
            "print('Non-numeric rating tokens:', rating_str[rating_str.notna() & rating_num.isna()].value_counts().to_dict())\n"
            "print('Out-of-range numeric ratings:', rating_num[(rating_num < 1.0) | (rating_num > 5.0)].value_counts().to_dict())"
        ),
        nbf.v4.new_markdown_cell(
            "## Step 5, 6, 7 & 8: Run Modular Cleaning Pipeline (IQR Outliers, Imputation, Standardization)\n\n"
            "Outlier Policy (not blindly deleted):\n"
            "- **Removed**: Physically impossible delivery times (`<= 0` min).\n"
            "- **Capped**: Extreme telemetry glitches (`> 180` min) winsorized to the 99th percentile of valid deliveries.\n"
            "- **Retained & Flagged**: Genuine severe delays (`> IQR upper fence`, `<= 180` min) retained with `is_delivery_outlier = 1`."
        ),
        nbf.v4.new_code_cell(
            "from clean_data import clean_food_delivery_data\n\n"
            "cleaned_path = PROJECT_ROOT / 'data' / 'processed' / 'food_delivery_cleaned.csv'\n"
            "metrics_path = PROJECT_ROOT / 'data' / 'processed' / 'data_quality_metrics.csv'\n"
            "dq_report_path = PROJECT_ROOT / 'docs' / 'data_quality_report.md'\n\n"
            "df_clean = clean_food_delivery_data(raw_path, cleaned_path, metrics_path, dq_report_path)\n"
            "print(f'Cleaned Shape: {df_clean.shape}')\n"
            "display(pd.read_csv(metrics_path))\n"
            "display(df_clean.head())"
        ),
        nbf.v4.new_markdown_cell("## Step 9 & 10: Exploratory Data Analysis & Visualizations"),
        nbf.v4.new_code_cell(
            "from exploratory_analysis import run_eda\n\n"
            "eda = run_eda(cleaned_path, PROJECT_ROOT / 'docs' / 'charts')\n"
            "print(f\"Total Orders: {eda['total_orders']}\")\n"
            "print(f\"Total Revenue: {eda['total_revenue']:,.2f}\")\n"
            "print(f\"Average Delivery Time: {eda['avg_delivery_time']} min\")\n"
            "print(f\"Average Rating: {eda['avg_rating']}\")\n"
            "print(f\"Delayed Orders: {eda['delayed_orders']} ({eda['delay_rate_pct']}%)\")\n"
            "print(f\"Pearson Correlation (Delivery Time vs Rating): {eda['corr_delivery_rating']}\")\n"
            "print(f\"Pearson Correlation (Delay Minutes vs Rating): {eda['corr_delay_rating']}\")"
        ),
        nbf.v4.new_markdown_cell("### Top 10 Restaurants by Rating and Order Count"),
        nbf.v4.new_code_cell(
            "display(eda['top_10_restaurants'][['rank', 'restaurant_id', 'restaurant_name', 'city', 'food_category', 'total_orders', 'avg_rating', 'avg_delivery_time', 'delay_rate_pct']])"
        ),
        nbf.v4.new_markdown_cell("### City-wise and Delivery Partner Performance"),
        nbf.v4.new_code_cell(
            "print('City-wise Performance:')\n"
            "display(eda['city_perf'])\n"
            "print('\\nDelivery Partner Performance:')\n"
            "display(eda['partner_perf'])"
        ),
        nbf.v4.new_markdown_cell("### Key Exploratory Charts"),
        nbf.v4.new_code_cell(
            "from IPython.display import Image, display as ipy_display\n\n"
            "for chart_name in [\n"
            "    '01_delivery_time_distribution.png',\n"
            "    '02_top10_restaurants.png',\n"
            "    '03_rating_vs_delivery_time.png',\n"
            "    '04_city_delivery_performance.png',\n"
            "    '05_monthly_order_trend.png',\n"
            "    '06_partner_delay_rate.png',\n"
            "]:\n"
            "    ipy_display(Image(filename=str(PROJECT_ROOT / 'docs' / 'charts' / chart_name)))"
        ),
    ]
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.12"},
    }
    nb_path.parent.mkdir(parents=True, exist_ok=True)
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    build_notebook(root / "notebooks" / "food_delivery_analysis.ipynb")
    print("Built notebooks/food_delivery_analysis.ipynb")
