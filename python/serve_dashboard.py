"""
Interactive Localhost Web Dashboard for Food Delivery Analysis.

Serves an interactive 4-page analytics dashboard on http://localhost:8501
directly powered by data/processed/food_delivery_cleaned.csv and
data/processed/data_quality_metrics.csv (no external CDN dependencies).

Usage:
    python python/serve_dashboard.py
    python python/serve_dashboard.py --port 8501
"""

from __future__ import annotations

import argparse
import functools
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_dashboard_payload() -> dict:
    """Load cleaned orders and quality metrics from disk."""
    cleaned_path = PROJECT_ROOT / "data" / "processed" / "food_delivery_cleaned.csv"
    metrics_path = PROJECT_ROOT / "data" / "processed" / "data_quality_metrics.csv"

    df = pd.read_csv(cleaned_path)
    df["restaurant_rating"] = df["restaurant_rating"].where(df["restaurant_rating"].notna(), None)
    df["raw_delivery_time_note"] = df["raw_delivery_time_note"].fillna("")

    records = []
    for row in df.to_dict(orient="records"):
        rating_val = row["restaurant_rating"]
        if pd.isna(rating_val):
            rating_val = None
        else:
            rating_val = float(rating_val)
        records.append({
            "order_id": row["order_id"],
            "restaurant_id": row["restaurant_id"],
            "restaurant_name": row["restaurant_name"],
            "customer_id": row["customer_id"],
            "order_date": row["order_date"],
            "food_category": row["food_category"],
            "order_amount": float(row["order_amount"]),
            "delivery_time": int(row["delivery_time"]),
            "estimated_delivery_time": int(row["estimated_delivery_time"]),
            "delay_minutes": int(row["delay_minutes"]),
            "restaurant_rating": rating_val,
            "delivery_partner": row["delivery_partner"],
            "delivery_status": row["delivery_status"],
            "city": row["city"],
            "distance_km": float(row["distance_km"]),
            "is_delayed": int(row["is_delayed"]),
            "is_delivery_outlier": int(row["is_delivery_outlier"]),
            "rating_status": row["rating_status"],
            "raw_delivery_time_note": row["raw_delivery_time_note"],
        })

    metrics_df = pd.read_csv(metrics_path)
    metrics = metrics_df.to_dict(orient="records")

    return {
        "orders": records,
        "quality_metrics": metrics,
        "meta": {
            "title": "Food Delivery Analysis – Travel, Transport and Food",
            "dataset_note": "Reproducible synthetic dataset (seed=42) for portfolio & academic analysis",
            "min_date": str(df["order_date"].min()),
            "max_date": str(df["order_date"].max()),
        },
    }


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Food Delivery Analysis — Interactive Dashboard</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --primary: #1d4ed8;
      --teal: #0f766e;
      --amber: #d97706;
      --red: #dc2626;
      --indigo: #4f46e5;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
    }
    header {
      background: linear-gradient(135deg, #0f172a, #1e3a8a);
      color: white;
      padding: 18px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    header h1 { margin: 0; font-size: 20px; font-weight: 700; }
    header p { margin: 4px 0 0; font-size: 12.5px; color: #cbd5e1; }
    .badge {
      background: rgba(255,255,255,0.14);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 12px;
      border: 1px solid rgba(255,255,255,0.22);
    }
    .container { max-width: 1400px; margin: 0 auto; padding: 18px 24px 40px; }
    .filters {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .filter-group label {
      display: block;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .filter-group select, .filter-group input {
      width: 100%;
      padding: 7px 9px;
      border: 1px solid #cbd5e1;
      border-radius: 7px;
      font-size: 13px;
      background: #fff;
      color: var(--text);
    }
    .reset-btn {
      align-self: end;
      padding: 8px 14px;
      background: #0f172a;
      color: #fff;
      border: none;
      border-radius: 7px;
      cursor: pointer;
      font-weight: 600;
      font-size: 13px;
    }
    .reset-btn:hover { background: #1e293b; }
    .tabs {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }
    .tab-btn {
      padding: 9px 16px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--muted);
      font-weight: 600;
      font-size: 13.5px;
      cursor: pointer;
    }
    .tab-btn.active {
      background: var(--primary);
      color: #fff;
      border-color: var(--primary);
    }
    .page { display: none; }
    .page.active { display: block; }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      border-top: 4px solid var(--primary);
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .kpi-card.teal { border-top-color: var(--teal); }
    .kpi-card.indigo { border-top-color: var(--indigo); }
    .kpi-card.amber { border-top-color: var(--amber); }
    .kpi-card.red { border-top-color: var(--red); }
    .kpi-title { font-size: 12px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
    .kpi-val { font-size: 26px; font-weight: 800; margin: 6px 0 4px; }
    .kpi-sub { font-size: 12px; color: #64748b; }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
      gap: 16px;
      margin-bottom: 16px;
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .panel h3 { margin: 0 0 12px; font-size: 15px; font-weight: 700; }
    .bar-row {
      display: grid;
      grid-template-columns: 165px 1fr 76px;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
      font-size: 12.5px;
    }
    .bar-track {
      background: #e2e8f0;
      height: 14px;
      border-radius: 999px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      border-radius: 999px;
      background: var(--primary);
    }
    .bar-fill.teal { background: var(--teal); }
    .bar-fill.red { background: var(--red); }
    .bar-fill.amber { background: var(--amber); }
    .bar-fill.indigo { background: var(--indigo); }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th {
      background: #f8fafc;
      font-weight: 700;
      color: var(--muted);
      position: sticky;
      top: 0;
    }
    .table-wrap { max-height: 360px; overflow: auto; border: 1px solid var(--border); border-radius: 8px; }
    .pill {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
    }
    .pill.ok { background: #dcfce7; color: #166534; }
    .pill.bad { background: #fee2e2; color: #991b1b; }
    .pill.warn { background: #fef3c7; color: #92400e; }
    canvas { width: 100%; height: 280px; display: block; }
    .img-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
      gap: 16px;
    }
    .img-grid img {
      width: 100%;
      border-radius: 8px;
      border: 1px solid var(--border);
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Food Delivery Analysis — Travel, Transport and Food</h1>
      <p>Interactive Analytics Dashboard (Python + Oracle SQL Star Schema + Power BI Model)</p>
    </div>
    <div class="badge" id="recordBadge">Loading dataset...</div>
  </header>

  <div class="container">
    <div class="filters">
      <div class="filter-group">
        <label for="fStartDate">Start Date</label>
        <input type="date" id="fStartDate" />
      </div>
      <div class="filter-group">
        <label for="fEndDate">End Date</label>
        <input type="date" id="fEndDate" />
      </div>
      <div class="filter-group">
        <label for="fCity">City</label>
        <select id="fCity"><option value="ALL">All Cities</option></select>
      </div>
      <div class="filter-group">
        <label for="fCategory">Food Category</label>
        <select id="fCategory"><option value="ALL">All Categories</option></select>
      </div>
      <div class="filter-group">
        <label for="fRestaurant">Restaurant</label>
        <select id="fRestaurant"><option value="ALL">All Restaurants</option></select>
      </div>
      <div class="filter-group">
        <label for="fStatus">Delivery Status</label>
        <select id="fStatus">
          <option value="ALL">All Statuses</option>
          <option value="On Time">On Time</option>
          <option value="Delayed">Delayed</option>
        </select>
      </div>
      <button class="reset-btn" id="resetBtn">Reset Filters</button>
    </div>

    <div class="tabs">
      <button class="tab-btn active" data-page="p1">1. Executive Overview</button>
      <button class="tab-btn" data-page="p2">2. Restaurant Performance</button>
      <button class="tab-btn" data-page="p3">3. Delivery Analysis</button>
      <button class="tab-btn" data-page="p4">4. Data Quality &amp; Schema</button>
    </div>

    <!-- PAGE 1 -->
    <section id="p1" class="page active">
      <div class="kpi-grid" id="p1Kpis"></div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Order Trend vs. Delayed Orders</h3>
          <canvas id="monthlyCanvas" width="640" height="280"></canvas>
        </div>
        <div class="panel">
          <h3>Revenue &amp; Orders by Food Category</h3>
          <div id="categoryBars"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 2 -->
    <section id="p2" class="page">
      <div class="grid-2">
        <div class="panel">
          <h3>Top 10 Restaurants (By Rating &amp; Order Count)</h3>
          <div id="top10Bars"></div>
        </div>
        <div class="panel">
          <h3>Restaurants with Highest Average Delivery Time</h3>
          <div id="slow10Bars"></div>
        </div>
      </div>
      <div class="panel">
        <h3>Restaurant Performance Leaderboard</h3>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Rank</th><th>Restaurant</th><th>City</th><th>Category</th>
                <th>Orders</th><th>Avg Rating</th><th>Avg Delivery (min)</th><th>Delay Rate</th><th>Revenue (INR)</th>
              </tr>
            </thead>
            <tbody id="restTableBody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- PAGE 3 -->
    <section id="p3" class="page">
      <div class="grid-2">
        <div class="panel">
          <h3>Delivery Time Distribution</h3>
          <canvas id="histCanvas" width="640" height="280"></canvas>
        </div>
        <div class="panel">
          <h3>Delivery Time vs. Restaurant Rating (Scatter)</h3>
          <canvas id="scatterCanvas" width="640" height="280"></canvas>
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Delivery Partner Delay Rate (%)</h3>
          <div id="partnerBars"></div>
        </div>
        <div class="panel">
          <h3>City-wise Delivery Delay Rate (%)</h3>
          <div id="cityBars"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 4 -->
    <section id="p4" class="page">
      <div class="kpi-grid" id="p4Kpis"></div>
      <div class="grid-2">
        <div class="panel">
          <h3>Data Quality Cleaning Audit</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Metric</th><th>Stage</th><th>Count</th><th>Notes</th></tr></thead>
              <tbody id="dqTableBody"></tbody>
            </table>
          </div>
        </div>
        <div class="panel">
          <h3>Flagged Outliers &amp; Missing Ratings (Filtered Selection)</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Order ID</th><th>Restaurant</th><th>Date</th><th>Delivery (min)</th><th>Rating Status</th><th>Note</th></tr>
              </thead>
              <tbody id="anomalyTableBody"></tbody>
            </table>
          </div>
        </div>
      </div>
      <div class="panel">
        <h3>Database ER Diagram &amp; Power BI Star Schema</h3>
        <div class="img-grid">
          <img src="/docs/er_diagram.png" alt="ER Diagram" />
          <img src="/docs/star_schema.png" alt="Star Schema" />
        </div>
      </div>
    </section>
  </div>

  <script>
    let RAW_ORDERS = [];
    let QUALITY_METRICS = [];

    function uniqueSorted(arr) {
      return [...new Set(arr)].sort((a, b) => a.localeCompare(b));
    }

    function populateSelect(id, values, allLabel) {
      const sel = document.getElementById(id);
      const cur = sel.value;
      sel.innerHTML = `<option value="ALL">${allLabel}</option>` +
        values.map(v => `<option value="${v}">${v}</option>`).join("");
      if ([...sel.options].some(o => o.value === cur)) sel.value = cur;
    }

    function getFiltered() {
      const sd = document.getElementById("fStartDate").value;
      const ed = document.getElementById("fEndDate").value;
      const city = document.getElementById("fCity").value;
      const cat = document.getElementById("fCategory").value;
      const rest = document.getElementById("fRestaurant").value;
      const status = document.getElementById("fStatus").value;
      return RAW_ORDERS.filter(o =>
        (!sd || o.order_date >= sd) &&
        (!ed || o.order_date <= ed) &&
        (city === "ALL" || o.city === city) &&
        (cat === "ALL" || o.food_category === cat) &&
        (rest === "ALL" || o.restaurant_name === rest) &&
        (status === "ALL" || o.delivery_status === status)
      );
    }

    function mean(arr) {
      return arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0;
    }

    function drawBarList(containerId, items, maxVal, fillClass, formatter) {
      const el = document.getElementById(containerId);
      if (!items.length) {
        el.innerHTML = "<p style='color:#64748b;font-size:13px;'>No records match current filters.</p>";
        return;
      }
      el.innerHTML = items.map(it => {
        const pct = maxVal > 0 ? Math.max(2, Math.min(100, (it.value / maxVal) * 100)) : 0;
        return `<div class="bar-row">
          <div title="${it.label}" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${it.label}</div>
          <div class="bar-track"><div class="bar-fill ${fillClass}" style="width:${pct.toFixed(1)}%"></div></div>
          <div style="text-align:right;font-weight:700;">${formatter(it)}</div>
        </div>`;
      }).join("");
    }

    function drawMonthlyChart(orders) {
      const canvas = document.getElementById("monthlyCanvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const byMonth = {};
      for (const o of orders) {
        const m = o.order_date.slice(0, 7);
        if (!byMonth[m]) byMonth[m] = { total: 0, delayed: 0 };
        byMonth[m].total += 1;
        byMonth[m].delayed += o.is_delayed;
      }
      const months = Object.keys(byMonth).sort();
      if (!months.length) return;
      const padL = 42, padR = 16, padT = 20, padB = 40;
      const w = canvas.width - padL - padR;
      const h = canvas.height - padT - padB;
      const maxY = Math.max(...months.map(m => byMonth[m].total), 1) * 1.15;

      ctx.strokeStyle = "#cbd5e1";
      ctx.beginPath();
      ctx.moveTo(padL, padT);
      ctx.lineTo(padL, padT + h);
      ctx.lineTo(padL + w, padT + h);
      ctx.stroke();

      const step = w / months.length;
      const bw = Math.max(6, step * 0.34);
      months.forEach((m, i) => {
        const x = padL + i * step + step * 0.15;
        const h1 = (byMonth[m].total / maxY) * h;
        const h2 = (byMonth[m].delayed / maxY) * h;
        ctx.fillStyle = "#1d4ed8";
        ctx.fillRect(x, padT + h - h1, bw, h1);
        ctx.fillStyle = "#dc2626";
        ctx.fillRect(x + bw + 2, padT + h - h2, bw, h2);
        ctx.fillStyle = "#475569";
        ctx.font = "10px sans-serif";
        ctx.fillText(m.slice(2), x, padT + h + 16);
      });
      ctx.fillStyle = "#1d4ed8"; ctx.fillRect(padL + 10, 6, 10, 10);
      ctx.fillStyle = "#0f172a"; ctx.font = "11px sans-serif"; ctx.fillText("Total Orders", padL + 24, 15);
      ctx.fillStyle = "#dc2626"; ctx.fillRect(padL + 110, 6, 10, 10);
      ctx.fillStyle = "#0f172a"; ctx.fillText("Delayed Orders", padL + 124, 15);
    }

    function drawHistogram(orders) {
      const canvas = document.getElementById("histCanvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      if (!orders.length) return;
      const binSize = 5, maxMin = 100;
      const bins = new Array(maxMin / binSize).fill(0);
      for (const o of orders) {
        const idx = Math.min(bins.length - 1, Math.floor(o.delivery_time / binSize));
        bins[idx] += 1;
      }
      const padL = 38, padR = 14, padT = 18, padB = 36;
      const w = canvas.width - padL - padR;
      const h = canvas.height - padT - padB;
      const maxCount = Math.max(...bins, 1) * 1.1;
      const bw = w / bins.length;
      bins.forEach((c, i) => {
        const bh = (c / maxCount) * h;
        ctx.fillStyle = (i * binSize >= 66) ? "#dc2626" : "#2563eb";
        ctx.fillRect(padL + i * bw + 1, padT + h - bh, Math.max(2, bw - 3), bh);
        if (i % 2 === 0) {
          ctx.fillStyle = "#475569";
          ctx.font = "10px sans-serif";
          ctx.fillText(`${i * binSize}m`, padL + i * bw, padT + h + 14);
        }
      });
    }

    function drawScatter(orders) {
      const canvas = document.getElementById("scatterCanvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const rated = orders.filter(o => o.restaurant_rating !== null);
      if (!rated.length) return;
      const padL = 38, padR = 16, padT = 16, padB = 34;
      const w = canvas.width - padL - padR;
      const h = canvas.height - padT - padB;
      const maxX = Math.max(...rated.map(o => o.delivery_time), 80);

      ctx.strokeStyle = "#cbd5e1";
      ctx.beginPath();
      ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + h); ctx.lineTo(padL + w, padT + h);
      ctx.stroke();

      for (const o of rated) {
        const x = padL + (o.delivery_time / maxX) * w;
        const y = padT + h - ((o.restaurant_rating - 1.0) / 4.0) * h;
        ctx.fillStyle = o.is_delayed ? "rgba(220,38,38,0.42)" : "rgba(15,118,110,0.48)";
        ctx.beginPath();
        ctx.arc(x, y, 3.2, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = "#475569";
      ctx.font = "10px sans-serif";
      ctx.fillText("1.0", 8, padT + h);
      ctx.fillText("5.0", 8, padT + 8);
      ctx.fillText("Delivery Time (min) ->", padL + w / 2 - 45, padT + h + 22);
    }

    function renderAll() {
      const orders = getFiltered();
      document.getElementById("recordBadge").textContent =
        `Showing ${orders.length.toLocaleString()} / ${RAW_ORDERS.length.toLocaleString()} cleaned orders`;

      const total = orders.length;
      const revenue = orders.reduce((s, o) => s + o.order_amount, 0);
      const avgDel = mean(orders.map(o => o.delivery_time));
      const rated = orders.filter(o => o.restaurant_rating !== null);
      const avgRat = mean(rated.map(o => o.restaurant_rating));
      const delayed = orders.reduce((s, o) => s + o.is_delayed, 0);
      const delayPct = total ? (delayed / total) * 100 : 0;

      document.getElementById("p1Kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-title">Total Orders</div><div class="kpi-val">${total.toLocaleString()}</div><div class="kpi-sub">Synthetic cleaned dataset</div></div>
        <div class="kpi-card teal"><div class="kpi-title">Total Revenue</div><div class="kpi-val">INR ${revenue.toLocaleString(undefined,{maximumFractionDigits:0})}</div><div class="kpi-sub">Avg Order: INR ${(total ? revenue/total : 0).toFixed(0)}</div></div>
        <div class="kpi-card indigo"><div class="kpi-title">Avg Delivery Time</div><div class="kpi-val">${avgDel.toFixed(2)} min</div><div class="kpi-sub">Est avg: ${mean(orders.map(o => o.estimated_delivery_time)).toFixed(2)} min</div></div>
        <div class="kpi-card amber"><div class="kpi-title">Avg Rating</div><div class="kpi-val">${avgRat.toFixed(2)} / 5.0</div><div class="kpi-sub">${rated.length.toLocaleString()} rated orders</div></div>
        <div class="kpi-card red"><div class="kpi-title">Delayed Orders</div><div class="kpi-val">${delayed.toLocaleString()}</div><div class="kpi-sub">${delayPct.toFixed(2)}% delay rate</div></div>
      `;

      drawMonthlyChart(orders);

      const catMap = {};
      for (const o of orders) {
        if (!catMap[o.food_category]) catMap[o.food_category] = { rev: 0, cnt: 0 };
        catMap[o.food_category].rev += o.order_amount;
        catMap[o.food_category].cnt += 1;
      }
      const catItems = Object.entries(catMap)
        .map(([k, v]) => ({ label: k, value: v.rev, cnt: v.cnt }))
        .sort((a, b) => b.value - a.value);
      drawBarList("categoryBars", catItems, Math.max(...catItems.map(i => i.value), 1), "indigo",
        it => `INR ${(it.value/1000).toFixed(1)}k`);

      // Restaurant aggregation
      const restMap = {};
      for (const o of orders) {
        if (!restMap[o.restaurant_id]) {
          restMap[o.restaurant_id] = {
            id: o.restaurant_id, name: o.restaurant_name, city: o.city,
            cat: o.food_category, orders: 0, rev: 0, delSum: 0, delayed: 0, ratings: []
          };
        }
        const r = restMap[o.restaurant_id];
        r.orders += 1; r.rev += o.order_amount; r.delSum += o.delivery_time; r.delayed += o.is_delayed;
        if (o.restaurant_rating !== null) r.ratings.push(o.restaurant_rating);
      }
      const restArr = Object.values(restMap).map(r => ({
        ...r,
        avgDel: r.delSum / r.orders,
        avgRat: r.ratings.length ? mean(r.ratings) : 0,
        delayPct: (r.delayed / r.orders) * 100
      })).sort((a, b) => (b.avgRat - a.avgRat) || (b.orders - a.orders) || (a.avgDel - b.avgDel));

      const top10 = restArr.slice(0, 10);
      drawBarList("top10Bars", top10.map(r => ({ label: r.name, value: r.avgRat, orders: r.orders })), 5.0, "teal",
        it => `${it.value.toFixed(2)} (${it.orders})`);

      const slow10 = [...restArr].sort((a, b) => b.avgDel - a.avgDel).slice(0, 10);
      drawBarList("slow10Bars", slow10.map(r => ({ label: r.name, value: r.avgDel })), Math.max(...slow10.map(r => r.avgDel), 1), "red",
        it => `${it.value.toFixed(1)}m`);

      document.getElementById("restTableBody").innerHTML = restArr.map((r, idx) => `
        <tr>
          <td><b>${idx + 1}</b></td><td>${r.name}</td><td>${r.city}</td><td>${r.cat}</td>
          <td>${r.orders}</td>
          <td><span class="pill ${r.avgRat >= 4.2 ? 'ok' : (r.avgRat >= 3.6 ? 'warn' : 'bad')}">${r.avgRat.toFixed(2)}</span></td>
          <td>${r.avgDel.toFixed(2)}</td>
          <td>${r.delayPct.toFixed(1)}%</td>
          <td>${r.rev.toLocaleString(undefined,{maximumFractionDigits:0})}</td>
        </tr>`).join("");

      drawHistogram(orders);
      drawScatter(orders);

      // Partner & City
      const pMap = {};
      for (const o of orders) {
        if (!pMap[o.delivery_partner]) pMap[o.delivery_partner] = { cnt: 0, delayed: 0 };
        pMap[o.delivery_partner].cnt += 1;
        pMap[o.delivery_partner].delayed += o.is_delayed;
      }
      const pItems = Object.entries(pMap).map(([k, v]) => ({ label: k, value: (v.delayed / v.cnt) * 100 }))
        .sort((a, b) => b.value - a.value);
      drawBarList("partnerBars", pItems, 100, "amber", it => `${it.value.toFixed(1)}%`);

      const cMap = {};
      for (const o of orders) {
        if (!cMap[o.city]) cMap[o.city] = { cnt: 0, delayed: 0 };
        cMap[o.city].cnt += 1;
        cMap[o.city].delayed += o.is_delayed;
      }
      const cItems = Object.entries(cMap).map(([k, v]) => ({ label: k, value: (v.delayed / v.cnt) * 100 }))
        .sort((a, b) => b.value - a.value);
      drawBarList("cityBars", cItems, 100, "red", it => `${it.value.toFixed(1)}%`);

      // Page 4 Data Quality
      const qMap = Object.fromEntries(QUALITY_METRICS.map(m => [m.metric_name, m.metric_value]));
      const missingCur = orders.filter(o => o.restaurant_rating === null).length;
      const outliersCur = orders.filter(o => o.is_delivery_outlier === 1).length;
      document.getElementById("p4Kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-title">Raw Records Loaded</div><div class="kpi-val">${(qMap["Raw Records Loaded"] || 0).toLocaleString()}</div><div class="kpi-sub">Before cleaning</div></div>
        <div class="kpi-card amber"><div class="kpi-title">Duplicates Removed</div><div class="kpi-val">${qMap["Duplicate Orders Removed"] || 0}</div><div class="kpi-sub">Kept first order_id</div></div>
        <div class="kpi-card red"><div class="kpi-title">Missing Ratings (Filtered)</div><div class="kpi-val">${missingCur}</div><div class="kpi-sub">Preserved as NULL</div></div>
        <div class="kpi-card teal"><div class="kpi-title">Retained IQR Outliers</div><div class="kpi-val">${outliersCur}</div><div class="kpi-sub">Flagged is_delivery_outlier=1</div></div>
      `;

      document.getElementById("dqTableBody").innerHTML = QUALITY_METRICS.map(m => `
        <tr><td><b>${m.metric_name}</b></td><td>${m.stage}</td><td><b>${m.metric_value}</b></td><td>${m.notes}</td></tr>
      `).join("");

      const anomalies = orders.filter(o => o.is_delivery_outlier === 1 || o.rating_status !== "Valid").slice(0, 60);
      document.getElementById("anomalyTableBody").innerHTML = anomalies.map(o => `
        <tr>
          <td>${o.order_id}</td><td>${o.restaurant_name}</td><td>${o.order_date}</td>
          <td>${o.delivery_time} min</td>
          <td><span class="pill ${o.rating_status === 'Valid' ? 'ok' : 'warn'}">${o.rating_status}</span></td>
          <td>${o.raw_delivery_time_note}</td>
        </tr>`).join("");
    }

    async function init() {
      const resp = await fetch("/api/data");
      const data = await resp.json();
      RAW_ORDERS = data.orders;
      QUALITY_METRICS = data.quality_metrics;

      document.getElementById("fStartDate").value = data.meta.min_date;
      document.getElementById("fEndDate").value = data.meta.max_date;
      populateSelect("fCity", uniqueSorted(RAW_ORDERS.map(o => o.city)), "All Cities");
      populateSelect("fCategory", uniqueSorted(RAW_ORDERS.map(o => o.food_category)), "All Categories");
      populateSelect("fRestaurant", uniqueSorted(RAW_ORDERS.map(o => o.restaurant_name)), "All Restaurants");

      ["fStartDate", "fEndDate", "fCity", "fCategory", "fRestaurant", "fStatus"].forEach(id => {
        document.getElementById(id).addEventListener("change", renderAll);
      });
      document.getElementById("resetBtn").addEventListener("click", () => {
        document.getElementById("fStartDate").value = data.meta.min_date;
        document.getElementById("fEndDate").value = data.meta.max_date;
        document.getElementById("fCity").value = "ALL";
        document.getElementById("fCategory").value = "ALL";
        document.getElementById("fRestaurant").value = "ALL";
        document.getElementById("fStatus").value = "ALL";
        renderAll();
      });

      document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
          document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
          btn.classList.add("active");
          document.getElementById(btn.dataset.page).classList.add("active");
        });
      });

      renderAll();
    }

    init();
  </script>
</body>
</html>
"""


class DashboardHandler(SimpleHTTPRequestHandler):
    """Serve the interactive dashboard, JSON data API, and static docs images."""

    payload_bytes: bytes = b""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/api/data":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(self.payload_bytes)))
            self.end_headers()
            self.wfile.write(self.payload_bytes)
            return

        super().do_GET()

    def log_message(self, format: str, *args) -> None:
        # Keep console output concise
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve Food Delivery Analysis Dashboard")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind")
    parser.add_argument("--port", type=int, default=8501, help="Port to listen on")
    args = parser.parse_args()

    payload = load_dashboard_payload()
    DashboardHandler.payload_bytes = json.dumps(payload).encode("utf-8")
    handler = functools.partial(DashboardHandler, directory=str(PROJECT_ROOT))

    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Food Delivery Analysis Dashboard running at http://localhost:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dashboard server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
