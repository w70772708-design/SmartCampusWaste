
from database import connect_database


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


def add_sale(
    unit_price,
    quantity_sold,
    buyer_company,
    material_id,
    recorded_by
):

    unit_price = float(unit_price)
    quantity_sold = float(quantity_sold)

    if unit_price <= 0:
        raise ValueError("Unit price must be greater than zero.")

    if quantity_sold <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if not buyer_company.strip():
        raise ValueError("Buyer company is required.")

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO RecyclingSales (
                Unit_Price,
                Quantity_Sold,
                Buyer_Company,
                Sold_At,
                Material_ID,
                Recorded_By
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, ?, ?)
        """, (
            unit_price,
            quantity_sold,
            buyer_company.strip(),
            material_id,
            recorded_by
        ))

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_sales(search_text=""):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        search_value = f"%{search_text.strip()}%"

        cursor.execute("""
            SELECT
                S.Sale_ID,
                M.Material_Name,
                S.Quantity_Sold,
                M.Unit,
                S.Unit_Price,
                S.Buyer_Company,
                S.Sold_At,
                U.First_Name || ' ' || U.Last_Name,
                S.Unit_Price * S.Quantity_Sold
            FROM RecyclingSales S
            JOIN Materials M
                ON S.Material_ID = M.Material_ID
            LEFT JOIN Users U
                ON S.Recorded_By = U.User_ID
            WHERE
                M.Material_Name LIKE ?
                OR S.Buyer_Company LIKE ?
            ORDER BY S.Sale_ID DESC
        """, (search_value, search_value))

        return cursor.fetchall()

    finally:
        connection.close()


def get_total_revenue():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(
                SUM(Unit_Price * Quantity_Sold), 0
            )
            FROM RecyclingSales
        """)

        return cursor.fetchone()[0]

    finally:
        connection.close()
