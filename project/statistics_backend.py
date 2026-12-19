
from database import connect_database


def get_summary():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM WasteReports
        """)
        total_reports = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM WasteReports
            WHERE Status = 'Pending'
        """)
        pending_reports = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(
                SUM(Accepted_Quantity), 0
            )
            FROM SortingDetails
        """)
        accepted_waste = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(
                SUM(Unit_Price * Quantity_Sold), 0
            )
            FROM RecyclingSales
        """)
        total_revenue = cursor.fetchone()[0]

        return {
            "total_reports": total_reports,
            "pending_reports": pending_reports,
            "accepted_waste": accepted_waste,
            "total_revenue": total_revenue
        }

    finally:
        connection.close()


def get_reports_by_status():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT Status, COUNT(*)
            FROM WasteReports
            GROUP BY Status
            ORDER BY Status
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_waste_by_material():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                M.Material_Name,
                M.Unit,
                COALESCE(SUM(D.Accepted_Quantity), 0),
                COALESCE(SUM(D.Rejected_Quantity), 0)
            FROM Materials M
            LEFT JOIN SortingDetails D
                ON M.Material_ID = D.Material_ID
            GROUP BY
                M.Material_ID,
                M.Material_Name,
                M.Unit
            ORDER BY M.Material_Name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_reports_by_building():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                B.Building_Name,
                COUNT(R.Report_ID)
            FROM Buildings B
            LEFT JOIN WasteReports R
                ON B.Building_ID = R.Building_ID
            GROUP BY B.Building_ID, B.Building_Name
            ORDER BY B.Building_Name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_sales_by_material():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                M.Material_Name,
                M.Unit,
                COALESCE(SUM(S.Quantity_Sold), 0),
                COALESCE(
                    SUM(S.Unit_Price * S.Quantity_Sold), 0
                )
            FROM Materials M
            LEFT JOIN RecyclingSales S
                ON M.Material_ID = S.Material_ID
            GROUP BY
                M.Material_ID,
                M.Material_Name,
                M.Unit
            ORDER BY M.Material_Name
        """)

        return cursor.fetchall()

    finally:
        connection.close()
