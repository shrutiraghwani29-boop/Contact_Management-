
from database import connect_database
from werkzeug.security import generate_password_hash


def create_company_and_admin(
    company_name, company_email, phone, address,
    user_name, user_email, password
):
    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO tenants
            (company_name, email, phone, address)
            VALUES (%s, %s, %s, %s)
        """, (company_name, company_email, phone, address))

        tenant_id = cursor.lastrowid

        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users
            (tenant_id, user_name, email, password, role)
            VALUES (%s, %s, %s, %s, 'Admin')
        """, (tenant_id, user_name, user_email, hashed_password))

        connection.commit()
        return True

    except Exception as error:
        print("Company registration error:", error)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def get_company(tenant_id):
    connection = connect_database()

    if not connection:
        return None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM tenants
            WHERE tenant_id = %s
        """, (tenant_id,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()
