import sqlite3
from flask import Flask, current_app
from app.db import db
from app import config

def init_db(app:{config}):
    db_path = app.config["DATABASE"]
    db = sqlite3.connect({db_path})
    
    SCHEMA =(
    """
    CREATE TABLE IF NOT EXISTS sales_people (
        user_id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        is_admin BOOLEAN NOT NULL
    """
    );
    
    db.executescript(SCHEMA)
    db.commit()
    db.close()
    
def get_db():
    if db not in "g":
        db = db.app_config["DATABASE"]
            
    
    
    
    