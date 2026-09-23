#########################################################################
# This script cleans the database by deleting all users                 #
#########################################################################

import sqlite3

DATABASE_PATH = "/data/agent.db"

def clean_database():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("DELETE FROM users")

    # Reset the auto-increment counter for the users table
    conn.execute("DELETE FROM sqlite_sequence WHERE name='users'")
    #conn.execute("DROP TABLE users")
    conn.commit()
    conn.close()

    print("Database is reset")

    # makes it so it only runs if the file is being directly run
if __name__ == "__main__":
    clean_database()