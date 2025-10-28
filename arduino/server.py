import serial
import sqlite3
import time
from datetime import datetime

#PORT = 'COM3'       # com-порт Arduino
PORT = '/dev/cu.usbmodem142201'
BAUD = 9600
DB_PATH = 'access.db' # база
HTML_PATH = 'access_logs.html' #логи

def check_access(uid: str) -> (str, str):
    """Проверяем UID в базе. Возвращаем '1' для GRANT, '0' для DENY и имя пользователя."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT allowed, name FROM users WHERE uid = ?", (uid,))
        row = cursor.fetchone()
        conn.close()
        allowed = row[0] if row else 0
        name = row[1] if row else ""
        return "1" if allowed else "0", name
    except sqlite3.Error as e:
        print("Database error:", e)
        return "0", ""

def log_access(uid: str, name: str, allowed: int):
    """Логируем попытку доступа с локальным временем и обновляем HTML."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO log(uid, name, allowed, ts) VALUES (?, ?, ?, ?)",
            (uid, name, allowed, ts)
        )
        conn.commit()
        conn.close()
        generate_html()
    except sqlite3.Error as e:
        print("Logging error:", e)

def generate_html():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, uid, name, allowed, ts FROM log ORDER BY ts DESC LIMIT 50")
        logs = cursor.fetchall()
        conn.close()
    except sqlite3.Error as e:
        print("Error reading log for HTML:", e)
        logs = []

    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Access Logs</title>
<style>
body { font-family: Arial, sans-serif; margin: 20px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
th { background-color: #f4f4f4; }
tr:nth-child(even) { background-color: #f9f9f9; }
.grant { color: green; font-weight: bold; }
.deny { color: red; font-weight: bold; }
</style>
</head>
<body>
<h1>Access Logs</h1>
<table>
<tr>
<th>ID</th>
<th>UID</th>
<th>Name</th>
<th>Allowed</th>
<th>Timestamp</th>
</tr>
"""

    if not logs:
        html_content += """<tr><td colspan="5">No logs yet</td></tr>\n"""

    for row in logs:
        allowed_text = "GRANT" if row[3] == 1 else "DENY"
        allowed_class = "grant" if row[3] == 1 else "deny"
        html_content += f"""
<tr>
<td>{row[0]}</td>
<td>{row[1]}</td>
<td>{row[2]}</td>
<td class="{allowed_class}">{allowed_text}</td>
<td>{row[4]}</td>
</tr>
"""

    html_content += """
</table>
</body>
</html>
"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)

def is_valid_uid(line: str) -> bool:
    """чек, что строка соответствует формату UID: XX:XX:XX:XX или XX:XX:XX:XX:XX:XX:XX"""
    parts = line.strip().split(':')
    return len(parts) in [4, 7] and all(len(p) == 2 for p in parts)

def main():
    print(f"Connecting to {PORT}...")
    try:
        with serial.Serial(PORT, BAUD, timeout=1) as ser:
            time.sleep(2)
            print("Server ready. Waiting for UIDs from Arduino...")
            while True:
                line = ser.readline().decode('utf-8').strip()
                if not line or not is_valid_uid(line):
                    continue

                print(f"Parsed UID: {line}")
                response, name = check_access(line)
                ser.write((response + '\n').encode('utf-8'))
                print(f">>> Sent to Arduino: {response}")

                log_access(line, name, int(response))
    except serial.SerialException as e:
        print(f"Serial error: {e}")

if __name__ == "__main__":
    main()
