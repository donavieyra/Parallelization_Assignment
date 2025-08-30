# Distributed Sales Data Processing System

## Overview
This project implements a **distributed system** in Python to process a large-scale sales dataset (5 million rows).  
It uses a **server–worker architecture** where the server coordinates dataset distribution and workers perform parallel computations.  
Partial results are stored in an **SQL database** and aggregated for final reporting.

---

## Features
- Handles large datasets efficiently using **parallelism**.
- Uses **TCP sockets** for server–worker communication.
- Workers compute:
  - Rows processed
  - Total sales amount
  - Minimum, maximum, and average price
- Results stored in **SQLite database** (`partial_results.db`).
- Final aggregation performed using **SQL queries**.
- Supports multiple worker nodes running concurrently.

---

## Components
- **server.py**  
  - Loads dataset using Pandas.  
  - Splits into chunks and distributes to workers.  
  - Receives partial results and inserts them into SQLite DB.  
  - Performs final aggregation.

- **worker.py**  
  - Connects to server.  
  - Receives dataset chunk.  
  - Computes partial metrics.  
  - Sends results back to server.

- **db_init.py**  
  - Initializes the SQLite database schema.

- **run_demo.py**  
  - Runs a demo of the complete system and prints final aggregated results.

- **sales_data_sample.csv**  
  - Sample dataset (replace with the 5M rows dataset from Kaggle for full-scale testing).

---

## Database Schema (`results` table)
- `worker_id` – ID of the worker node  
- `rows_processed` – Number of rows processed by worker  
- `total_sales` – Total sales amount (Price × Quantity)  
- `min_price` – Minimum price found in chunk  
- `max_price` – Maximum price found in chunk  
- `avg_price` – Average price in chunk  
- `timestamp` – Time of result insertion  

---

## Installation
1. Clone this repository:
   ```bash
   git clone <your_repo_url>
   cd Parallelization_Assignment
