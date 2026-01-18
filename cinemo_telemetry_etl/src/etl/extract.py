"""
Extract module for Cinemo Telemetry ETL Pipeline.
Handles loading raw JSON telemetry logs from various sources.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_json_logs(file_path: str) -> List[Dict[str, Any]]:
    """
    Load telemetry logs from a JSON file.
    
    This function reads a JSON file containing telemetry events and returns them
    as a list of dictionaries. It includes error handling for malformed JSON and
    missing files.
    
    Args:
        file_path (str): Path to the JSON file containing telemetry logs.
    
    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each representing a telemetry event.
    
    Raises:
        FileNotFoundError: If the specified file does not exist.
        json.JSONDecodeError: If the JSON file is malformed.
    
    Example:
        >>> logs = load_json_logs('data/telemetry_logs.json')
        >>> print(f"Loaded {len(logs)} events")
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise FileNotFoundError(f"The file {file_path} does not exist.")
    
    try:
        with open(file_path, 'r') as f:
            logs = json.load(f)
        
        if not isinstance(logs, list):
            logger.warning("JSON file does not contain a list. Wrapping in a list.")
            logs = [logs]
        
        logger.info(f"Successfully loaded {len(logs)} telemetry events from {file_path}")
        return logs
    
    except json.JSONDecodeError as e:
        logger.error(f"Malformed JSON in file {file_path}: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error while loading {file_path}: {e}")
        raise


def load_json_logs_streaming(file_path: str, batch_size: int = 100):
    """
    Load telemetry logs from a JSON file in batches (for scalability).
    
    This generator function yields batches of telemetry events, which is useful
    for processing large files that don't fit in memory.
    
    Args:
        file_path (str): Path to the JSON file containing telemetry logs.
        batch_size (int): Number of events to yield per batch. Default is 100.
    
    Yields:
        List[Dict[str, Any]]: A batch of telemetry events.
    
    Example:
        >>> for batch in load_json_logs_streaming('data/telemetry_logs.json', batch_size=50):
        ...     process_batch(batch)
    """
    logs = load_json_logs(file_path)
    
    for i in range(0, len(logs), batch_size):
        batch = logs[i : i + batch_size]
        logger.info(f"Yielding batch of {len(batch)} events")
        yield batch
