import sqlite3

conn = sqlite3.connect("hospital.db")
cur = conn.cursor()

# ---------------- USERS TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# ---------------- DOCTORS TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    specialization TEXT,
    hospital_id TEXT
)
""")

# ---------------- APPOINTMENTS TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient TEXT,
    doctor TEXT,
    specialization TEXT,
    date TEXT,
    time TEXT,
    status TEXT
)
""")

# ---------------- OPTIONAL: FAKE DOCTORS ----------------
# (Helps immediately test specialization → doctor mapping)

cur.execute("""
INSERT OR IGNORE INTO doctors (id, name, specialization, hospital_id)
VALUES
(1, 'Dr. Mehta', 'Cardiology', 'HOSP100'),
(2, 'Dr. Rao', 'Dermatology', 'HOSP200'),
(3, 'Dr. Smith', 'General', 'HOSP300')
""")

conn.commit()
conn.close()

print("Database created/updated successfully")
