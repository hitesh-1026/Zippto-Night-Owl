**# Zippto Night Owl – Midnight Grocery Delivery Analytics**



**## Project Overview**



**Zippto introduced midnight grocery delivery (12 AM–4 AM) across four cities. To encourage adoption, the company randomly assigned customers to either a free-delivery group or a control group.**



**This project analyses the experiment to understand customer behaviour, delivery performance, city-level profitability, and the financial impact of free delivery.**



**## Objectives**



**- Evaluate the performance of midnight grocery delivery.**

**- Compare night and daytime business performance.**

**- Measure contribution margin and profitability.**

**- Analyse customer retention and repeat behaviour.**

**- Evaluate the impact of free delivery using the experiment assignment.**

**- Identify cities requiring operational improvements.**



**## Technologies Used**



**- Python**

**- Pandas**

**- NumPy**

**- Plotly**

**- Streamlit**

**- Git and GitHub**



**## Project Structure**



**```text**

**Zippto\_Night\_Owl/**

**│**

**├── dashboard/**

**│   └── app.py**

**│**

**├── src/**

**│   ├── check\_data.py**

**│   ├── clean\_data.py**

**│   └── analyze.py**

**│**

**├── requirements.txt**

**├── .gitignore**

**└── README.md**

**```**



**\*\*Note:\*\* Dataset files are kept separate and are not currently included in the public repository.**



**## Data Processing**



**The project processes approximately 340,000 raw order records.**



**Key preprocessing activities:**

**- Handling duplicate order records.**

**- Standardising city names.**

**- Converting UTC and IST timestamps to Indian Standard Time.**

**- Removing test orders.**

**- Separating and processing refund records.**

**- Filtering valid delivered orders.**



**## Key Findings**



**| Metric | Result |**

**|---|---:|**

**| Cleaned delivered orders | 316,981 |**

**| Night order share | 16.89% |**

**| Night repeat rate | 85.72% |**

**| Night AOV | ₹475.08 |**

**| Day AOV | ₹575.30 |**

**| Night on-time delivery | 80.31% |**

**| Day on-time delivery | 66.58% |**

**| Night contribution margin/order | -₹24.36 |**

**| Day contribution margin/order | ₹94.88 |**

**| Free-delivery experiment lift | +14.85% |**



**## City-Level Insights**



**- Bengaluru has the least negative night contribution margin.**

**- Hyderabad has the most negative night contribution margin.**

**- Gurugram also requires profitability improvements.**

**- Night operations currently generate negative contribution margin per order.**



**## Business Recommendations**



**1. Continue night delivery selectively rather than expanding across all cities.**

**2. Investigate high operating costs in Hyderabad and Gurugram.**

**3. Experiment with minimum order values and targeted delivery incentives.**

**4. Optimise rider allocation and store operating costs.**

**5. Evaluate whether increased night orders translate into long-term customer value and profitability.**



**## Running the Project**



**### 1. Clone the repository**



**```bash**

**git clone https://github.com/hitesh-1026/Zippto-Night-Owl.git**

**cd Zippto-Night-Owl**

**```**



**### 2. Install dependencies**



**```bash**

**pip install -r requirements.txt**

**```**



**### 3. Add the authorised dataset**



**Place the required dataset files in the `data/` directory, following the dataset documentation. The dataset is not included in this repository.**



**### 4. Run data cleaning**



**```bash**

**python src/clean\_data.py**

**```**



**### 5. Run analysis**



**```bash**

**python src/analyze.py**

**```**



**### 6. Launch the dashboard**



**```bash**

**python -m streamlit run dashboard/app.py**

**```**



**## Interactive Dashboard**



**The Streamlit dashboard includes:**



**- Executive Overview**

**- Night vs Day Analysis**

**- City Performance**

**- Free Delivery Experiment**

**- Data Quality**



**## Project Outcome**



**This project demonstrates an end-to-end business analytics workflow, from raw data cleaning and KPI calculation to interactive visualisation and data-driven business recommendations.**



**---**



**\*\*Project:\*\* Zippto Night Owl**  

**\*\*Category:\*\* Data Analytics and Business Intelligence**  

**\*\*Repository:\*\* https://github.com/hitesh-1026/Zippto-Night-Owl**

