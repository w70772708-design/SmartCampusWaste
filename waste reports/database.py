import sqlite3

DB_NAME = "new.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def fetch_reports(search_query=""):
    """Fetch waste reports from the database with optional search filtering"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if search_query:
        query = """
            SELECT Report_ID, Bin_Location, Report_Type, Created_At, Status 
            FROM WasteReports 
            WHERE Bin_Location LIKE ? OR Status LIKE ? OR Report_Type LIKE ?
            ORDER BY Report_ID DESC
        """
        param = f"%{search_query}%"
        cursor.execute(query, (param, param, param))
    else:
        query = """
            SELECT Report_ID, Bin_Location, Report_Type, Created_At, Status 
            FROM WasteReports
            ORDER BY Report_ID DESC
        """
        cursor.execute(query)
        
    rows = cursor.fetchall()
    conn.close()
    return rows

def insert_report(bin_location, user_id, report_type):
    """Insert a new waste report into the database"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO WasteReports (Bin_Location, Description, Status, User_ID, Building_ID, Report_Type)
            VALUES (?, '', 'Pending', ?, 1, ?)
        """
        cursor.execute(query, (bin_location, user_id, report_type))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error while inserting report: {e}")
        success = False
    finally:
        conn.close()
    return success

def update_report_status(report_id, new_status):
    """Update the status of a specific report"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE WasteReports SET Status = ? WHERE Report_ID = ?", (new_status, report_id))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error while updating status: {e}")
        success = False
    finally:
        conn.close()
    return success

def delete_report(report_id):
    """Delete or hide a report from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM WasteReports WHERE Report_ID = ?", (report_id,))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error while deleting report: {e}")
        success = False
    finally:
        conn.close()
    return success

def get_all_users():
    """Retrieve all users registered in the system"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT User_ID, First_Name || ' ' || Last_Name FROM Users")
    users = cursor.fetchall()
    conn.close()
    return users