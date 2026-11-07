import sqlite3
from sqlite_utils import Database
from pathlib import Path

DB_PATH = Path("data/agri.db")
if not DB_PATH.exists() and Path("../data/agri.db").exists():
    DB_PATH = Path("../data/agri.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Thread-safe SQLite connection
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
db = Database(conn)

# Tables create karo agar exist nahi karte
if "users" not in db.table_names():
    db["users"].create({
        "id": int,
        "name": str,
        "phone": str,
        "location": str
    }, pk="id")

if "interactions" not in db.table_names():
    db["interactions"].create({
        "id": int,
        "user_id": int,
        "query": str,
        "response": str,
        "timestamp": str
    }, pk="id")
