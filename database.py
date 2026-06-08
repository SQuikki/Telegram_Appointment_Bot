import sqlite3

db = sqlite3.connect("bot.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    service TEXT,
    date TEXT,
    time TEXT
)
""")

db.commit()


# ---------- add ----------
def add_appointment(user_id, service, date, time):
    cursor.execute("""
        INSERT INTO appointments (user_id, service, date, time)
        VALUES (?, ?, ?, ?)
    """, (user_id, service, date, time))
    db.commit()


# ---------- delete (ВАЖНО: с user_id) ----------
def delete_appointment(appt_id, user_id):
    cursor.execute("""
        DELETE FROM appointments
        WHERE id = ? AND user_id = ?
    """, (appt_id, user_id))
    db.commit()


# ---------- user ----------
def get_user_appointments(user_id):
    cursor.execute("""
        SELECT id, service, date, time
        FROM appointments
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))
    return cursor.fetchall()


# ---------- admin ----------
def get_all_appointments():
    cursor.execute("""
        SELECT id, user_id, service, date, time
        FROM appointments
        ORDER BY id DESC
    """)
    return cursor.fetchall()


# ---------- check time ----------
def is_time_taken(date, time):
    cursor.execute("""
        SELECT 1 FROM appointments
        WHERE date = ? AND time = ?
    """, (date, time))

    return cursor.fetchone() is not None