import sqlite3

# Connect (creates file if it doesn't exist)
conn = sqlite3.connect('users.db')
c = conn.cursor()

# Create users table
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE,
    password TEXT NOT NULL,
    state TEXT,
    district TEXT
)
''')

conn.commit()
conn.close()

print("Database and table created successfully!")
