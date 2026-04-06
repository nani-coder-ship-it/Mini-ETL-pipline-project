"""
Configuration file for ETL Pipeline
Contains all constants and paths
"""

import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"

# File paths
SALES_CSV_FILE = RAW_DATA_DIR / "sales_data.csv"
DATABASE_FILE = DATABASE_DIR / "etl_database.db"
LOG_FILE = LOGS_DIR / "etl_pipeline.log"
PROCESSED_CSV_FILE = PROCESSED_DATA_DIR / "sales_processed.csv"

# Database configuration
DB_TABLE_NAME = "sales"

# Logging configuration
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"

# Data processing configuration
DATE_COLUMNS = ["order_date", "delivery_date"]
NUMERIC_COLUMNS = ["quantity", "unit_price", "total_amount"]
REQUIRED_COLUMNS = ["order_id", "customer_name", "product", "quantity", "unit_price", "order_date"]
