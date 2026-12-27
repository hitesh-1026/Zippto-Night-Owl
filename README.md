# Zippto Night Owl – Midnight Grocery Delivery Analytics

## Project Overview

Zippto introduced midnight grocery delivery (12 AM–4 AM) across four cities. To encourage adoption, the company randomly assigned customers to either a free-delivery group or a control group.

This project analyses the experiment to understand customer behaviour, delivery performance, city-level profitability, and the financial impact of free delivery.

The objective is to identify whether midnight grocery delivery is operationally sustainable and determine how Zippto can improve its night-time business performance.

## Objectives

- Evaluate the performance of midnight grocery delivery.
- Compare night-time and daytime business performance.
- Measure contribution margin and profitability.
- Analyse customer retention and repeat behaviour.
- Evaluate the impact of free delivery using experiment assignments.
- Identify cities requiring operational improvements.
- Provide data-driven business recommendations.

## Technologies Used

- **Python** – Data processing and analysis
- **Pandas** – Data cleaning and manipulation
- **NumPy** – Numerical computations
- **Plotly** – Interactive visualisations
- **Streamlit** – Interactive dashboard development
- **Git and GitHub** – Version control and project hosting

## Project Structure

```text
Zippto_Night_Owl/
│
├── dashboard/
│   └── app.py
│
├── src/
│   ├── check_data.py
│   ├── clean_data.py
│   └── analyze.py
│
├── data/                  # Dataset files (not included in public repository)
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Dataset Description

The project uses the Zippto Night Owl dataset (v1.1), containing approximately 340,000 raw order records collected over 16 weeks.

The dataset includes:

- `orders.csv` – Order transactions and delivery information.
- `customers.csv` – Customer information.
- `stores.csv` – Store details.
- `riders.csv` – Rider information.
- `experiment_assignment.csv` – Free-delivery and control group assignments.
- `cost_sheet.json` – Business cost and margin information.
- `cost_rider_by_hour.csv` – Rider and hourly operational costs.

The dataset is maintained separately and is not currently included in this public repository.

## Data Cleaning and Preprocessing

The project performs the following preprocessing activities:

- Identifying and handling duplicate order records.
- Standardising inconsistent city names.
- Converting UTC and IST timestamps into Indian Standard Time.
- Removing test orders.
- Separating and processing refund records.
- Removing duplicate refund entries.
- Combining refund information with original orders.
- Filtering valid delivered orders.
- Creating additional time-based analytical features.

After preprocessing, the dataset contains **316,981 cleaned delivered orders**.

## Key Business Findings

The analysis evaluates 12 business questions covering operational performance, customer behaviour, profitability, data quality, and the free-delivery experiment.

### 1. Overall Performance

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Night order share | 16.89% |
| Night repeat rate | 85.72% |

### 2. Night vs Day Performance

| Metric | Night | Day |
|---|---:|---:|
| Average Order Value (AOV) | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Contribution margin/order | -₹24.36 | ₹94.88 |
| Refund rate | 2.72% | 1.81% |

### 3. City-Level Night Contribution Margin

| City | Contribution Margin/Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

Bengaluru has the least negative night contribution margin, while Hyderabad has the most negative.

### 4. Free-Delivery Experiment

The experiment compared customers assigned to the free-delivery group with customers assigned to the control group.

| Group | Assigned Users | Night Orders | Average Night Orders/User |
|---|---:|---:|---:|
| Control | 20,902 | 13,589 | 0.6501 |
| Free Delivery | 21,098 | 15,754 | 0.7467 |

**Observed increase in average night orders per assigned user: 14.85%.**

Free delivery increased night-time order activity, but this increase alone does not establish improved profitability.

### 5. Data Quality

- Duplicate order rows identified: 3,702.
- Rows containing UTC timestamps: 102,224.

## Business Recommendations

Based on the analysis, the following recommendations are proposed:

1. **Selective Expansion:** Continue midnight delivery selectively instead of expanding across all cities.
2. **City-Level Optimisation:** Investigate high operational costs in Hyderabad and Gurugram.
3. **Targeted Promotions:** Experiment with minimum order values and targeted free-delivery incentives.
4. **Operational Efficiency:** Optimise rider allocation and store operating costs during night hours.
5. **Customer Retention:** Evaluate whether increased night-time activity translates into long-term customer value.
6. **Profitability Monitoring:** Track contribution margin alongside order growth before making expansion decisions.

## Interactive Dashboard

An interactive dashboard was developed using Streamlit and Plotly.

It contains five major sections:

1. **Executive Overview** – Displays key business performance indicators.
2. **Night vs Day Analysis** – Compares order activity, AOV, delivery performance, and profitability.
3. **City Performance** – Examines city-level GMV and night contribution margins.
4. **Free Delivery Experiment** – Compares the performance of the experiment groups.
5. **Data Quality** – Displays duplicate records and timestamp-related data quality findings.

## How to Run the Project

### 1. Clone the Repository

```bash
git clone https://github.com/hitesh-1026/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Add the Dataset

Create a `data` folder in the project directory and place the authorised dataset files inside it.

The raw dataset is not included in this public repository.

### 5. Check the Dataset

```bash
python src/check_data.py
```

### 6. Clean the Data

```bash
python src/clean_data.py
```

### 7. Run the Analysis

```bash
python src/analyze.py
```

### 8. Launch the Interactive Dashboard

```bash
python -m streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## Project Outcome

This project demonstrates an end-to-end business analytics workflow, starting from raw data inspection and preprocessing to KPI calculation, interactive visualisation, and business recommendations.

It provides insights into the operational challenges and financial sustainability of midnight grocery delivery while evaluating the effect of free-delivery incentives on customer activity.

---

## Project Information

**Project Name:** Zippto Night Owl

**Competition:** India AI Open – Round 2

**Role:** Data Analyst (Build)

**Domain:** Data Analytics and Business Intelligence

**GitHub Repository:** https://github.com/hitesh-1026/Zippto-Night-Owl