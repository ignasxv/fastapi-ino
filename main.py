from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import sqlite3
import os
from contextlib import contextmanager

app = FastAPI()

# Database setup
DATABASE = "led_state.db"

def init_db():
    """Initialize the database with led_state table"""
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS led_state (
                id INTEGER PRIMARY KEY,
                state INTEGER DEFAULT 0
            )
        ''')
        
        # Insert initial state if table is empty
        cursor.execute('SELECT COUNT(*) FROM led_state')
        if cursor.fetchone()[0] == 0:
            cursor.execute('INSERT INTO led_state (state) VALUES (0)')
        
        conn.commit()

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE)
    try:
        yield conn
    finally:
        conn.close()

def get_led_state():
    """Get current LED state from database"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT state FROM led_state WHERE id = 1')
        result = cursor.fetchone()
        return result[0] if result else 0

def set_led_state(state):
    """Set LED state in database"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE led_state SET state = ? WHERE id = 1', (state,))
        conn.commit()

# Initialize database on startup
init_db()

@app.get("/")
async def read_root():
    """Serve the main HTML page"""
    return FileResponse('index.html')

@app.post("/toggle")
async def toggle_led():
    """Toggle the LED state and return current state"""
    try:
        current_state = get_led_state()
        new_state = 1 - current_state  # Toggle between 0 and 1
        set_led_state(new_state)
        
        return {
            "success": True,
            "state": new_state,
            "message": f"LED turned {'ON' if new_state else 'OFF'}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/state")
async def get_state():
    """Get current LED state (for Arduino to check)"""
    try:
        state = get_led_state()
        return {
            "state": state,
            "led_on": bool(state)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
