"""
ANALYSIS Module
Performs SQL queries and generates visualizations
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import logging
from pathlib import Path
import sys

import config


def setup_logging_analysis():
    """Setup logging for analysis"""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(config.LOG_FORMAT))
    logger.addHandler(handler)
    return logger


logger = setup_logging_analysis()


def connect_database(database_file):
    """
    Connect to SQLite database.
    
    Args:
        database_file (str or Path): Path to database file
        
    Returns:
        sqlite3.Connection: Database connection
    """
    try:
        conn = sqlite3.connect(database_file)
        logger.info(f"[SUCCESS] Connected to database: {database_file}")
        return conn
    except sqlite3.Error as e:
        logger.error(f"[ERROR] Connection error: {e}")
        raise


def query_total_sales(conn, table_name):
    """Get total sales amount"""
    query = f"SELECT SUM(total_amount) as total_sales FROM {table_name}"
    result = pd.read_sql_query(query, conn)
    return result.iloc[0]['total_sales']


def query_sales_by_product(conn, table_name):
    """Get sales breakdown by product"""
    query = f"""
    SELECT product, 
           COUNT(*) as order_count,
           SUM(quantity) as total_quantity,
           SUM(total_amount) as revenue
    FROM {table_name}
    GROUP BY product
    ORDER BY revenue DESC
    """
    return pd.read_sql_query(query, conn)


def query_sales_by_customer(conn, table_name):
    """Get top customers by spending"""
    query = f"""
    SELECT customer_name,
           COUNT(*) as order_count,
           SUM(total_amount) as total_spent
    FROM {table_name}
    GROUP BY customer_name
    ORDER BY total_spent DESC
    LIMIT 10
    """
    return pd.read_sql_query(query, conn)


def query_daily_sales(conn, table_name):
    """Get daily sales trend"""
    query = f"""
    SELECT DATE(order_date) as date,
           COUNT(*) as order_count,
           SUM(total_amount) as daily_revenue
    FROM {table_name}
    GROUP BY DATE(order_date)
    ORDER BY date ASC
    """
    return pd.read_sql_query(query, conn)


def query_average_order_value(conn, table_name):
    """Get average order value"""
    query = f"SELECT AVG(total_amount) as avg_order_value FROM {table_name}"
    result = pd.read_sql_query(query, conn)
    return result.iloc[0]['avg_order_value']


def visualize_sales_by_product(df_product_sales):
    """Create bar chart of sales by product"""
    plt.figure(figsize=(12, 6))
    plt.bar(df_product_sales['product'], df_product_sales['revenue'], color='steelblue')
    plt.xlabel('Product', fontsize=12, fontweight='bold')
    plt.ylabel('Revenue ($)', fontsize=12, fontweight='bold')
    plt.title('Sales Revenue by Product', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('sales_by_product.png', dpi=300, bbox_inches='tight')
    logger.info("[CHART] Saved visualization: sales_by_product.png")
    plt.show()


def visualize_top_customers(df_customers):
    """Create bar chart of top customers"""
    plt.figure(figsize=(12, 6))
    colors = plt.cm.viridis(range(len(df_customers)))
    plt.barh(df_customers['customer_name'], df_customers['total_spent'], color=colors)
    plt.xlabel('Total Spent ($)', fontsize=12, fontweight='bold')
    plt.title('Top 10 Customers by Spending', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('top_customers.png', dpi=300, bbox_inches='tight')
    logger.info("[CHART] Saved visualization: top_customers.png")
    plt.show()


def visualize_daily_trend(df_daily):
    """Create line chart of daily sales trend"""
    plt.figure(figsize=(14, 6))
    plt.plot(pd.to_datetime(df_daily['date']), df_daily['daily_revenue'], 
             marker='o', linewidth=2, markersize=6, color='green')
    plt.xlabel('Date', fontsize=12, fontweight='bold')
    plt.ylabel('Revenue ($)', fontsize=12, fontweight='bold')
    plt.title('Daily Sales Trend', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('daily_sales_trend.png', dpi=300, bbox_inches='tight')
    logger.info("[CHART] Saved visualization: daily_sales_trend.png")
    plt.show()


def generate_analysis_report():
    """
    Generate comprehensive analysis report.
    """
    logger.info("=" * 70)
    logger.info("[ANALYSIS] ETL Pipeline Analysis Report")
    logger.info("=" * 70)
    
    try:
        # Connect to database
        conn = connect_database(config.DATABASE_FILE)
        
        # ===== KEY METRICS =====
        logger.info("\n[METRICS] Key Metrics:")
        logger.info("-" * 70)
        
        total_sales = query_total_sales(conn, config.DB_TABLE_NAME)
        avg_order_value = query_average_order_value(conn, config.DB_TABLE_NAME)
        
        logger.info(f"Total Sales: ${total_sales:,.2f}")
        logger.info(f"Average Order Value: ${avg_order_value:,.2f}")
        
        
        # ===== PRODUCT ANALYSIS =====
        logger.info("\n[PRODUCTS] Sales by Product:")
        logger.info("-" * 70)
        df_product_sales = query_sales_by_product(conn, config.DB_TABLE_NAME)
        logger.info(df_product_sales.to_string(index=False))
        
        
        # ===== CUSTOMER ANALYSIS =====
        logger.info("\n[CUSTOMERS] Top 10 Customers:")
        logger.info("-" * 70)
        df_customers = query_sales_by_customer(conn, config.DB_TABLE_NAME)
        logger.info(df_customers.to_string(index=False))
        
        
        # ===== TIME SERIES ANALYSIS =====
        logger.info("\n[TIMELINE] Daily Sales Trend:")
        logger.info("-" * 70)
        df_daily = query_daily_sales(conn, config.DB_TABLE_NAME)
        logger.info(f"Records: {len(df_daily)}")
        logger.info(df_daily.head(10).to_string(index=False))
        
        
        # ===== VISUALIZATIONS =====
        logger.info("\n[CHARTS] Generating Visualizations...")
        logger.info("-" * 70)
        
        visualize_sales_by_product(df_product_sales)
        visualize_top_customers(df_customers)
        visualize_daily_trend(df_daily)
        
        
        logger.info("\n" + "=" * 70)
        logger.info("[SUCCESS] Analysis Completed Successfully!")
        logger.info("=" * 70)
        
        conn.close()
        return True
    
    except sqlite3.Error as e:
        logger.error(f"[ERROR] Database error: {e}")
        return False
    
    except Exception as e:
        logger.error(f"[ERROR] Analysis error: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = generate_analysis_report()
    sys.exit(0 if success else 1)
