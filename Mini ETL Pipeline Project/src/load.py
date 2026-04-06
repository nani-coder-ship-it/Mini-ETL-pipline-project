"""
LOAD Module
Stores processed data into SQLite database
"""

import pandas as pd
import sqlite3
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_data_to_sqlite(df, database_file, table_name):
    """
    Load dataframe into SQLite database.
    
    Args:
        df (pd.DataFrame): Dataframe to load
        database_file (str or Path): Path to SQLite database file
        table_name (str): Name of the table to create/append
        
    Returns:
        bool: True if successful, False otherwise
        
    Raises:
        sqlite3.Error: If database operation fails
    """
    try:
        database_file = Path(database_file)
        
        # Create parent directory if not exists
        database_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Connect to database
        conn = sqlite3.connect(database_file)
        cursor = conn.cursor()
        
        logger.info(f"Connected to database: {database_file}")
        
        # Check if table exists
        table_exists = check_table_exists(cursor, table_name)
        
        if table_exists:
            logger.info(f"Table '{table_name}' already exists. Appending data...")
            # Get existing column count for validation
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            existing_count = cursor.fetchone()[0]
            logger.info(f"  Existing records: {existing_count}")
        else:
            logger.info(f"Creating new table: {table_name}")
        
        # Write dataframe to SQL
        df.to_sql(table_name, conn, if_exists='append', index=False)
        
        # Verify data was inserted
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        total_records = cursor.fetchone()[0]
        logger.info(f"[SUCCESS] Successfully loaded {len(df)} new records")
        logger.info(f"  Total records in table '{table_name}': {total_records}")
        
        # Get table schema
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        logger.info(f"  Table schema: {[col[1] for col in columns]}")
        
        # Commit and close
        conn.commit()
        conn.close()
        
        logger.info(f"[SUCCESS] Data successfully loaded to {database_file}")
        return True
    
    except sqlite3.Error as e:
        logger.error(f"[ERROR] Database error: {e}")
        raise
    
    except Exception as e:
        logger.error(f"[ERROR] Unexpected error during load: {e}")
        raise
    
    finally:
        if 'conn' in locals():
            conn.close()


def check_table_exists(cursor, table_name):
    """
    Check if table exists in database.
    
    Args:
        cursor (sqlite3.Cursor): Database cursor
        table_name (str): Table name to check
        
    Returns:
        bool: True if table exists, False otherwise
    """
    try:
        cursor.execute(f"SELECT 1 FROM {table_name} LIMIT 1")
        return True
    except sqlite3.OperationalError:
        return False


def validate_database(database_file, table_name):
    """
    Validate that data was correctly loaded to database.
    
    Args:
        database_file (str or Path): Path to SQLite database file
        table_name (str): Name of the table
        
    Returns:
        dict: Validation results
    """
    try:
        conn = sqlite3.connect(database_file)
        cursor = conn.cursor()
        
        # Check row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        
        # Get column info
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        # Get sample data
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
        sample_data = cursor.fetchall()
        
        conn.close()
        
        result = {
            "table_exists": True,
            "row_count": row_count,
            "columns": column_names,
            "column_count": len(columns),
            "sample_data": sample_data
        }
        
        logger.info(f"[SUCCESS] Database validation successful")
        logger.info(f"  Rows: {row_count}, Columns: {len(columns)}")
        
        return result
    
    except Exception as e:
        logger.error(f"[ERROR] Database validation failed: {e}")
        result = {"table_exists": False, "error": str(e)}
        return result


def create_database_schema(database_file, table_name):
    """
    Create database schema with proper data types.
    (Optional: for manual schema creation if needed)
    
    Args:
        database_file (str or Path): Path to SQLite database file
        table_name (str): Name of the table
        
    Returns:
        bool: True if successful
    """
    try:
        conn = sqlite3.connect(database_file)
        cursor = conn.cursor()
        
        # This is a placeholder - actual schema creation happens via pandas.to_sql()
        logger.info(f"Database schema ready at {database_file}")
        
        conn.close()
        return True
    
    except Exception as e:
        logger.error(f"✗ Error creating schema: {e}")
        raise
