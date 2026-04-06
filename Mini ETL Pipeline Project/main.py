"""
MAIN Module - ETL Pipeline Orchestrator
Coordinates Extract → Transform → Load pipeline
"""

import logging
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from extract import extract_data, validate_data_schema
from transform import transform_data, get_transform_summary
from load import load_data_to_sqlite, validate_database

import config  # Import configuration


def setup_logging():
    """
    Setup logging configuration.
    Logs to both file and console.
    """
    # Create logs directory if not exists
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=config.LOG_LEVEL,
        format=config.LOG_FORMAT,
        handlers=[
            logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("[START] ETL Pipeline Started")
    logger.info("=" * 60)
    return logger


def run_etl_pipeline():
    """
    Execute the complete ETL pipeline.
    
    Returns:
        bool: True if successful, False otherwise
    """
    logger = setup_logging()
    
    try:
        # ===== EXTRACT STAGE =====
        logger.info("\n[EXTRACT] Extract Stage")
        logger.info("-" * 60)
        
        if not config.SALES_CSV_FILE.exists():
            raise FileNotFoundError(f"CSV file not found: {config.SALES_CSV_FILE}")
        
        raw_df = extract_data(config.SALES_CSV_FILE)
        
        # Validate schema
        if not validate_data_schema(raw_df, config.REQUIRED_COLUMNS):
            raise ValueError("Data schema validation failed")
        
        
        # ===== TRANSFORM STAGE =====
        logger.info("\n[TRANSFORM] Transform Stage")
        logger.info("-" * 60)
        
        transformed_df = transform_data(
            raw_df,
            date_columns=config.DATE_COLUMNS,
            numeric_columns=config.NUMERIC_COLUMNS
        )
        
        # Print transformation summary
        summary = get_transform_summary(raw_df, transformed_df)
        logger.info(summary)
        
        
        # ===== LOAD STAGE =====
        logger.info("\n[LOAD] Load Stage")
        logger.info("-" * 60)
        
        # Create database directory if not exists
        config.DATABASE_DIR.mkdir(parents=True, exist_ok=True)
        
        load_data_to_sqlite(
            transformed_df,
            config.DATABASE_FILE,
            config.DB_TABLE_NAME
        )
        
        
        # ===== VALIDATION STAGE =====
        logger.info("\n[VALIDATE] Validation Stage")
        logger.info("-" * 60)
        
        validation_result = validate_database(
            config.DATABASE_FILE,
            config.DB_TABLE_NAME
        )
        
        if validation_result.get("table_exists"):
            logger.info(f"[SUCCESS] Database validation passed!")
            logger.info(f"  Total records: {validation_result['row_count']}")
            logger.info(f"  Columns: {len(validation_result['columns'])}")
        else:
            raise Exception("Database validation failed")
        
        
        # ===== SUCCESS =====
        logger.info("\n" + "=" * 60)
        logger.info("[SUCCESS] ETL Pipeline Completed Successfully!")
        logger.info("=" * 60)
        logger.info(f"Database location: {config.DATABASE_FILE}")
        logger.info(f"Logs location: {config.LOG_FILE}")
        logger.info("=" * 60 + "\n")
        
        return True
    
    except FileNotFoundError as e:
        logger.error(f"\n[ERROR] FILE ERROR: {e}")
        return False
    
    except ValueError as e:
        logger.error(f"\n[ERROR] VALIDATION ERROR: {e}")
        return False
    
    except Exception as e:
        logger.error(f"\n[ERROR] PIPELINE ERROR: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = run_etl_pipeline()
    sys.exit(0 if success else 1)
