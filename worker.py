import socket
import pickle
import pandas as pd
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

# ---------- Worker logic ----------
def process_chunk(df, worker_id):
    df["SALES"] = df["QUANTITYORDERED"] * df["PRICEEACH"]
    return {
        "worker_id": worker_id,
        "rows_processed": len(df),
        "total_sales": df["SALES"].sum(),
        "min_price": df["PRICEEACH"].min(),
        "max_price": df["PRICEEACH"].max(),
        "avg_price": df["PRICEEACH"].mean()
    }

def main(args):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((args.host, args.port))
    print(f"[{args.worker_id}] Connected to server {args.host}:{args.port}")

    data = recv_msg(sock)
    if not data:
        print(f"[{args.worker_id}] No data received.")
        return
    chunk = pickle.loads(data)

    result = process_chunk(chunk, args.worker_id)

    send_msg(sock, pickle.dumps(result))
    print(f"[{args.worker_id}] Sent result to server: {result}")
    sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker_id", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    main(args)
