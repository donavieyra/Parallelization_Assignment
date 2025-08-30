# run_demo.py
import subprocess
import time
import sqlite3
import os
import signal

NUM_WORKERS = 2
DATA_FILE = "sales_data_sample.csv"

def main():
    # 1. Start server
    server = subprocess.Popen(
        ["python", "server.py", "--data", DATA_FILE, "--chunks", str(NUM_WORKERS)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)  # give server time to start

    # 2. Start workers
    workers = []
    for i in range(1, NUM_WORKERS + 1):
        w = subprocess.Popen(["python", "worker.py", "--worker_id", f"W{i}"])
        workers.append(w)

    # 3. Wait for workers to finish
    for w in workers:
        w.wait()

    # 4. Kill server (so aggregation runs)
    os.kill(server.pid, signal.SIGINT)
    time.sleep(2)

    # 5. Show final results from SQLite
    conn = sqlite3.connect("partial_results.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            SUM(rows_processed),
            SUM(total_sales),
            MIN(min_price),
            MAX(max_price),
            AVG(avg_price)
        FROM results;
    """)
    final_result = cur.fetchone()
    conn.close()

    print("\n✅ FINAL AGGREGATED RESULT")
    print(f"Rows processed: {final_result[0]}")
    print(f"Total sales: {final_result[1]:.2f}")
    print(f"Min price: {final_result[2]}")
    print(f"Max price: {final_result[3]}")
    print(f"Avg price: {final_result[4]:.2f}")

if __name__ == "__main__":
    main()
