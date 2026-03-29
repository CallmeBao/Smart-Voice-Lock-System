import sqlite3
import numpy as np
import torch
from datetime import datetime
import os
os.makedirs("data", exist_ok=True)
DB_PATH = "data/voice_auth.db"
DB_PATH = "voice_auth.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            embedding BLOB,
            created_at TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_user_embedding(user_id: str, embedding: torch.Tensor):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    emb_bytes = embedding.cpu().numpy().tobytes()
    cursor.execute('''
        INSERT INTO user_embeddings (user_id, embedding, created_at)
        VALUES (?, ?, ?)
    ''', (user_id, emb_bytes, datetime.now()))
    conn.commit()
    conn.close()

def get_all_user_embeddings(user_id: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT embedding FROM user_embeddings WHERE user_id = ?', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    embeddings = []
    for row in rows:
        emb_np = np.frombuffer(row[0], dtype=np.float32)
        embeddings.append(torch.from_numpy(emb_np))
    return embeddings