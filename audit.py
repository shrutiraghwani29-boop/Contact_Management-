
from database import connect_database


def add_audit_log(contact_id, user_id, action, description):

    connection = connect_database()

    if not connection:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO audit_logs
        (contact_id, user_id, action, description)
        VALUES (%s, %s, %s, %s)
        """

        values = (contact_id, user_id, action, description)

        cursor.execute(query, values)
        connection.commit()

        return True

    except Exception as error:
        print("Audit log error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
