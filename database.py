import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DATABASE_PATH = os.getenv('DATABASE_PATH', 'weather_data.db')

def init_db():
    """Initialize the database with weather table"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity INTEGER NOT NULL,
            description TEXT NOT NULL,
            timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create index on timestamp for efficient date range queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_timestamp ON weather(timestamp)
    ''')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully")

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def save_weather(location, temperature, humidity, description):
    """Save weather data to database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO weather (location, temperature, humidity, description)
            VALUES (?, ?, ?, ?)
        ''', (location, temperature, humidity, description))
        conn.commit()
    print(f"✓ Weather data saved for {location}")

def get_current_weather():
    """Get the most recent weather snapshot"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, location, temperature, humidity, description, timestamp
            FROM weather
            ORDER BY timestamp DESC
            LIMIT 1
        ''')
        row = cursor.fetchone()
        if row:
            return {
                'id': row['id'],
                'location': row['location'],
                'temperature': row['temperature'],
                'humidity': row['humidity'],
                'description': row['description'],
                'timestamp': row['timestamp']
            }
        return None

def get_weather_history(start_date=None, end_date=None):
    """Get historical weather data with optional date filtering"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        if start_date and end_date:
            cursor.execute('''
                SELECT id, location, temperature, humidity, description, timestamp
                FROM weather
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp DESC
            ''', (start_date, end_date))
        elif start_date:
            cursor.execute('''
                SELECT id, location, temperature, humidity, description, timestamp
                FROM weather
                WHERE timestamp >= ?
                ORDER BY timestamp DESC
            ''', (start_date,))
        elif end_date:
            cursor.execute('''
                SELECT id, location, temperature, humidity, description, timestamp
                FROM weather
                WHERE timestamp <= ?
                ORDER BY timestamp DESC
            ''', (end_date,))
        else:
            cursor.execute('''
                SELECT id, location, temperature, humidity, description, timestamp
                FROM weather
                ORDER BY timestamp DESC
            ''')
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
