
from database import connect_database


def get_completed_tasks():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                T.Task_ID,
                T.Report_ID,
                R.Bin_Location
            FROM CollectionTasks T
            LEFT JOIN WasteReports R
                ON T.Report_ID = R.Report_ID
            WHERE T.Status = 'Completed'
            ORDER BY T.Task_ID DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_materials():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT Material_ID, Material_Name, Unit
            FROM Materials
            ORDER BY Material_Name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def add_sorting_detail(
    task_id,
    material_id,
    accepted_quantity,
    rejected_quantity,
    rejection_reason
):

    accepted_quantity = float(accepted_quantity)
    rejected_quantity = float(rejected_quantity)

    if accepted_quantity < 0 or rejected_quantity < 0:
        raise ValueError("Quantities cannot be negative.")

    if accepted_quantity + rejected_quantity <= 0:
        raise ValueError("Enter at least one quantity.")

    if rejected_quantity > 0 and not rejection_reason.strip():
        raise ValueError("Rejection reason is required.")

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT Status
            FROM CollectionTasks
            WHERE Task_ID = ?
        """, (task_id,))

        task = cursor.fetchone()

        if task is None or task[0] != "Completed":
            raise ValueError("Task must be completed before sorting.")

        cursor.execute("""
            INSERT INTO SortingDetails (
                Accepted_Quantity,
                Rejected_Quantity,
                Sorted_At,
                Rejection_Reason,
                Task_ID,
                Material_ID
            )
            VALUES (?, ?, CURRENT_TIMESTAMP, ?, ?, ?)
        """, (
            accepted_quantity,
            rejected_quantity,
            rejection_reason.strip() or None,
            task_id,
            material_id
        ))

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_sorting_details():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                S.Sorting_ID,
                S.Task_ID,
                M.Material_Name,
                S.Accepted_Quantity,
                S.Rejected_Quantity,
                M.Unit,
                S.Sorted_At,
                S.Rejection_Reason
            FROM SortingDetails S
            JOIN Materials M
                ON S.Material_ID = M.Material_ID
            ORDER BY S.Sorting_ID DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()
