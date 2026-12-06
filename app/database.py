# I used the following website for references and guides, https://www.sqlitetutorial.net/sqlite-python/
import sqlite3
from pathlib import Path

# Get the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Set the database directory
DATA_DIR = BASE_DIR / "data"

# Create the directory if it does not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

# The database path
DATABASE_PATH = DATA_DIR / "agent.db"

# Connects to the database
def get_connection():
    return sqlite3.connect(str(DATABASE_PATH))

# Connects to the database
def get_connection():
        return sqlite3.connect(DATABASE_PATH)
# Function for initializing the database and creating the table
# Might need to do first_name text NOT NULL ... make text lowercase
# Might also need to add AUTOINCREMENT to id so it is "id INTEGER PRIMARY KEY AUTOINCREMENT"
def initialize_database():
    conn = get_connection()              
    conn.execute("""              
        CREATE TABLE IF NOT EXISTS users ( 
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL
            )
        """)
    conn.commit()
    conn.close()
    
    
# Function for adding a user to the table
def create_user(first_name: str, last_name: str, email: str):
    conn = get_connection()

    cursor = conn.execute(
        """
        INSERT INTO users (first_name, last_name, email)
        VALUES (?, ?, ?)
        """,
        (first_name, last_name, email)
    )

    conn.commit()

    user_id = cursor.lastrowid

    conn.close()

    return user_id

# Function for deleting a user from the table
def delete_user(user_id: int):
    conn = get_connection()
    cursor = conn.execute(
        """
        DELETE FROM users
        WHERE id = ?
        """,
        (user_id,)  #comma there to show it is a tuple
    )

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# Function for updating a users info
def update_user(user_id: int, first_name: str, last_name: str, email: str):
    conn = get_connection()

    cursor = conn.execute(
        """
        UPDATE users
        SET first_name = ?, last_name = ?, email = ?
        WHERE id = ?
        """,
        (first_name, last_name, email, user_id)
    )

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated

# Function for getting users
def get_user(user_id: int):
    conn = get_connection()
    cursor = conn.execute(
        """
        SELECT id, first_name, last_name, email
        FROM users
        WHERE id = ?
        """,
        (user_id,)  #comma there to show it is a tuple
    )

    user = cursor.fetchone()
    conn.close()
    if user is None:
        return None

    return {
        "id": user[0],
        "first_name": user[1],
        "last_name": user[2],
        "email": user[3]
    }



