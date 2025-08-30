import sqlite3

def init_db():
    conn = sqlite3.connect("partial_results.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS worker_results (
        worker_id TEXT,
        rows_processed INTEGER,
        total_sales REAL,
        min_price REAL,
        max_price REAL,
        avg_price REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()
    print("✅ Database initialized: partial_results.db")

if __name__ == "__main__":
    init_db()
