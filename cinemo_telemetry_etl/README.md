# Cinemo Telemetry ETL Pipeline

## Project Overview
This project implements a modular and scalable ETL (Extract, Transform, Load) pipeline for processing in-vehicle infotainment telemetry data. The goal is to transform raw, semi-structured JSON logs into a clean, structured format suitable for downstream analytics and AI model development.

## Project Structure
```
cinemo_telemetry_etl/
├── data/
│   └── telemetry_logs.json
├── notebooks/
│   └── 01_exploratory_analysis.ipynb
├── src/
│   ├── __init__.py
│   ├── etl/
│   │   ├── __init__.py
│   │   ├── extract.py
│   │   ├── transform.py
│   │   └── load.py
│   └── main.py
├── tests/
│   ├── __init__.py
│   └── test_transform.py
├── requirements.txt
└── README.md
```

## Features
*   **Modular Design**: Clear separation of concerns with dedicated modules for extraction, transformation, and loading.
*   **Data Cleaning**: Handles missing values, flattens nested JSON structures, and removes duplicate records.
*   **Data Aggregation**: Aggregates events by region and type, and identifies top active cars.
*   **Scalability Considerations**: Includes a streaming extraction function and discusses options for large-scale data processing.
*   **Testable Code**: Unit tests for core transformation logic to ensure data integrity.
*   **Exploratory Analysis**: Jupyter notebook for initial data understanding and visualization.

## Setup and Installation

1.  **Clone the repository (if applicable)**:
    ```bash
    git clone <repository_url>
    cd cinemo_telemetry_etl
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Running the ETL Pipeline
To run the complete ETL pipeline, execute the `main.py` script:

```bash
python src/main.py
```

This will:
1.  Load `telemetry_logs.json` from the `data/` directory.
2.  Clean, flatten, and transform the data.
3.  Generate aggregated insights (events by region/type, top active cars).
4.  Save the processed data (`processed_telemetry.csv`) and aggregated results (`aggregation_by_region_and_type.csv`, `top_active_cars.csv`) into the `output/` directory.

### Exploring the Data
The `notebooks/01_exploratory_analysis.ipynb` notebook provides an interactive environment to understand the raw data and the effects of the transformation steps. You can open it using Jupyter Notebook or JupyterLab:

```bash
jupyter notebook notebooks/01_exploratory_analysis.ipynb
# or
jupyter lab notebooks/01_exploratory_analysis.ipynb
```

## Running Tests
To ensure the correctness of the transformation logic, you can run the unit tests:

```bash
python -m unittest tests/test_transform.py
```

## Scalability Considerations
For handling larger datasets (e.g., 100GB+ per day), consider integrating with big data technologies:
*   **Distributed Processing**: Apache Spark, Dask.
*   **Workflow Orchestration**: Apache Airflow, Prefect.
*   **Cloud-Native Services**: AWS Glue, Google Dataflow, Azure Data Factory.
*   **Data Storage**: Utilize data lakes (e.g., S3, GCS) and data warehouses (e.g., Snowflake, Databricks, BigQuery) for efficient storage and querying.

## Author
Manus AI
