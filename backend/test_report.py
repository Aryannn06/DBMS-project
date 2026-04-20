import mysql.connector
from datetime import datetime

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Aryan1804',
    'database': 'swm'
}

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # First, let's create a dummy staff member to ensure we have a valid foreign key
    print("Checking for existing staff...")
    cursor.execute("SELECT Staff_ID FROM staff LIMIT 1")
    staff = cursor.fetchone()
    
    if not staff:
        print("No staff found. Creating dummy staff (ID 999)...")
        cursor.execute("INSERT INTO staff (Staff_ID, Name) VALUES (999, 'Test Staff')")
        conn.commit()
        staff_id = 999
    else:
        staff_id = staff[0]
        print(f"Using Staff_ID: {staff_id}")

    print("Attempting to insert report...")
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Use IGNORE or handle duplicate if RPT-TEST exists
    cursor.execute("INSERT INTO report (Report_ID, Staff_ID, Report_Date, Report_Type) VALUES (%s, %s, %s, %s)",
                   ('RPT-TEST', staff_id, today, 'Daily'))
    conn.commit()
    print("SUCCESS: Report inserted.")
    
except mysql.connector.Error as err:
    print(f"FAILED: SQL Error: {err}")
finally:
    if 'cursor' in locals():
        cursor.close()
    if 'conn' in locals():
        conn.close()
