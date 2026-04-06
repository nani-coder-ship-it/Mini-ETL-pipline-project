"""
EXTRACT Module
Reads data from CSV files with error handling
"""

import pandas as pd
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_data(csv_file_path):
    """
    Extract data from CSV file.
    
    Args:
        csv_file_path (str or Path): Path to the CSV file
        
    Returns:
        pd.DataFrame: Extracted data
        
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        pd.errors.EmptyDataError: If CSV file is empty
    """
    try:
        csv_file_path = Path(csv_file_path)
        
        # Check if file exists
        if not csv_file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}")
        
        # Check if file is empty
        if csv_file_path.stat().st_size == 0:
            raise pd.errors.EmptyDataError(f"CSV file is empty: {csv_file_path}")
        
        # Read CSV
        df = pd.read_csv(csv_file_path)
        
        logger.info(f"[SUCCESS] Successfully extracted data from {csv_file_path}")
        logger.info(f"  Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        logger.info(f"  Columns: {list(df.columns)}")
        
        return df
    
    except FileNotFoundError as e:
        logger.error(f"[ERROR] File Error: {e}")
        raise
    
    except pd.errors.EmptyDataError as e:
        logger.error(f"[ERROR] Empty File Error: {e}")
        raise
    
    except Exception as e:
        logger.error(f"[ERROR] Unexpected error during extraction: {e}")
        raise


def validate_data_schema(df, required_columns):
    """
    Validate that dataframe has required columns.
    
    Args:
        df (pd.DataFrame): DataFrame to validate
        required_columns (list): List of required column names
        
    Returns:
        bool: True if valid, False otherwise
    """
    missing_columns = set(required_columns) - set(df.columns)
    
    if missing_columns:
        logger.warning(f"[WARNING] Missing columns: {missing_columns}")
        return False
    
    logger.info(f"[SUCCESS] Data schema validation passed")
    return True
