"""
Generate clean architectural diagrams using Matplotlib:
1. docs/er_diagram.png (Entity-Relationship Diagram with PK, FK, attributes, cardinality)
2. docs/star_schema.png (Power BI Star Schema with Fact & Dimension tables + cardinality)
"""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def draw_table_box(ax, x, y, w, h, title, fields, header_color="#1E3A8A", body_color="#F8FAFC"):
    """Draw a styled database table box with header and field rows."""
    # Body box
    body = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        linewidth=1.5, edgecolor=header_color, facecolor=body_color, zorder=2
    )
    ax.add_patch(body)

    # Header bar
    header_h = 0.55
    header = FancyBboxPatch(
        (x, y + h - header_h), w, header_h,
        boxstyle="round,pad=0.02,rounding_size=0.10",
        linewidth=1.5, edgecolor=header_color, facecolor=header_color, zorder=3
    )
    ax.add_patch(header)
    ax.text(
        x + w / 2, y + h - header_h / 2, title,
        color="white", fontsize=10.5, fontweight="bold", ha="center", va="center", zorder=4
    )

    # Fields
    start_y = y + h - header_h - 0.32
    step = (h - header_h - 0.25) / max(len(fields), 1)
    for i, field in enumerate(fields):
        fy = start_y - i * step
        weight = "bold" if field.startswith(("PK ", "FK ")) else "normal"
        color = "#B91C1C" if field.startswith("PK ") else ("#1D4ED8" if field.startswith("FK ") else "#1E293B")
        ax.text(x + 0.18, fy, field, fontsize=8.3, fontweight=weight, color=color, va="center", zorder=4)


def draw_connector(ax, p1, p2, label_1="1", label_n="N", color="#475569"):
    """Draw relationship line with cardinality labels."""
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=1.8, zorder=1)
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    ax.text(p1[0] + 0.12 * dx, p1[1] + 0.12 * dy + 0.15, label_1, fontsize=9.5, fontweight="bold", color="#0F172A",
            bbox=dict(boxstyle="circle,pad=0.15", facecolor="white", edgecolor=color), ha="center", va="center", zorder=5)
    ax.text(p1[0] + 0.88 * dx, p1[1] + 0.88 * dy + 0.15, label_n, fontsize=9.5, fontweight="bold", color="#0F172A",
            bbox=dict(boxstyle="circle,pad=0.15", facecolor="white", edgecolor=color), ha="center", va="center", zorder=5)


def create_er_diagram(output_path: Path) -> None:
    """Render Oracle Relational / ER Diagram."""
    fig, ax = plt.subplots(figsize=(15, 9.5))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9.5)
    ax.axis("off")

    ax.text(
        7.5, 9.15,
        "Entity-Relationship (ER) Diagram — Food Delivery Oracle Database",
        fontsize=15, fontweight="bold", ha="center", color="#0F172A"
    )
    ax.text(
        7.5, 8.80,
        "Normalized Entities, Primary Keys (PK), Foreign Keys (FK), and 1:N Cardinalities",
        fontsize=10, ha="center", color="#475569"
    )

    # Entities
    draw_table_box(
        ax, 0.5, 5.4, 3.6, 2.7, "DIM_RESTAURANTS",
        [
            "PK  restaurant_id  VARCHAR2(20)",
            "    restaurant_name  VARCHAR2(100)",
            "    food_category  VARCHAR2(50)",
            "    city  VARCHAR2(50)",
        ],
        header_color="#0F766E"
    )
    draw_table_box(
        ax, 0.5, 1.3, 3.6, 2.4, "DIM_CUSTOMERS",
        [
            "PK  customer_id  VARCHAR2(20)",
            "    primary_city  VARCHAR2(50)",
        ],
        header_color="#0F766E"
    )
    draw_table_box(
        ax, 10.9, 5.4, 3.6, 2.5, "DIM_DELIVERY_PARTNERS",
        [
            "PK  partner_id  VARCHAR2(20)",
            "UQ  partner_name  VARCHAR2(60)",
        ],
        header_color="#0F766E"
    )
    draw_table_box(
        ax, 10.9, 0.8, 3.6, 3.4, "DIM_DATE",
        [
            "PK  date_key  NUMBER(8)",
            "UQ  full_date  DATE",
            "    year_num  NUMBER(4)",
            "    quarter_num  NUMBER(1)",
            "    month_num / month_name",
            "    day_name / is_weekend",
        ],
        header_color="#0F766E"
    )
    draw_table_box(
        ax, 5.3, 1.4, 4.4, 6.7, "FACT_ORDERS",
        [
            "PK  order_id  VARCHAR2(20)",
            "FK  restaurant_id  VARCHAR2(20)",
            "FK  customer_id  VARCHAR2(20)",
            "FK  partner_id  VARCHAR2(20)",
            "FK  date_key  NUMBER(8)",
            "    order_date  DATE",
            "    order_amount  NUMBER(10,2)",
            "    delivery_time  NUMBER(5)",
            "    estimated_delivery_time  NUMBER(5)",
            "    delay_minutes  NUMBER(5)",
            "    restaurant_rating  NUMBER(3,1) [NULL]",
            "    delivery_status  VARCHAR2(20)",
            "    distance_km  NUMBER(6,2)",
            "    is_delayed / is_delivery_outlier",
            "    rating_status  VARCHAR2(30)",
        ],
        header_color="#1E3A8A"
    )

    # Relationships
    draw_connector(ax, (4.1, 6.6), (5.3, 6.6), "1", "N")
    draw_connector(ax, (4.1, 2.5), (5.3, 5.8), "1", "N")
    draw_connector(ax, (10.9, 6.6), (9.7, 5.5), "1", "N")
    draw_connector(ax, (10.9, 2.5), (9.7, 4.8), "1", "N")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def create_star_schema(output_path: Path) -> None:
    """Render Power BI Star Schema Diagram."""
    fig, ax = plt.subplots(figsize=(15, 9.5))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9.5)
    ax.axis("off")

    ax.text(
        7.5, 9.15,
        "Power BI Star Schema Data Model — Food Delivery Analysis",
        fontsize=15, fontweight="bold", ha="center", color="#0F172A"
    )
    ax.text(
        7.5, 8.80,
        "Single-Direction One-to-Many (1 -> *) Filter Propagation from Dimensions to Fact Table",
        fontsize=10, ha="center", color="#475569"
    )

    # Central Fact Table
    draw_table_box(
        ax, 5.3, 2.2, 4.4, 4.9, "FACT_ORDERS (Fact Table)",
        [
            "PK  order_id",
            "FK  restaurant_id  ->",
            "FK  customer_id    ->",
            "FK  partner_id     ->",
            "FK  date_key       ->",
            "    order_amount",
            "    delivery_time",
            "    estimated_delivery_time",
            "    delay_minutes",
            "    restaurant_rating",
            "    delivery_status / distance_km",
            "    is_delayed / is_delivery_outlier",
        ],
        header_color="#B45309", body_color="#FFFBEB"
    )

    # Dimension Tables positioned symmetrically in a Star
    draw_table_box(
        ax, 0.5, 5.6, 3.6, 2.6, "DIM_RESTAURANTS",
        [
            "PK  restaurant_id",
            "    restaurant_name",
            "    food_category",
            "    city",
        ],
        header_color="#1D4ED8", body_color="#EFF6FF"
    )
    draw_table_box(
        ax, 0.5, 1.3, 3.6, 2.4, "DIM_CUSTOMERS",
        [
            "PK  customer_id",
            "    primary_city",
        ],
        header_color="#1D4ED8", body_color="#EFF6FF"
    )
    draw_table_box(
        ax, 10.9, 5.6, 3.6, 2.5, "DIM_DELIVERY_PARTNERS",
        [
            "PK  partner_id",
            "    partner_name",
        ],
        header_color="#1D4ED8", body_color="#EFF6FF"
    )
    draw_table_box(
        ax, 10.9, 1.0, 3.6, 3.1, "DIM_DATE (Date Table)",
        [
            "PK  date_key",
            "    full_date (Hierarchy)",
            "    year_num / quarter_num",
            "    month_num / month_name",
            "    day_name / is_weekend",
        ],
        header_color="#1D4ED8", body_color="#EFF6FF"
    )

    # Standalone Audit Table (Page 4)
    draw_table_box(
        ax, 5.3, 0.3, 4.4, 1.45, "DATA_QUALITY_SUMMARY (Audit Table)",
        [
            "    metric_name | stage | metric_value | notes",
        ],
        header_color="#475569", body_color="#F1F5F9"
    )

    # Star connectors (1 to *)
    draw_connector(ax, (4.1, 6.7), (5.3, 5.6), "1", "*", color="#1D4ED8")
    draw_connector(ax, (4.1, 2.5), (5.3, 4.7), "1", "*", color="#1D4ED8")
    draw_connector(ax, (10.9, 6.7), (9.7, 5.6), "1", "*", color="#1D4ED8")
    draw_connector(ax, (10.9, 2.5), (9.7, 4.7), "1", "*", color="#1D4ED8")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    create_er_diagram(root / "docs" / "er_diagram.png")
    create_star_schema(root / "docs" / "star_schema.png")
    print("Generated docs/er_diagram.png and docs/star_schema.png")
