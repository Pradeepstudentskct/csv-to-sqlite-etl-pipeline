
import csv
import sqlite3
import logging
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation


# PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SQL_DIR = BASE_DIR / "sql"
DB_DIR = BASE_DIR / "database"

DB_PATH = DB_DIR / "etl_project.db"
SCHEMA_PATH = SQL_DIR / "schema.sql"


# LOGGING CONFIGURATION
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# STEP 1: EXTRACT DATA
def read_csv(file_path):
    """Read records from a CSV file."""

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {file_path}")

        return list(reader)


# STEP 2: TRANSFORM CUSTOMER DATA
def transform_customers(raw_rows):
    """Clean and validate customer records."""

    cleaned_rows = []
    seen_ids = set()

    stats = {
        "input": len(raw_rows),
        "invalid": 0,
        "duplicates": 0
    }

    for row in raw_rows:

        source_id = (row.get("customer_source_id") or "").strip()
        name = " ".join((row.get("name") or "").split())
        email = (row.get("email") or "").strip().lower()
        city = " ".join((row.get("city") or "").split()).title()

        if not source_id or not name or "@" not in email:
            stats["invalid"] += 1
            continue

        if source_id in seen_ids:
            stats["duplicates"] += 1
            continue

        seen_ids.add(source_id)

        if not city:
            city = "Unknown"

        cleaned_rows.append(
            (source_id, name, email, city)
        )

    stats["output"] = len(cleaned_rows)

    return cleaned_rows, stats


# STEP 3: TRANSFORM ORDER DATA
def transform_orders(raw_rows):
    """Validate and clean order records."""

    cleaned_rows = []
    seen_ids = set()

    stats = {
        "input": len(raw_rows),
        "invalid": 0,
        "duplicates": 0
    }

    for row in raw_rows:

        order_id = (row.get("order_source_id") or "").strip()
        customer_id = (row.get("customer_source_id") or "").strip()
        date_text = (row.get("order_date") or "").strip()
        amount_text = (row.get("amount") or "").strip()

        if not order_id or not customer_id:
            stats["invalid"] += 1
            continue

        try:
            order_date = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()

            amount = Decimal(amount_text)

            if amount < 0:
                raise ValueError("Negative order amount")

        except (ValueError, InvalidOperation):
            stats["invalid"] += 1
            continue

        if order_id in seen_ids:
            stats["duplicates"] += 1
            continue

        seen_ids.add(order_id)

        cleaned_rows.append(
            (
                order_id,
                customer_id,
                order_date.isoformat(),
                float(amount)
            )
        )

    stats["output"] = len(cleaned_rows)

    return cleaned_rows, stats


# STEP 4: CREATE SQLITE DATABASE
def create_database():
    """Create database and tables using schema.sql."""

    DB_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)

    logger.info("SQLite database created successfully.")


# STEP 5: LOAD DATA INTO SQLITE
def load_data(customer_rows, order_rows):
    """Load cleaned customer and order records."""

    create_database()

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        with connection:

            customer_query = """
                INSERT INTO customers
                (customer_source_id, name, email, city)
                VALUES (?, ?, ?, ?)

                ON CONFLICT(customer_source_id)
                DO UPDATE SET
                    name = excluded.name,
                    email = excluded.email,
                    city = excluded.city
            """

            connection.executemany(
                customer_query,
                customer_rows
            )

            # Map source customer IDs to database IDs.
            result = connection.execute(
                "SELECT customer_source_id, customer_id FROM customers"
            )

            customer_map = {
                source_id: database_id
                for source_id, database_id in result.fetchall()
            }

            valid_orders = []
            skipped_orders = 0

            for order_id, customer_source_id, order_date, amount in order_rows:

                database_customer_id = customer_map.get(
                    customer_source_id
                )

                if database_customer_id is None:
                    skipped_orders += 1
                    continue

                valid_orders.append(
                    (
                        order_id,
                        database_customer_id,
                        order_date,
                        amount
                    )
                )

            order_query = """
                INSERT INTO orders
                (order_source_id, customer_id, order_date, amount)
                VALUES (?, ?, ?, ?)

                ON CONFLICT(order_source_id)
                DO UPDATE SET
                    customer_id = excluded.customer_id,
                    order_date = excluded.order_date,
                    amount = excluded.amount
            """

            connection.executemany(
                order_query,
                valid_orders
            )

        logger.info("Customers loaded: %s", len(customer_rows))
        logger.info("Orders loaded: %s", len(valid_orders))
        logger.info("Unknown customer orders skipped: %s", skipped_orders)

    finally:
        connection.close()


# STEP 6: MAIN ETL EXECUTION
def main():

    logger.info("ETL PIPELINE STARTED")

    # EXTRACT
    customers_raw = read_csv(DATA_DIR / "customers.csv")
    orders_raw = read_csv(DATA_DIR / "orders.csv")

    logger.info("Customers extracted: %s", len(customers_raw))
    logger.info("Orders extracted: %s", len(orders_raw))

    # TRANSFORM
    customers, customer_stats = transform_customers(customers_raw)
    orders, order_stats = transform_orders(orders_raw)

    logger.info("Customer cleaning results: %s", customer_stats)
    logger.info("Order cleaning results: %s", order_stats)

    # LOAD
    load_data(customers, orders)

    logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
