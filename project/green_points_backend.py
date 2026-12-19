
from database import connect_database


def get_user_points(user_id):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT Green_Points
            FROM Users
            WHERE User_ID = ?
        """, (user_id,))

        result = cursor.fetchone()

        if result is None:
            raise ValueError("User was not found.")

        return result[0] or 0

    finally:
        connection.close()


def get_all_users():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                User_ID,
                First_Name,
                Last_Name,
                Email,
                Green_Points
            FROM Users
            ORDER BY First_Name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def add_points(user_id, points, awarded_by):

    points = int(points)

    if points <= 0:
        raise ValueError("Points must be greater than zero.")

    connection = connect_database()

    try:
        cursor = connection.cursor()

        # Verify that the person awarding points is an administrator
        cursor.execute("""
            SELECT Role
            FROM Users
            WHERE User_ID = ?
        """, (awarded_by,))

        admin = cursor.fetchone()

        if admin is None or str(admin[0]).strip().lower() not in (
            "admin", "administrator"
        ):
            raise PermissionError(
                "Only administrators can award Green Points."
            )

        cursor.execute("""
            UPDATE Users
            SET Green_Points = COALESCE(Green_Points, 0) + ?
            WHERE User_ID = ?
        """, (points, user_id))

        if cursor.rowcount == 0:
            raise ValueError("Target user was not found.")

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def redeem_points(user_id, points):

    points = int(points)

    if points <= 0:
        raise ValueError("Points must be greater than zero.")

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Users
            SET Green_Points = COALESCE(Green_Points, 0) - ?
            WHERE User_ID = ?
              AND COALESCE(Green_Points, 0) >= ?
        """, (points, user_id, points))

        if cursor.rowcount == 0:

            cursor.execute("""
                SELECT User_ID
                FROM Users
                WHERE User_ID = ?
            """, (user_id,))

            if cursor.fetchone() is None:
                raise ValueError("User was not found.")

            raise ValueError(
                "Insufficient Green Points balance."
            )

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
