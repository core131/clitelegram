"""
Database handler for storing user sessions
"""
import sqlite3
import json
import os
from datetime import datetime

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        # Create data directory if not exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                api_key TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER,
                phone_number TEXT,
                refresh_token TEXT,
                access_token TEXT,
                id_token TEXT,
                is_active INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (telegram_id) REFERENCES users(telegram_id)
            )
        ''')
        
        # Create index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_telegram_id ON sessions(telegram_id)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_active_session ON sessions(telegram_id, is_active)
        ''')
        
        conn.commit()
        conn.close()
    
    def save_user(self, telegram_id: int, api_key: str):
        """Save or update user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO users (telegram_id, api_key, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                api_key = excluded.api_key,
                updated_at = excluded.updated_at
        ''', (telegram_id, api_key, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_user(self, telegram_id: int):
        """Get user by telegram_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
        user = cursor.fetchone()
        
        conn.close()
        
        if user:
            return {
                "telegram_id": user[0],
                "api_key": user[1],
                "created_at": user[2],
                "updated_at": user[3]
            }
        return None
    
    def save_session(self, telegram_id: int, phone_number: str, tokens: dict):
        """Save or update session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Deactivate all other sessions for this user
        cursor.execute('''
            UPDATE sessions SET is_active = 0 WHERE telegram_id = ?
        ''', (telegram_id,))
        
        # Check if session exists
        cursor.execute('''
            SELECT id FROM sessions WHERE telegram_id = ? AND phone_number = ?
        ''', (telegram_id, phone_number))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update existing session
            cursor.execute('''
                UPDATE sessions SET
                    refresh_token = ?,
                    access_token = ?,
                    id_token = ?,
                    is_active = 1,
                    updated_at = ?
                WHERE id = ?
            ''', (
                tokens['refresh_token'],
                tokens['access_token'],
                tokens['id_token'],
                datetime.now(),
                existing[0]
            ))
        else:
            # Insert new session
            cursor.execute('''
                INSERT INTO sessions (telegram_id, phone_number, refresh_token, access_token, id_token, is_active, updated_at)
                VALUES (?, ?, ?, ?, ?, 1, ?)
            ''', (
                telegram_id,
                phone_number,
                tokens['refresh_token'],
                tokens['access_token'],
                tokens['id_token'],
                datetime.now()
            ))
        
        conn.commit()
        conn.close()
    
    def get_active_session(self, telegram_id: int):
        """Get active session for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM sessions WHERE telegram_id = ? AND is_active = 1
        ''', (telegram_id,))
        
        session = cursor.fetchone()
        conn.close()
        
        if session:
            return {
                "id": session[0],
                "telegram_id": session[1],
                "phone_number": session[2],
                "refresh_token": session[3],
                "access_token": session[4],
                "id_token": session[5],
                "is_active": session[6],
                "created_at": session[7],
                "updated_at": session[8]
            }
        return None
    
    def get_all_sessions(self, telegram_id: int):
        """Get all sessions for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM sessions WHERE telegram_id = ? ORDER BY is_active DESC, updated_at DESC
        ''', (telegram_id,))
        
        sessions = cursor.fetchall()
        conn.close()
        
        result = []
        for session in sessions:
            result.append({
                "id": session[0],
                "telegram_id": session[1],
                "phone_number": session[2],
                "refresh_token": session[3],
                "access_token": session[4],
                "id_token": session[5],
                "is_active": session[6],
                "created_at": session[7],
                "updated_at": session[8]
            })
        
        return result
    
    def set_active_session(self, telegram_id: int, phone_number: str):
        """Set a session as active"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Deactivate all sessions
        cursor.execute('''
            UPDATE sessions SET is_active = 0 WHERE telegram_id = ?
        ''', (telegram_id,))
        
        # Activate selected session
        cursor.execute('''
            UPDATE sessions SET is_active = 1, updated_at = ? 
            WHERE telegram_id = ? AND phone_number = ?
        ''', (datetime.now(), telegram_id, phone_number))
        
        conn.commit()
        conn.close()
    
    def delete_session(self, telegram_id: int, phone_number: str):
        """Delete a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM sessions WHERE telegram_id = ? AND phone_number = ?
        ''', (telegram_id, phone_number))
        
        conn.commit()
        conn.close()
    
    def update_tokens(self, telegram_id: int, phone_number: str, tokens: dict):
        """Update tokens for a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE sessions SET
                refresh_token = ?,
                access_token = ?,
                id_token = ?,
                updated_at = ?
            WHERE telegram_id = ? AND phone_number = ?
        ''', (
            tokens['refresh_token'],
            tokens['access_token'],
            tokens['id_token'],
            datetime.now(),
            telegram_id,
            phone_number
        ))
        
        conn.commit()
        conn.close()