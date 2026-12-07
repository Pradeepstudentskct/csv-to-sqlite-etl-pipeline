# CSV-to-SQLite ETL Pipeline

A beginner Data Engineering project that extracts customer and order records from CSV files, cleans and validates the data using Python, and loads the transformed records into a relational SQLite database.

## Project Overview

This project demonstrates a batch ETL (Extract, Transform, Load) workflow using Python and SQLite.

### Project Workflow

```text
customers.csv + orders.csv
          |
          v
       EXTRACT
    Python CSV Module
          |
          v
      TRANSFORM
  Data Cleaning
  Data Validation
  Missing Value Handling
  Duplicate Removal
          |
          v
        LOAD
     Python SQLite3
          |
          v
    SQLite Database
    customers table
    orders table
          |
          v
      SQL Analysis
  JOIN | GROUP BY | HAVING
  AVG | SUM | Subqueries
```

## Technologies Used

- Python 3.12
- SQLite
- SQL
- Python CSV Module
- Python Logging
- Python Unittest
- Visual Studio Code
- Git and GitHub

## Key Features

### 1. Data Extraction
- Reads customer records from `customers.csv`.
- Reads order records from `orders.csv`.
- Uses Python's CSV module to extract structured records.

### 2. Data Transformation
- Removes unnecessary spaces from text fields.
- Converts email addresses to lowercase.
- Handles missing city values.
- Validates customer and order records.
- Identifies duplicate customer and order IDs.
- Validates order dates and amounts.
- Rejects invalid records.

### 3. Data Loading
- Creates a local SQLite database automatically.
- Loads cleaned customer and order records.
- Uses primary keys and foreign keys.
- Handles existing source records using SQLite `ON CONFLICT` operations.
- Skips orders that reference unknown customers.

### 4. SQL Analysis
Implemented SQL operations including:
- SELECT and WHERE
- INNER JOIN
- GROUP BY
- HAVING
- COUNT, SUM and AVG
- Subqueries
- ORDER BY

## Database Design

### Customers Table

| Column | Description |
|---|---|
| customer_id | Primary key |
| customer_source_id | Unique customer source ID |
| name | Customer name |
| email | Customer email |
| city | Customer city |

### Orders Table

| Column | Description |
|---|---|
| order_id | Primary key |
| order_source_id | Unique order source ID |
| customer_id | Foreign key |
| order_date | Order date |
| amount | Order amount |

**Relationship:** One customer can have multiple orders (one-to-many relationship).

## Data Quality Rules

| Data Issue | Action |
|---|---|
| Missing customer ID | Reject record |
| Missing customer name | Reject record |
| Invalid email | Reject record |
| Uppercase email | Convert to lowercase |
| Missing city | Replace with Unknown |
| Duplicate customer ID | Keep first occurrence |
| Invalid order date | Reject record |
| Invalid order amount | Reject record |
| Duplicate order ID | Keep first occurrence |
| Unknown customer reference | Skip order during loading |

## Project Results

Using the sample datasets:

| Metric | Result |
|---|---:|
| Customer records extracted | 8 |
| Valid customers loaded | 5 |
| Invalid customer records | 2 |
| Duplicate customer records | 1 |
| Order records extracted | 9 |
| Valid orders before loading | 7 |
| Orders loaded | 6 |
| Invalid order records | 1 |
| Duplicate order records | 1 |
| Orders skipped due to unknown customers | 1 |

### SQL Analysis Results

Sales by city:

| City | Orders | Total Sales |
|---|---:|---:|
| Coimbatore | 3 | 3150.50 |
| Bengaluru | 1 | 2200.00 |
| Chennai | 1 | 850.00 |
| Unknown | 1 | 750.00 |

These results were obtained by executing SQL queries against the SQLite database.

## Project Structure

```text
csv_to_sqlite_etl/
|
|-- data/
|   |-- customers.csv
|   |-- orders.csv
|
|-- database/
|   |-- etl_project.db (generated locally)
|
|-- sql/
|   |-- schema.sql
|
|-- tests/
|   |-- test_transformations.py
|
|-- etl_pipeline.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## How to Run the Project

### Requirements
- Python 3.10 or newer
- Visual Studio Code

SQLite is included with Python. No separate database server or third-party Python packages are required.

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the project folder

```bash
cd csv-to-sqlite-etl-pipeline
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the virtual environment (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5