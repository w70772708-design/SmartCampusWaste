from database import connect_database


def get_reports_for_tasks():
    """Get approved reports that do not have a collection task yet."""
    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                R.Report_ID,
                R.Bin_Location,
                R.Status
            FROM WasteReports R
            WHERE
                R.Status = 'Approved'
                AND NOT EXISTS (
                    SELECT 1
                    FROM CollectionTasks T
                    WHERE T.Report_ID = R.Report_ID
                )
            ORDER BY R.Report_ID DESC
        """)
        return cursor.fetchall()
    finally:
        connection.close()


def get_workers():
    """Get available workers (and users) for task assignment."""
    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                User_ID,
                First_Name,
                Last_Name,
                Role
            FROM Users
            WHERE Role = 'Worker'
            ORDER BY First_Name
        """)
        return cursor.fetchall()
    finally:
        connection.close()


def create_collection_task(report_id, worker_id):
    """Create a collection task for a report."""
    connection = connect_database()
    try:
        cursor = connection.cursor()

        cursor.execute("SELECT Report_ID FROM WasteReports WHERE Report_ID = ?", (report_id,))
        if cursor.fetchone() is None:
            raise ValueError("Selected report does not exist.")

        cursor.execute("SELECT User_ID FROM Users WHERE User_ID = ?", (worker_id,))
        if cursor.fetchone() is None:
            raise ValueError("Selected worker does not exist.")

        cursor.execute("SELECT Task_ID FROM CollectionTasks WHERE Report_ID = ?", (report_id,))
        if cursor.fetchone() is not None:
            raise ValueError("This report already has a collection task.")

        cursor.execute("""
            INSERT INTO CollectionTasks (
                Status,
                Assigned_At,
                Started_At,
                Completed_At,
                Report_ID,
                Worker_ID
            )
            VALUES ('Assigned', CURRENT_TIMESTAMP, NULL, NULL, ?, ?)
        """, (report_id, worker_id))

        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_collection_tasks():
    """Get all collection tasks with report and worker information."""
    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                T.Task_ID,
                T.Report_ID,
                R.Bin_Location,
                U.First_Name || ' ' || U.Last_Name,
                T.Status,
                T.Assigned_At,
                T.Started_At,
                T.Completed_At
            FROM CollectionTasks T
            LEFT JOIN WasteReports R
                ON T.Report_ID = R.Report_ID
            LEFT JOIN Users U
                ON T.Worker_ID = U.User_ID
            ORDER BY T.Task_ID DESC
        """)
        return cursor.fetchall()
    finally:
        connection.close()


def update_task_status(task_id, new_status):
    """Update a collection task status and its timestamps."""
    allowed_statuses = ["Assigned", "In Progress", "Completed"]
    if new_status not in allowed_statuses:
        raise ValueError("Invalid task status.")

    connection = connect_database()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE CollectionTasks
            SET
                Status = ?,
                Started_At = CASE
                    WHEN ? = 'In Progress' AND Started_At IS NULL
                    THEN CURRENT_TIMESTAMP
                    ELSE Started_At
                END,
                Completed_At = CASE
                    WHEN ? = 'Completed'
                    THEN CURRENT_TIMESTAMP
                    ELSE Completed_At
                END
            WHERE Task_ID = ?
        """, (new_status, new_status, new_status, task_id))

        connection.commit()
        if cursor.rowcount == 0:
            raise ValueError("Collection task was not found.")
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
