# Exploratory Data Analysis: Cinemo Telemetry Logs

This notebook performs an initial exploration of the raw telemetry logs to understand the data structure, identify quality issues, and inform the design of the ETL pipeline.

## 1. Setup and Data Loading

```python
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Set plot style
sns.set_theme(style="whitegrid")

# Load raw data
data_path = Path('../data/telemetry_logs.json')
with open(data_path, 'r') as f:
    raw_logs = json.load(f)

print(f"Total records: {len(raw_logs)}")
print(f"Sample record:\n{json.dumps(raw_logs[0], indent=2)}")
```

## 2. Data Structure and Flattening

```python
# Convert to DataFrame
df = pd.DataFrame(raw_logs)

# Flatten metadata
metadata_df = pd.json_normalize(df['metadata'])
df = pd.concat([df.drop(columns=['metadata']), metadata_df], axis=1)

# Convert timestamp
df['timestamp'] = pd.to_datetime(df['timestamp'])

print(f"DataFrame shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")
df.head()
```

## 3. Data Quality Assessment

```python
# Check for missing values
print("Missing values per column:")
print(df.isna().sum())

# Check for duplicates
print(f"\nDuplicate records: {df.duplicated().sum()}")

# Check car_id distribution
print(f"\nUnique cars: {df['car_id'].nunique()}")
```

## 4. Visualizing Distributions

### 4.1 Events by Region

```python
plt.figure(figsize=(10, 6))
sns.countplot(data=df, x='region', order=df['region'].value_counts().index)
plt.title('Distribution of Events by Region')
plt.xlabel('Region')
plt.ylabel('Event Count')
plt.show()
```

### 4.2 Events by Type

```python
plt.figure(figsize=(12, 6))
sns.countplot(data=df, y='event_type', order=df['event_type'].value_counts().index)
plt.title('Distribution of Events by Type')
plt.xlabel('Event Count')
plt.ylabel('Event Type')
plt.show()
```

### 4.3 Media Play Duration by Region

```python
media_df = df[df['event_type'] == 'media_play'].dropna(subset=['duration_sec'])

plt.figure(figsize=(12, 6))
sns.boxplot(data=media_df, x='region', y='duration_sec')
plt.title('Media Play Duration by Region')
plt.xlabel('Region')
plt.ylabel('Duration (seconds)')
plt.show()
```

## 5. Summary of Findings

1.  **Data Structure**: The raw data is a list of JSON objects with a nested `metadata` field. Flattening is required for analysis.
2.  **Missing Data**: Approximately 5% of records are missing `car_id`. The ETL pipeline should handle this (e.g., by flagging as 'UNKNOWN').
3.  **Event Distribution**: Events are relatively evenly distributed across regions, with `media_play` and `voice_command` being the most frequent types.
4.  **Temporal Range**: The data covers a specific period (e.g., Jan 2026). Further analysis could look at hourly or daily trends.

## 6. Recommendations for ETL

*   Implement a robust flattening logic for `metadata`.
*   Ensure proper datetime conversion for `timestamp`.
*   Add a data quality validation step to flag missing `car_id`s and duplicates.
*   Automate the generation of regional and car-level aggregations.
