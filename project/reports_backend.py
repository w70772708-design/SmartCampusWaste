from database import connect_database


def get_buildings():
    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT Building_ID, Building_Name FROM Buildings ORDER BY Building_Name")
        return cursor.fetchall()
    finally:
        connection.close()


def add_report(bin_location, description, user_id, building_id, report_type):
    if not bin_location.strip():
        raise ValueError("Bin location is required.")
    if not description.strip():
        raise ValueError("Description is required.")
    if report_type not in ("Bin Issue", "Recycling Submission"):
        raise ValueError("Invalid report type.")

    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO WasteReports (
                Bin_Location, Description, Status, Created_At,
                User_ID, Building_ID, Reviewer_ID, Report_Type
            )
            VALUES (?, ?, 'Pending', CURRENT_TIMESTAMP, ?, ?, NULL, ?)
        """, (bin_location.strip(), description.strip(), user_id, building_id, report_type))
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_reports(search_text="", status_filter="All"):
    connection = connect_database()
    try:
        cursor = connection.cursor()
        search_value = f"%{search_text.strip()}%"

        query = """
            SELECT
                R.Report_ID, R.Bin_Location, R.Description, R.Status,
                R.Created_At, B.Building_Name, R.Report_Type,
                U.First_Name || ' ' || U.Last_Name
            FROM WasteReports R
            LEFT JOIN Buildings B ON R.Building_ID = B.Building_ID
            LEFT JOIN Users U ON R.User_ID = U.User_ID
            WHERE (
                R.Bin_Location LIKE ?
                OR R.Description LIKE ?
                OR B.Building_Name LIKE ?
                OR R.Report_Type LIKE ?
            )
        """
        params = [search_value, search_value, search_value, search_value]

        if status_filter and status_filter != "All":
            query += " AND R.Status = ?"
            params.append(status_filter)

        query += " ORDER BY R.Report_ID DESC"
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        connection.close()


def update_report_status(report_id, new_status, reviewer_id=None):
    allowed_statuses = ["Pending", "Approved", "Rejected", "Completed"]
    if new_status not in allowed_statuses:
        raise ValueError("Invalid report status.")

    connection = connect_database()
    try:
        cursor = connection.cursor()
        if reviewer_id is None:
            cursor.execute("UPDATE WasteReports SET Status = ? WHERE Report_ID = ?", (new_status, report_id))
        else:
            cursor.execute(
                "UPDATE WasteReports SET Status = ?, Reviewer_ID = ? WHERE Report_ID = ?",
                (new_status, reviewer_id, report_id)
            )
        connection.commit()
        if cursor.rowcount == 0:
            raise ValueError("Report was not found.")
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
