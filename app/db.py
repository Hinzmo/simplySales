import sqlite3
from flask import Flask, current_app
from app.db import db
from app import config
import time

def init_db(app:{config}):
    db_path = app.config["DATABASE"]
    db = sqlite3.connect({db_path})
    
    SCHEMA =(
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        password_hash TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT NOT NULL,
        role TEXT NOT NULL DEFAULT="user"
    """
    );
    
    db.executescript(SCHEMA)
    db.commit()
    db.close()
    
def get_db():
    if "db" not in g:
        db_path = current_app.app.config["DATABASE"]
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db       
            
    
    
    
    