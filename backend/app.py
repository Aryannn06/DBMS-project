from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')

app = Flask(
    __name__,
    template_folder=os.path.join(FRONTEND_DIR, 'templates'),
    static_folder=os.path.join(FRONTEND_DIR, 'static')
)
app.secret_key = 'super_secret_greenville_key'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Aryan1804',
    'database': 'swm'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

@app.route('/')
def index():
    conn = get_db_connection()
    if not conn:
        return render_template('index.html', error="Database connection failed. Check credentials in app.py")
    cursor = conn.cursor(dictionary=True)
    stats = {}
    try:
        cursor.execute("SELECT COUNT(*) as count FROM staff")
        stats['staff_count'] = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM vehicle")
        stats['vehicle_count'] = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM complaint WHERE Complaint_Status = 'Pending'")
        stats['pending_complaints'] = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM garbage_bin")
        stats['total_bins'] = cursor.fetchone()['count']
    except mysql.connector.Error:
        stats = {'staff_count': 0, 'vehicle_count': 0, 'pending_complaints': 0, 'total_bins': 0}
    cursor.close()
    conn.close()
    return render_template('index.html', stats=stats)

# ================= STAFF CRUD =================
@app.route('/staff')
def staff():
    conn = get_db_connection()
    if not conn: return redirect(url_for('index'))
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM staff")
    staff_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('staff.html', staff=staff_data)

@app.route('/staff/add', methods=['POST'])
def add_staff():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO staff (Staff_ID, Name, Contact_No, Staff_Shift, Email) VALUES (%s, %s, %s, %s, %s)",
                       (request.form['staff_id'], request.form['name'], request.form['contact'], request.form['shift'], request.form['email']))
        conn.commit()
        flash('Staff member added successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('staff'))

@app.route('/staff/edit/<int:id>', methods=['POST'])
def edit_staff(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE staff SET Name=%s, Contact_No=%s, Staff_Shift=%s, Email=%s WHERE Staff_ID=%s",
                       (request.form['name'], request.form['contact'], request.form['shift'], request.form['email'], id))
        conn.commit()
        flash('Staff member updated successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('staff'))

@app.route('/staff/delete/<int:id>', methods=['POST'])
def delete_staff(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM staff WHERE Staff_ID=%s", (id,))
        conn.commit()
        flash('Staff member deleted successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Cannot delete staff (they might be assigned to vehicles/complaints)', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('staff'))

# ================= VEHICLE CRUD =================
@app.route('/vehicles')
def vehicles():
    conn = get_db_connection()
    if not conn: return redirect(url_for('index'))
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT v.*, s.Name as StaffName FROM vehicle v LEFT JOIN staff s ON v.Staff_ID = s.Staff_ID")
    vehicles_data = cursor.fetchall()
    cursor.execute("SELECT Staff_ID, Name FROM staff")
    staff_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('vehicles.html', vehicles=vehicles_data, staff=staff_data)

@app.route('/vehicles/add', methods=['POST'])
def add_vehicle():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO vehicle (Vehicle_ID, Vehicle_No, Driver, Staff_ID) VALUES (%s, %s, %s, %s)",
                       (request.form['vehicle_id'], request.form['vehicle_no'], request.form['driver'], request.form['staff_id'] or None))
        conn.commit()
        flash('Vehicle added successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('vehicles'))

@app.route('/vehicles/edit/<int:id>', methods=['POST'])
def edit_vehicle(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE vehicle SET Vehicle_No=%s, Driver=%s, Staff_ID=%s WHERE Vehicle_ID=%s",
                       (request.form['vehicle_no'], request.form['driver'], request.form['staff_id'] or None, id))
        conn.commit()
        flash('Vehicle updated successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('vehicles'))

@app.route('/vehicles/delete/<int:id>', methods=['POST'])
def delete_vehicle(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM vehicle WHERE Vehicle_ID=%s", (id,))
        conn.commit()
        flash('Vehicle deleted successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Cannot delete vehicle (it might have assigned bins)', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('vehicles'))

# ================= GARBAGE BIN CRUD =================
@app.route('/bins')
def bins():
    conn = get_db_connection()
    if not conn: return redirect(url_for('index'))
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT b.*, v.Vehicle_No FROM garbage_bin b LEFT JOIN vehicle v ON b.Vehicle_ID = v.Vehicle_ID")
    bins_data = cursor.fetchall()
    cursor.execute("SELECT Vehicle_ID, Vehicle_No FROM vehicle")
    vehicles_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('bins.html', bins=bins_data, vehicles=vehicles_data)

@app.route('/bins/add', methods=['POST'])
def add_bin():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO garbage_bin (Bin_ID, Garbage_Type, Capacity, Collection_Time, Vehicle_ID) VALUES (%s, %s, %s, %s, %s)",
                       (request.form['bin_id'], request.form['garbage_type'], request.form['capacity'], request.form['collection_time'] or None, request.form['vehicle_id'] or None))
        conn.commit()
        flash('Garbage Bin added successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('bins'))

@app.route('/bins/edit/<id>', methods=['POST'])
def edit_bin(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE garbage_bin SET Garbage_Type=%s, Capacity=%s, Collection_Time=%s, Vehicle_ID=%s WHERE Bin_ID=%s",
                       (request.form['garbage_type'], request.form['capacity'], request.form['collection_time'] or None, request.form['vehicle_id'] or None, id))
        conn.commit()
        flash('Garbage Bin updated successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('bins'))

@app.route('/bins/delete/<id>', methods=['POST'])
def delete_bin(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM garbage_bin WHERE Bin_ID=%s", (id,))
        conn.commit()
        flash('Garbage bin deleted successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error deleting bin', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('bins'))

# ================= COMPLAINTS CRUD =================
@app.route('/complaints')
def complaints():
    conn = get_db_connection()
    if not conn: return redirect(url_for('index'))
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT c.*, s.Name as StaffName FROM complaint c LEFT JOIN staff s ON c.Staff_ID = s.Staff_ID")
    complaints_data = cursor.fetchall()
    cursor.execute("SELECT Staff_ID, Name FROM staff")
    staff_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('complaints.html', complaints=complaints_data, staff=staff_data)

@app.route('/complaints/add', methods=['POST'])
def add_complaint():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO complaint (Complaint_ID, Complaint_Time, Location, Complaint_Status, Staff_ID) VALUES (%s, %s, %s, %s, %s)",
                       (request.form['complaint_id'], request.form['complaint_time'], request.form['location'], request.form['status'], request.form['staff_id'] or None))
        conn.commit()
        flash('Complaint logged successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('complaints'))

@app.route('/complaints/edit/<id>', methods=['POST'])
def edit_complaint(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE complaint SET Location=%s, Complaint_Status=%s, Staff_ID=%s WHERE Complaint_ID=%s",
                       (request.form['location'], request.form['status'], request.form['staff_id'] or None, id))
        conn.commit()
        flash('Complaint updated successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('complaints'))

@app.route('/complaints/delete/<id>', methods=['POST'])
def delete_complaint(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM complaint WHERE Complaint_ID=%s", (id,))
        conn.commit()
        flash('Complaint deleted successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error deleting complaint', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('complaints'))

# ================= REPORTS CRUD =================
from datetime import datetime

@app.route('/reports')
def reports():
    conn = get_db_connection()
    if not conn: return redirect(url_for('index'))
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT r.*, s.Name as StaffName FROM report r LEFT JOIN staff s ON r.Staff_ID = s.Staff_ID")
    reports_data = cursor.fetchall()

    # Calculate stats
    report_stats = {
        'total_reports': len(reports_data),
        'daily_count': sum(1 for r in reports_data if r['Report_Type'] == 'Daily'),
        'weekly_count': sum(1 for r in reports_data if r['Report_Type'] == 'Weekly'),
        'monthly_count': sum(1 for r in reports_data if r['Report_Type'] == 'Monthly')
    }

    cursor.execute("SELECT Staff_ID, Name FROM staff")
    staff_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('reports.html', reports=reports_data, staff=staff_data, report_stats=report_stats)

@app.route('/reports/add', methods=['POST'])
def add_report():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO report (Report_ID, Staff_ID, Report_Date, Report_Type) VALUES (%s, %s, %s, %s)",
                       (request.form['report_id'], request.form['staff_id'], request.form['report_date'], request.form['report_type']))
        conn.commit()
        flash('Report generated successfully!', 'success')
    except mysql.connector.Error as err:
        print(f"SQL Error in add_report: {err}")
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('reports'))

import random
import string

@app.route('/reports/generate', methods=['POST'])
def generate_report():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        # Generate random short ID for report up to 10 chars
        random_id = 'RPT' + ''.join(random.choices(string.digits, k=6))
        
        cursor.execute("INSERT INTO report (Report_ID, Staff_ID, Report_Date, Report_Type) VALUES (%s, %s, %s, %s)",
                       (random_id, request.form['staff_id'], today, request.form['report_type']))
        conn.commit()
        flash(f'Auto-generated report ({random_id}) created successfully!', 'success')
    except mysql.connector.Error as err:
        print(f"SQL Error in generate_report: {err}")
        flash(f'Error: {err}', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('reports'))

@app.route('/reports/delete/<id>/<int:staff_id>', methods=['POST'])
def delete_report(id, staff_id):
    # Primary key is composite (Report_ID, Staff_ID)
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM report WHERE Report_ID=%s AND Staff_ID=%s", (id, staff_id))
        conn.commit()
        flash('Report deleted successfully!', 'success')
    except mysql.connector.Error as err:
        flash(f'Error deleting report', 'error')
    cursor.close()
    conn.close()
    return redirect(url_for('reports'))

@app.route('/reports/view/<id>/<int:staff_id>')
def view_report(id, staff_id):
    conn = get_db_connection()
    if not conn: return redirect(url_for('reports'))
    cursor = conn.cursor(dictionary=True)
    
    # Query specific report
    cursor.execute("""
        SELECT r.*, s.Name as StaffName, s.Contact_No, s.Email 
        FROM report r 
        LEFT JOIN staff s ON r.Staff_ID = s.Staff_ID 
        WHERE r.Report_ID = %s AND r.Staff_ID = %s
    """, (id, staff_id))
    report_data = cursor.fetchone()
    
    if not report_data:
        flash('Report not found.', 'error')
        return redirect(url_for('reports'))
        
    # Get some quick system snapshot stats to make the report look full
    cursor.execute("SELECT COUNT(*) as count FROM complaint WHERE Complaint_Status = 'Pending'")
    pending = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM complaint WHERE Complaint_Status = 'Resolved'")
    resolved = cursor.fetchone()['count']
    
    cursor.close()
    conn.close()
    
    return render_template('view_report.html', report=report_data, pending=pending, resolved=resolved)

if __name__ == '__main__':
    app.run(debug=True)
