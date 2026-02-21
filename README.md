# ☕ Stories Coffee — Data-Driven Profit Optimization Strategy

## Hackathon: Introduction to Machine Learning — 12-Hour Data Challenge

---

# 📖 Executive Overview

Stories Coffee operates 25 branches across Lebanon and provided a full year of operational data (2025) plus January 2026.

The business question from the founder was simple:

> “I have all this data… tell me how to make more money.”

This project transforms raw POS exports into actionable business intelligence and provides a practical profit growth roadmap.

The objective was not just to analyze data — but to generate **clear, financially impactful recommendations.**

---

# 🎯 Business Problem

While total revenue is strong, management lacks clarity on:

- Which branches are underperforming relative to their potential
- Where profit margins are leaking
- Whether food and beverage categories are optimized
- How product mix impacts profitability
- Which operational changes would increase profit quickly

The goal of this project was to identify high-impact interventions that can increase profit within 90–120 days.

---

# 🗂 Dataset Description

The project uses four real operational datasets:

### 1️⃣ Monthly Sales by Branch
- Year (2025, Jan 2026)
- Branch Name
- January–December Sales
- Annual Total

Used for:
- Seasonality detection
- Growth trends
- Branch ranking
- Revenue concentration analysis

---

### 2️⃣ Product-Level Profitability
- Product Description
- Quantity Sold
- Total Cost
- Total Profit
- Margin %

Used for:
- High-volume / low-margin detection
- Menu engineering opportunities
- Profit drivers identification

---

### 3️⃣ Sales by Product Groups
- Category performance
- Group-level revenue breakdown

Used for:
- Beverage vs Food mix analysis
- Demand structure insights

---

### 4️⃣ Category Summary by Branch
- Food vs Beverage totals
- Margin percentages

Used for:
- Branch efficiency benchmarking
- Profit structure comparison

---

# ⚠ Important Data Note (POS Export Bug)

The POS export contains a display truncation issue in some aggregated rows for **Total Price**.

To ensure accuracy:

Revenue was calculated as:

    Revenue = Total Cost + Total Profit

Cost and profit columns were consistent and used as the reliable base.

This reflects real-world data cleaning challenges and improves financial reliability.

---

# 🧹 Data Cleaning & Preparation

Steps performed:

- Removed repeated page headers from POS exports
- Standardized inconsistent branch names
- Removed empty/spacer columns
- Converted numeric fields (removed commas, handled blanks)
- Recalculated revenue using cost + profit
- Verified no duplicate operational records
- Validated margin consistency

All preprocessing steps are reproducible via notebooks in this repository.

---

# 📊 Exploratory Data Analysis (EDA)

## 1️⃣ Revenue Structure

- Sales are concentrated in a small subset of high-performing branches.
- A few large branches drive a disproportionate share of total revenue.
- Several branches show flat or volatile monthly patterns.

Implication:
Improvements in top revenue branches create outsized impact.

---

## 2️⃣ Seasonality

- Clear variation across months.
- Certain periods show significant spikes consistent with seasonal demand.
- Some branches react differently to seasonal trends.

Implication:
Marketing and staffing should align with predictable seasonal cycles.

---

## 3️⃣ Branch Ranking & Concentration

- Top branches contribute a significant percentage of total revenue.
- Bottom branches contribute marginal revenue relative to operating footprint.

Implication:
Adopt a “fix-first” strategy focusing on high-revenue branches with below-target margins.

---

# 💰 Profitability Analysis

## Beverage vs Food

- Beverage margins are relatively stable across branches.
- Food margins show greater variability and potential leakage.
- Some branches rely heavily on lower-margin food mix.

Implication:
Margin improvement opportunity lies primarily in Food cost control and mix optimization.

---

## Product-Level Insights

Products were classified into:

| Volume | Margin | Action |
|--------|--------|--------|
| High Volume | High Margin | Promote |
| High Volume | Low Margin | Review pricing |
| Low Volume | High Margin | Upsell |
| Low Volume | Low Margin | Consider removal |

This menu-engineering approach directly targets profit improvement without requiring new store openings.

---

# 🚀 Strategic Recommendations

## 1️⃣ Fix-First Branch Program
Target branches with:
- High revenue
- Below-target profit margin

Improving margin by even 2–3% in top branches yields significant total profit increase.

---

## 2️⃣ Food Margin Stabilization
- Standardize food portion control
- Review supplier pricing
- Remove consistently low-margin / low-volume SKUs

---

## 3️⃣ Youth & University Marketing (Controlled)
- Bundle pricing instead of blanket discounts
- Student-targeted promotions during low-demand hours
- Protect margin while increasing throughput

---

## 4️⃣ Throughput Optimization
- Improve speed-of-service in top branches
- Upsell high-margin beverage modifiers
- Introduce operational best practices from top performers

---

# 📈 Expected Business Impact

Conservative estimate:

- 2–4% margin improvement in top branches
- SKU optimization increases gross profit efficiency
- Controlled marketing increases volume without margin collapse

Net result:
Material increase in total annual profit without expanding footprint.

---

# 🛠 Technical Stack

- Python (Pandas, NumPy)
- Matplotlib & Seaborn
- Jupyter / Google Colab
- GitHub for reproducibility

---

# ▶ How to Reproduce

### Option 1 — Google Colab
1. Upload the CSV files
2. Open notebooks in order:
   - `01_data_cleaning.ipynb`
   - `02_eda_branch_sales.ipynb`
   - `03_profitability_analysis.ipynb`
3. Run all cells

---

### Option 2 — Local Environment

Install dependencies:

```bash
pip install -r requirements.txt