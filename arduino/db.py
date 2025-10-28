import sqlite3

# создаём или открываем базу access.db
conn = sqlite3.connect('access.db')
c = conn.cursor()

# таблица пользователей
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    uid TEXT PRIMARY KEY,
    name TEXT,
    allowed INTEGER NOT NULL DEFAULT 0
)
''')

# таблица логов
c.execute('''
CREATE TABLE IF NOT EXISTS log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uid TEXT,
    name TEXT,
    allowed INTEGER,
    ts DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

# добавляем пример пользователей (разрешено/запрещено)
users = [
    ('75:4E:A9:04', 'Alice', 1),  # разрешено
    ('FC:EA:D5:05', 'Bob', 0)     # запрещено
]

for u in users:
    c.execute('INSERT OR REPLACE INTO users(uid, name, allowed) VALUES (?, ?, ?)', u)

conn.commit()
conn.close()
print("DB created and sample users inserted (access.db)")
