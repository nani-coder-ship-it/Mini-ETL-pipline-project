"""
TRANSFORM Module
Cleans and processes data (handles missing values, formats dates, etc.)
"""

import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def transform_data(df, date_columns=None, numeric_columns=None):
    """
    Transform and clean the dataframe.
    
    Args:
        df (pd.DataFrame): Raw dataframe
        date_columns (list): Columns to convert to datetime
        numeric_columns (list): Columns to convert to numeric
        
    Returns:
        pd.DataFrame: Cleaned dataframe
    """
    try:
        df = df.copy()
        logger.info("Starting data transformation...")
        
        # Step 1: Handle missing values
        logger.info(f"Found missing values:\n{df.isnull().sum()}")
        df = handle_missing_values(df)
        
        # Step 2: Convert date columns
        if date_columns:
            for col in date_columns:
                if col in df.columns:
                    df = convert_date_column(df, col)
        
        # Step 3: Convert numeric columns
        if numeric_columns:
            for col in numeric_columns:
                if col in df.columns:
                    df = convert_numeric_column(df, col)
        
        # Step 4: Remove duplicates
        initial_rows = len(df)
        df = df.drop_duplicates()
        removed_duplicates = initial_rows - len(df)
        if removed_duplicates > 0:
            logger.info(f"[SUCCESS] Removed {removed_duplicates} duplicate rows")
        
        # Step 5: Data validation
        df = validate_and_clean_data(df)
        
        logger.info(f"[SUCCESS] Transformation complete! Final shape: {df.shape}")
        return df
    
    except Exception as e:
        logger.error(f"✗ Error during transformation: {e}")
        raise


def handle_missing_values(df):
    """
    Handle missing values in dataframe.
    Strategy: Fill forward/backward or drop based on column importance
    
    Args:
        df (pd.DataFrame): DataFrame with potential missing values
        
    Returns:
        pd.DataFrame: DataFrame with handled missing values
    """
    before_rows = len(df)
    
    # Drop rows where critical columns are missing
    critical_cols = ["order_id", "customer_name", "product", "quantity", "unit_price"]
    critical_cols = [col for col in critical_cols if col in df.columns]
    
    if critical_cols:
        df = df.dropna(subset=critical_cols)
    
    after_rows = len(df)
    dropped = before_rows - after_rows
    
    if dropped > 0:
        logger.info(f"[SUCCESS] Dropped {dropped} rows with missing critical values")
    
    # Fill other missing values
    for col in df.columns:
        if df[col].isnull().sum() > 0:
            if df[col].dtype.kind in 'if':  # numeric
                df[col] = df[col].fillna(df[col].mean())
                logger.info(f"  Filled {col} with mean value")
            else:  # string
                df[col] = df[col].fillna("Unknown")
                logger.info(f"  Filled {col} with 'Unknown'")
    
    return df


def convert_date_column(df, col_name):
    """
    Convert column to datetime format.
    
    Args:
        df (pd.DataFrame): DataFrame
        col_name (str): Column name
        
    Returns:
        pd.DataFrame: DataFrame with converted column
    """
    try:
        df[col_name] = pd.to_datetime(df[col_name], format='%Y-%m-%d', errors='coerce')
        logger.info(f"[SUCCESS] Converted {col_name} to datetime format")
    except Exception as e:
        logger.warning(f"[WARNING] Could not convert {col_name} to datetime: {e}")
    
    return df


def convert_numeric_column(df, col_name):
    """
    Convert column to numeric format.
    
    Args:
        df (pd.DataFrame): DataFrame
        col_name (str): Column name
        
    Returns:
        pd.DataFrame: DataFrame with converted column
    """
    try:
        df[col_name] = pd.to_numeric(df[col_name], errors='coerce')
        logger.info(f"[SUCCESS] Converted {col_name} to numeric format")
    except Exception as e:
        logger.warning(f"[WARNING] Could not convert {col_name} to numeric: {e}")
    
    return df


def validate_and_clean_data(df):
    """
    Additional data validation and cleaning.
    
    Args:
        df (pd.DataFrame): DataFrame to validate
        
    Returns:
        pd.DataFrame: Cleaned DataFrame
    """
    # Remove rows where numeric columns are negative (if they shouldn't be)
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    
    for col in numeric_cols:
        negative_count = (df[col] < 0).sum()
        if negative_count > 0:
            logger.warning(f"[WARNING] Found {negative_count} negative values in {col}")
            # Keep them as they might be valid discounts/adjustments
    
    logger.info(f"[SUCCESS] Data validation passed. Final records: {len(df)}")
    return df


def get_transform_summary(df_before, df_after):
    """
    Generate summary of transformation changes.
    
    Args:
        df_before (pd.DataFrame): Original dataframe
        df_after (pd.DataFrame): Transformed dataframe
        
    Returns:
        str: Summary string
    """
    summary = f"""
    ========== TRANSFORMATION SUMMARY ==========
    Original rows: {len(df_before)} -> Processed rows: {len(df_after)}
    Rows removed: {len(df_before) - len(df_after)}
    Original columns: {df_before.shape[1]} -> Processed columns: {df_after.shape[1]}
    ==========================================
    """
    return summary
