"""
Load module for Cinemo Telemetry ETL Pipeline.
Handles saving processed data to various output formats.
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def save_to_csv(df: pd.DataFrame, output_path: str, index: bool = False) -> None:
    """
    Save a DataFrame to a CSV file.
    
    This function writes a pandas DataFrame to a CSV file with proper error
    handling and logging. It creates the output directory if it doesn't exist.
    
    Args:
        df (pd.DataFrame): The DataFrame to save.
        output_path (str): Path where the CSV file will be saved.
        index (bool): Whether to write row indices. Default is False.
    
    Returns:
        None
    
    Raises:
        IOError: If the file cannot be written.
    
    Example:
        >>> df = clean_and_flatten_data(logs)
        >>> save_to_csv(df, 'output/processed_telemetry.csv')
    """
    output_path = Path(output_path)
    
    try:
        # Create parent directories if they don't exist
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save to CSV
        df.to_csv(output_path, index=index)
        logger.info(f"Successfully saved {len(df)} rows to {output_path}")
    
    except IOError as e:
        logger.error(f"Failed to write CSV to {output_path}: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error while saving to {output_path}: {e}")
        raise


def save_to_parquet(df: pd.DataFrame, output_path: str) -> None:
    """
    Save a DataFrame to a Parquet file (for better compression and performance).
    
    Parquet is a columnar storage format that is more efficient for large datasets
    and is widely supported by big data tools like Spark and Dask.
    
    Args:
        df (pd.DataFrame): The DataFrame to save.
        output_path (str): Path where the Parquet file will be saved.
    
    Returns:
        None
    
    Raises:
        IOError: If the file cannot be written.
    
    Example:
        >>> df = clean_and_flatten_data(logs)
        >>> save_to_parquet(df, 'output/processed_telemetry.parquet')
    """
    output_path = Path(output_path)
    
    try:
        # Create parent directories if they don't exist
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save to Parquet
        df.to_parquet(output_path, index=False)
        logger.info(f"Successfully saved {len(df)} rows to {output_path}")
    
    except Exception as e:
        logger.error(f"Failed to write Parquet to {output_path}: {e}")
        raise


def save_aggregations(aggregated_df: pd.DataFrame, top_cars_df: pd.DataFrame, 
                      output_dir: str) -> None:
    """
    Save aggregated results to separate CSV files.
    
    This function saves both the region/event_type aggregation and the top cars
    analysis to separate CSV files in the specified output directory.
    
    Args:
        aggregated_df (pd.DataFrame): Aggregated data by region and event type.
        top_cars_df (pd.DataFrame): Top active cars data.
        output_dir (str): Directory where the CSV files will be saved.
    
    Returns:
        None
    
    Example:
        >>> aggregated = aggregate_by_region_and_type(df)
        >>> top_cars = get_top_active_cars(df)
        >>> save_aggregations(aggregated, top_cars, 'output/')
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        save_to_csv(aggregated_df, output_dir / 'aggregation_by_region_and_type.csv')
        save_to_csv(top_cars_df, output_dir / 'top_active_cars.csv')
        logger.info(f"Successfully saved aggregations to {output_dir}")
    
    except Exception as e:
        logger.error(f"Failed to save aggregations: {e}")
        raise
