# Airbnb Market Intelligence Pipeline

> **Data Engineer Internship Assessment Project**

A modular end to end data engineering pipeline built using the **Inside Airbnb Amsterdam dataset**. This project demonstrates the complete analytical workflow from raw data ingestion to business insights using Python, DuckDB, SQL, Exploratory Data Analysis (EDA), and statistical testing.

---

# Main Deliverables

- [Final Assessment Report](reports/final_report.pdf)
- [Analytical SQL Queries](sql/analytical_queries.sql)
- [Data Dictionary](docs/data_dictionary.md)
- [Engineering Decision Log](docs/decision_log.md)
- [AI Usage Disclosure](docs/ai_usage_disclosure.md)

---

# Project Overview

The objective of this project is to design and implement a reproducible ETL pipeline capable of transforming raw Airbnb data into an analytical dataset suitable for business intelligence and decision-making.

The project demonstrates practical data engineering skills including:

- Configuration driven data ingestion
- Data cleaning and preprocessing
- Automated data quality validation
- Referential integrity checks
- Feature engineering
- DuckDB analytical database creation
- SQL based business analysis
- Exploratory Data Analysis (EDA)
- Statistical hypothesis testing
- Professional documentation

---

# Project Objectives

- Build a reproducible ETL pipeline
- Clean and validate Airbnb datasets
- Create an analytical data model
- Generate engineered business features
- Store analytical tables using DuckDB
- Perform reusable SQL analysis
- Produce business oriented visualisations
- Test business hypotheses statistically
- Deliver complete technical documentation

---

# Technology Stack

| Category | Technology |
|----------|------------|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | DuckDB |
| SQL | DuckDB SQL |
| Visualisation | Matplotlib |
| Statistics | SciPy |
| Notebook Environment | Jupyter Notebook |
| Configuration | YAML |

---

# Project Structure

```text
airbnb-market-intelligence/

├── config/
│   └── config.yaml
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── outputs/
│
├── database/
│   └── airbnb.duckdb
│
├── docs/
│   ├── ai_usage_disclosure.md
│   ├── assumptions.md
│   ├── data_dictionary.md
│   └── decision_log.md
│
├── notebooks/
│   ├── 01_data_familiarisation.ipynb
│   ├── 02_eda.ipynb
│   └── 03_statistical_analysis.ipynb
│
├── reports/
│   ├── figures/
│   └── final_report.pdf
│
├── sql/
│   └── analytical_queries.sql
│
├── src/
│   ├── __init__.py
│   ├── clean.py
│   ├── database.py
│   ├── ingest.py
│   ├── pipeline.py
│   ├── transform.py
│   └── validate.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

# Scope Summary

## Completed Work

- Configuration driven data ingestion
- Data profiling and familiarisation
- Data cleaning and standardisation
- Automated data quality validation
- Referential integrity filtering
- Feature engineering
- Parquet output generation
- DuckDB analytical database
- Reusable SQL analysis
- Exploratory Data Analysis
- Statistical hypothesis testing
- Technical documentation
- AI usage disclosure
- Final PDF report

## Incomplete or Deprioritised Work

The following optional areas were not completed:

- Multiple city comparison
- Machine learning price prediction
- Natural language processing of reviews
- Cloud deployment
- Docker containerisation
- Interactive dashboard
- Workflow orchestration using Airflow or Prefect

Due to the limited assessment timeframe and competing work commitments, the optional components were not completed. Priority was given to delivering a stable, reproducible, and well documented core data engineering pipeline, together with meaningful SQL, EDA, and statistical analysis.

---

# Recommended Review Order

For the clearest review experience, the project artifacts should be reviewed in the following order:

1. `README.md` - Project overview, setup instructions, scope, and key findings
2. `reports/final_report.pdf` - Full technical and business report
3. `src/pipeline.py` - End to end ETL pipeline entry point
4. `src/ingest.py` - Configuration driven ingestion logic
5. `src/clean.py` - Data cleaning and standardisation
6. `src/validate.py` - Automated data quality checks
7. `src/transform.py` - Feature engineering and analytical summaries
8. `sql/analytical_queries.sql` - Reusable business oriented SQL queries
9. `notebooks/01_data_familiarisation.ipynb`
10. `notebooks/02_eda.ipynb`
11. `notebooks/03_statistical_analysis.ipynb`
12. `docs/decision_log.md`
13. `docs/assumptions.md`
14. `docs/data_dictionary.md`
15. `docs/ai_usage_disclosure.md`

---

# Dataset

**Source**

[Inside Airbnb](https://insideairbnb.com/get-the-data/)

**City**

Amsterdam

**Datasets Used**

- listings
- calendar
- reviews
- neighbourhoods

---

# ETL Pipeline Workflow

```
Raw Airbnb Data
        │
        ▼
Configuration-driven Ingestion
        │
        ▼
Data Cleaning
        │
        ▼
Data Validation
        │
        ▼
Referential Integrity Checks
        │
        ▼
Feature Engineering
        │
        ▼
DuckDB Analytical Database
        │
        ▼
SQL Business Analysis
        │
        ▼
Exploratory Data Analysis
        │
        ▼
Statistical Analysis
        │
        ▼
Business Insights
```

---

# Data Quality Checks

The following automated validation rules were implemented:

- Duplicate listing IDs
- Duplicate review IDs
- Duplicate calendar keys
- Missing value assessment
- Invalid latitude values
- Invalid longitude values
- Negative prices
- Referential integrity between datasets
- Business rule validation

Validation reports are automatically generated during pipeline execution.

---

# Engineered Features

The pipeline generates several analytical features including:

- Occupancy Proxy
- Estimated Revenue Proxy
- Price per Bedroom
- Price per Guest
- Host Tenure
- Host Portfolio Segment
- Weekend Availability Rate
- Weekday Availability Rate
- Review Frequency
- Neighbourhood Price Benchmarks

---

# Analytical Database

DuckDB is used as the analytical database.

Permanent tables include:

- listing_master
- calendar_summary
- review_summary
- neighbourhood_summary

---

# SQL Business Analysis

The analytical SQL layer answers questions such as:

- Overall market overview
- Room type comparison
- Neighbourhood pricing
- Superhost comparison
- Host portfolio analysis
- Weekend vs weekday availability
- Supply concentration
- Revenue proxy analysis

All SQL queries are available in:

```text
sql/analytical_queries.sql
```

---

# Exploratory Data Analysis

Visualisations include:

- Listings by Room Type
- Listing Price Distribution
- Median Price by Room Type
- Median Price by Neighbourhood
- Occupancy Proxy by Room Type
- Host Portfolio Distribution
- Price vs Occupancy Proxy

---

# Sample Visualisations

## Listings by Room Type

![Listings by Room Type](reports/figures/figure_1_listings_by_room_type.png)

---

## Price Distribution

![Price Distribution](reports/figures/figure_2_price_distribution.png)

---

## Median Price by Neighbourhood

![Median Price by Neighbourhood](reports/figures/figure_4_median_price_by_neighbourhood.png)

---

# Statistical Analysis

Two business hypotheses were tested.

## Hypothesis 1

Entire home listings have higher advertised prices than private rooms.

**Result**

Supported.

- Mann–Whitney U Test
- p < 0.001
- Large practical effect

---

## Hypothesis 2

Superhosts have higher ratings than non superhosts.

**Result**

Not supported by the selected dataset.

---

# Key Findings

- Amsterdam contains over **10,000** Airbnb listings.
- Entire homes represent approximately **82%** of the market.
- Entire homes command substantially higher prices than private rooms.
- The top **10%** of hosts manage approximately **21%** of listings.
- Occupancy proxy varies across room types and neighbourhoods.
- Superhost status alone was not associated with higher review ratings.

---

# Reproducibility

## 1. Clone the repository

```bash
git clone https://github.com/Inupama/airbnb-market-intelligence.git
cd airbnb-market-intelligence
```

## 2. Create a virtual environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Git Bash

```bash
python -m venv .venv
source .venv/Scripts/activate
```

---

## 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

## 4. Download the Amsterdam Inside Airbnb dataset

Place the following files inside:

```text
data/raw/amsterdam/
```

Required files:

- listings.csv.gz
- calendar.csv.gz
- reviews.csv.gz
- neighbourhoods.csv

---

## 5. Run the ETL Pipeline

```bash
python src/pipeline.py
```

The pipeline performs:

- Data ingestion
- Data cleaning
- Validation
- Referential integrity checks
- Feature engineering
- Parquet generation
- DuckDB loading

---

## 6. Run the notebooks

Execute the notebooks in the following order:

1. 01_data_familiarisation.ipynb
2. 02_eda.ipynb
3. 03_statistical_analysis.ipynb

---

# Important Analytical Caveats

- Calendar unavailability is used as an **occupancy proxy** and should not be interpreted as confirmed bookings.
- Estimated revenue is calculated using listing price × unavailable days and represents an analytical proxy rather than actual host revenue.
- Calendar level prices were not available in the selected dataset.
- Prices above the 99th percentile were excluded from selected visualisations only, they remain in the analytical dataset.

---

# Documentation

Additional project documentation is available in the `docs/` directory.

- Data Dictionary
- Decision Log
- Assumptions
- AI Usage Disclosure

---

# Security and Privacy

- No API keys, passwords, access tokens, or credentials are included in this repository.
- Raw personal information is not used in the final analysis.
- Host and reviewer names are excluded from analytical outputs and business recommendations.
- The `.gitignore` file prevents local environments, raw datasets, cache files, and database files from being committed accidentally.

---

# Author

Prepared as part of the **Expernetic Data Engineer Internship Assessment**.