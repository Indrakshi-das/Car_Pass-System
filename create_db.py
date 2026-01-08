# # import sqlite3
# # from datetime import datetime

# # def column_exists(cursor, table_name, column_name):
# #     """Check if a column exists in a given table."""
# #     cursor.execute(f"PRAGMA table_info({table_name})")
# #     columns = [info[1] for info in cursor.fetchall()]
# #     return column_name in columns

# # # Connect to your database
# # conn = sqlite3.connect("vehicle_system.db")
# # cursor = conn.cursor()

# # # Step 1 — Create table if not exists (minimal schema)
# # cursor.execute("""
# # CREATE TABLE IF NOT EXISTS vehicles (
# #     id INTEGER PRIMARY KEY AUTOINCREMENT,
# #     plates TEXT UNIQUE,
# #     states TEXT
# # )
# # """)

# # # Step 2 — Add missing columns if needed
# # if not column_exists(cursor, "vehicles", "access"):
# #     cursor.execute("ALTER TABLE vehicles ADD COLUMN access TEXT")

# # if not column_exists(cursor, "vehicles", "timestamp"):
# #     cursor.execute("ALTER TABLE vehicles ADD COLUMN timestamp TEXT")

# # # Step 3 — Insert initial data
# # vehicle_data = [
# #     ("R-197-GB", "yes"),
# #     ("L60SHZ", "yes"),
# #     ("IN894IV", "yes"),
# #     ("IN894JV", "no"),
# #     ("K884RS", "yes"),
# #     ("R183JF", "yes"),
# #     ("L656XH", "yes"),
# #     ("66HH07", "yes"),
# #     ("N894JV", "no"),
# #     ("L605HZ", "no")
# # ]

# # for plate, access in vehicle_data:
# #     cursor.execute("""
# #     INSERT OR IGNORE INTO vehicles (plates, access, timestamp)
# #     VALUES (?, ?, ?)
# #     """, (plate, access, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

# # conn.commit()
# # conn.close()

# # print("✅ Vehicles table ensured with 'access' & 'timestamp' columns and initial data inserted.")








# import sqlite3

# # Database file
# DB_FILE = "vehicle_access_1.db"

# # Connect/create database
# conn = sqlite3.connect(DB_FILE)
# cursor = conn.cursor()

# # ----------------------------
# # 1️⃣ Create permanent plate table
# # ----------------------------
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS number_plates (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     plate TEXT UNIQUE,
#     access TEXT DEFAULT 'no'  -- 'yes' = allowed, 'no' = not allowed
# )
# """)

# # ----------------------------
# # 2️⃣ Create logging table
# # ----------------------------
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS plate_logs (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     plate TEXT,
#     status TEXT,  -- 'ALLOWED', 'NOT ALLOWED', 'NOT REGISTERED'
#     timestamp TEXT
# )
# """)

# conn.commit()
# conn.close()

# print("✅ Fresh database created with 'number_plates' and 'plate_logs' tables.")




import sqlite3

# Connect to your database
DB_FILE = "vehicle_access_1.db"
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# List of plates with access
plates = [
    ("R-197-GB","yes"),
    ("L60SHZ","yes"),
    ("IN894IV","yes"),
    ("IN894JV","no"),
    ("K884RS","yes"),
    ("R183JF","yes"),
    ("L656XH","yes"),
    ("66HH07","yes"),
    ("N894JV","no"),
    ("L605HZ","no"),
    ("R181JF","yes"),
    ("ITEM","yes"),
    ("NEWERY","yes"),
    ("NH894JV","yes"),
    ("N894W","yes"),
    ("H644LX","yes"),
    ("8644LX","yes"),
    ("644LX","yes"),
    ("L605M2","yes"),
    ("SR","yes"),
    ("ISSC","yes"),
    ("ITEMS","yes"),
    ("R197GB","yes"),
    ("RIGUGB","yes")
]

# Insert plates into number_plates table
for plate, access in plates:
    cursor.execute("""
        INSERT OR IGNORE INTO number_plates (plate, access) VALUES (?, ?)
    """, (plate, access))

conn.commit()
conn.close()

print("✅ Plates uploaded to number_plates table successfully!")
