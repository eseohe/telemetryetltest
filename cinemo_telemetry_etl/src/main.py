"""
Main entry point for the Cinemo Telemetry ETL Pipeline.
Orchestrates the extraction, transformation, and loading of telemetry data.
"""

import logging
import sys
from pathlib import Path

# Add the src directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from etl.extract import load_json_logs
from etl.transform import clean_and_flatten_data, aggregate_by_region_and_type, get_top_active_cars, validate_data_quality
from etl.load import save_to_csv, save_aggregations

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_etl_pipeline(input_file: str, output_dir: str = 'output') -> dict:
    """
    Run the complete ETL pipeline.
    
    This function orchestrates the entire ETL process:
    1. Extract: Load raw JSON logs
    2. Transform: Clean, flatten, and aggregate data
    3. Load: Save processed data to CSV files
    
    Args:
        input_file (str): Path to the input JSON file containing raw telemetry logs.
        output_dir (str): Directory where output files will be saved. Default is 'output'.
    
    Returns:
        dict: A dictionary containing pipeline execution summary and statistics.
    
    Example:
        >>> result = run_etl_pipeline('data/telemetry_logs.json', output_dir='output')
        >>> print(result)
    """
    logger.info("=" * 80)
    logger.info("Starting Cinemo Telemetry ETL Pipeline")
    logger.info("=" * 80)
    
    try:
        # ===== EXTRACT =====
        logger.info("\n[PHASE 1: EXTRACTION]")
        logs = load_json_logs(input_file)
        logger.info(f"Extracted {len(logs)} telemetry events")
        
        # ===== TRANSFORM =====
        logger.info("\n[PHASE 2: TRANSFORMATION]")
        
        # Clean and flatten
        df_cleaned = clean_and_flatten_data(logs, drop_missing_car_id=False)
        logger.info(f"Cleaned DataFrame has {len(df_cleaned)} rows and {len(df_cleaned.columns)} columns")
        
        # Validate data quality
        quality_report = validate_data_quality(df_cleaned)
        logger.info(f"Data Quality Report: {quality_report}")
        
        # Aggregate by region and event type
        aggregated = aggregate_by_region_and_type(df_cleaned)
        logger.info(f"Aggregation by region and event type:\n{aggregated.to_string()}")
        
        # Get top active cars
        top_cars = get_top_active_cars(df_cleaned, top_n=5)
        logger.info(f"Top 5 most active cars:\n{top_cars.to_string()}")
        
        # ===== LOAD =====
        logger.info("\n[PHASE 3: LOADING]")
        
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Save processed data
        save_to_csv(df_cleaned, f'{output_dir}/processed_telemetry.csv')
        save_aggregations(aggregated, top_cars, output_dir)
        
        logger.info("\n" + "=" * 80)
        logger.info("ETL Pipeline completed successfully!")
        logger.info("=" * 80)
        
        # Return summary
        summary = {
            'status': 'SUCCESS',
            'input_file': input_file,
            'output_dir': output_dir,
            'records_extracted': len(logs),
            'records_processed': len(df_cleaned),
            'data_quality_report': quality_report,
            'aggregation_summary': {
                'total_region_event_combinations': len(aggregated),
                'top_5_cars': top_cars.to_dict('records'),
            }
        }
        
        return summary
    
    except Exception as e:
        logger.error(f"ETL Pipeline failed with error: {e}", exc_info=True)
        return {
            'status': 'FAILED',
            'error': str(e)
        }


if __name__ == '__main__':
    # Run the pipeline
    result = run_etl_pipeline(
        input_file='data/telemetry_logs.json',
        output_dir='output'
    )
    
    # Print summary
    print("\n" + "=" * 80)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 80)
    print(f"Status: {result['status']}")
    if result['status'] == 'SUCCESS':
        print(f"Records Extracted: {result['records_extracted']}")
        print(f"Records Processed: {result['records_processed']}")
        print(f"Output Directory: {result['output_dir']}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
    print("=" * 80)
