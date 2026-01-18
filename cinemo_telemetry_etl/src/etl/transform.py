"""
Transform module for Cinemo Telemetry ETL Pipeline.
Handles data cleaning, flattening, and aggregation.
"""

import logging
import pandas as pd
from typing import List, Dict, Any, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def clean_and_flatten_data(logs: List[Dict[str, Any]], drop_missing_car_id: bool = True) -> pd.DataFrame:
    """
    Clean and flatten telemetry logs into a structured DataFrame.
    
    This function performs the following transformations:
    1. Converts the list of dictionaries into a pandas DataFrame.
    2. Flattens nested 'metadata' field into separate columns.
    3. Converts 'timestamp' to datetime format.
    4. Handles missing 'car_id' values (either drops or flags them).
    5. Removes duplicate records.
    
    Args:
        logs (List[Dict[str, Any]]): Raw telemetry logs from the extraction phase.
        drop_missing_car_id (bool): If True, drops rows with missing car_id.
                                     If False, flags them with a placeholder value.
    
    Returns:
        pd.DataFrame: Cleaned and flattened DataFrame.
    
    Example:
        >>> logs = load_json_logs('data/telemetry_logs.json')
        >>> df = clean_and_flatten_data(logs)
        >>> print(df.head())
    """
    logger.info("Starting data cleaning and flattening...")
    
    # Convert to DataFrame
    df = pd.DataFrame(logs)
    logger.info(f"Initial DataFrame shape: {df.shape}")
    
    # Flatten metadata
    if 'metadata' in df.columns:
        metadata_df = pd.json_normalize(df['metadata'])
        df = pd.concat([df.drop(columns=['metadata']), metadata_df], axis=1)
        logger.info("Metadata flattened successfully")
    
    # Convert timestamp to datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        logger.info("Timestamp converted to datetime")
    
    # Handle missing car_id
    missing_car_id_count = df['car_id'].isna().sum()
    if missing_car_id_count > 0:
        logger.warning(f"Found {missing_car_id_count} rows with missing car_id")
        if drop_missing_car_id:
            df = df.dropna(subset=['car_id'])
            logger.info(f"Dropped {missing_car_id_count} rows with missing car_id")
        else:
            df['car_id'] = df['car_id'].fillna('UNKNOWN')
            logger.info(f"Flagged {missing_car_id_count} rows with 'UNKNOWN' car_id")
    
    # Remove duplicates
    duplicates_count = df.duplicated().sum()
    if duplicates_count > 0:
        logger.warning(f"Found {duplicates_count} duplicate rows")
        df = df.drop_duplicates()
        logger.info(f"Removed {duplicates_count} duplicate rows")
    
    logger.info(f"Final DataFrame shape after cleaning: {df.shape}")
    return df


def aggregate_by_region_and_type(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate telemetry data by region and event type.
    
    This function groups the telemetry data by 'region' and 'event_type',
    counting the number of events in each group.
    
    Args:
        df (pd.DataFrame): Cleaned telemetry DataFrame.
    
    Returns:
        pd.DataFrame: Aggregated DataFrame with columns ['region', 'event_type', 'event_count'].
    
    Example:
        >>> df = clean_and_flatten_data(logs)
        >>> aggregated = aggregate_by_region_and_type(df)
        >>> print(aggregated)
    """
    logger.info("Aggregating data by region and event type...")
    
    aggregated = df.groupby(['region', 'event_type']).size().reset_index(name='event_count')
    aggregated = aggregated.sort_values('event_count', ascending=False)
    
    logger.info(f"Aggregation complete. Result shape: {aggregated.shape}")
    return aggregated


def get_top_active_cars(df: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """
    Identify the top N most active cars based on event count.
    
    This function groups the telemetry data by 'car_id' and counts the number
    of events for each car, returning the top N most active cars.
    
    Args:
        df (pd.DataFrame): Cleaned telemetry DataFrame.
        top_n (int): Number of top cars to return. Default is 5.
    
    Returns:
        pd.DataFrame: DataFrame with columns ['car_id', 'event_count'], sorted in descending order.
    
    Example:
        >>> df = clean_and_flatten_data(logs)
        >>> top_cars = get_top_active_cars(df, top_n=10)
        >>> print(top_cars)
    """
    logger.info(f"Identifying top {top_n} most active cars...")
    
    top_cars = df.groupby('car_id').size().reset_index(name='event_count')
    top_cars = top_cars.sort_values('event_count', ascending=False).head(top_n)
    
    logger.info(f"Top {top_n} cars identified. Result shape: {top_cars.shape}")
    return top_cars


def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate the quality of the cleaned data.
    
    This function performs a series of data quality checks and returns a
    report of potential issues.
    
    Args:
        df (pd.DataFrame): Cleaned telemetry DataFrame.
    
    Returns:
        Dict[str, Any]: A dictionary containing data quality metrics.
    
    Example:
        >>> df = clean_and_flatten_data(logs)
        >>> quality_report = validate_data_quality(df)
        >>> print(quality_report)
    """
    logger.info("Validating data quality...")
    
    quality_report = {
        'total_records': len(df),
        'missing_values': df.isna().sum().to_dict(),
        'duplicate_records': df.duplicated().sum(),
        'date_range': {
            'min': df['timestamp'].min() if 'timestamp' in df.columns else None,
            'max': df['timestamp'].max() if 'timestamp' in df.columns else None,
        },
        'unique_regions': df['region'].nunique() if 'region' in df.columns else 0,
        'unique_event_types': df['event_type'].nunique() if 'event_type' in df.columns else 0,
        'unique_cars': df['car_id'].nunique() if 'car_id' in df.columns else 0,
    }
    
    logger.info(f"Data quality report: {quality_report}")
    return quality_report
