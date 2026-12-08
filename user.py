
from database import connect_database
from werkzeug.security import generate_password_hash, check_password_hash


def add_user(tenant_id, user_name, email, password, role):
    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users
            (tenant_id, user_name, email, password, role)
            VALUES (%s, %s, %s, %s, %s)
        """, (tenant_id, user_name, email, hashed_password, role))

        connection.commit()
        return True

    except Exception as error:
        print("User registration error:", error)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def get_all_users(tenant_id):
    connection = connect_database()

    if not connection:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT user_id, tenant_id, user_name,
                   email, role, created_at
            FROM users
            WHERE tenant_id = %s
        """, (tenant_id,))

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def update_user(user_id, tenant_id, user_name, email, role):
    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET user_name = %s, email = %s, role = %s
            WHERE user_id = %s AND tenant_id = %s
        """, (user_name, email, role, user_id, tenant_id))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("User update error:", error)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def delete_user(user_id, tenant_id):
    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM users
            WHERE user_id = %s AND tenant_id = %s
        """, (user_id, tenant_id))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("User delete error:", error)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def login_user(email, password):
    connection = connect_database()

    if not connection:
        return None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT user_id, tenant_id, user_name,
                   email, password, role
            FROM users
            WHERE email = %s
        """, (email,))

        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            return user

        return None

    finally:
        cursor.close()
        connection.close()
