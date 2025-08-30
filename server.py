import socket
import threading
import pickle
import pandas as pd
import sqlite3
import argparse
import struct

# ---------- Safe send/receive helpers ----------
def send_msg(sock, data_bytes):
    msg = struct.pack('>I', len(data_bytes)) + data_bytes
    sock.sendall(msg)

def recv_msg(sock):
    raw_len = recvall(sock, 4)
    if not raw_len:
        return None
    msg_len = struct.unpack('>I', raw_len)[0]
    return recvall(sock, msg_len)

def recvall(sock, n):
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data

# ---------- Database ----------
def init_db():
    conn = sqlite3.connect("partial_results.db")
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS results (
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

def insert_result(result):
    conn = sqlite3.connect("partial_results.db")
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO results(worker_id, rows_processed, total_sales, min_price, max_price, avg_price)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        result['worker_id'],
        result['rows_processed'],
        result['total_sales'],
        result['min_price'],
        result['max_price'],
        result['avg_price']
    ))
    conn.commit()
    conn.close()

def aggregate_results():
    conn = sqlite3.connect("partial_results.db")
    cur = conn.cursor()
    cur.execute("""
    SELECT 
        SUM(rows_processed),
        SUM(total_sales),
        MIN(min_price),
        MAX(max_price),
        AVG(avg_price)
    FROM results
    """)
    agg = cur.fetchone()
    conn.close()
    return agg

# ---------- Worker handler ----------
def handle_worker(conn, addr, chunk, worker_id):
    try:
        print(f"[SERVER] Sending chunk to {worker_id} at {addr}")
        send_msg(conn, pickle.dumps(chunk))

        data = recv_msg(conn)
        if data:
            result = pickle.loads(data)
            print(f"[SERVER] Received result from {worker_id}: {result}")
            insert_result(result)
    except Exception as e:
        print(f"[SERVER] Error handling worker {worker_id}: {e}")
    finally:
        conn.close()

# ---------- Main ----------
def main(args):
    init_db()

    print("[SERVER] Loading dataset...")
    df = pd.read_csv(args.data, encoding="latin1")  # safer encoding
    chunks = np.array_split(df, args.chunks)

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((args.host, args.port))
    server_socket.listen()
    print(f"[SERVER] Listening on {args.host}:{args.port}, waiting for workers...")

    worker_count = 0
    while worker_count < args.chunks:
        conn, addr = server_socket.accept()
        worker_id = f"W{worker_count+1}"
        threading.Thread(
            target=handle_worker, 
            args=(conn, addr, chunks[worker_count], worker_id),
            daemon=True
        ).start()
        worker_count += 1

    print("[SERVER] All chunks sent. Press CTRL+C to stop and aggregate results.")

    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\n[SERVER] Aggregating final results...")
        agg = aggregate_results()
        print(f"""
        ---------- FINAL RESULTS ----------
        Total rows processed : {agg[0]}
        Total sales amount   : {agg[1]}
        Min price            : {agg[2]}
        Max price            : {agg[3]}
        Avg price            : {agg[4]}
        -----------------------------------
        """)

if __name__ == "__main__":
    import numpy as np
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to CSV dataset")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--chunks", type=int, default=2)
    args = parser.parse_args()
    main(args)
