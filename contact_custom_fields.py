
from database import connect_database


def get_contact_fields(contact_id, tenant_id):
    connection = connect_database()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT cf.field_id, cf.field_name, cf.field_type,
               ccf.field_value
        FROM custom_fields cf
        LEFT JOIN contact_custom_fields ccf
          ON cf.field_id = ccf.field_id
          AND ccf.contact_id = %s
          AND ccf.tenant_id = %s
        WHERE cf.tenant_id = %s
    """, (contact_id, tenant_id, tenant_id))

    result = cursor.fetchall()
    cursor.close()
    connection.close()
    return result


def save_contact_fields(contact_id, tenant_id, form_data):
    connection = connect_database()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT contact_id FROM contacts
            WHERE contact_id = %s AND tenant_id = %s
        """, (contact_id, tenant_id))

        if not cursor.fetchone():
            return False

        cursor.execute("""
            SELECT field_id FROM custom_fields
            WHERE tenant_id = %s
        """, (tenant_id,))

        field_ids = [row[0] for row in cursor.fetchall()]

        for field_id in field_ids:
            value = form_data.get(str(field_id), "")

            cursor.execute("""
                INSERT INTO contact_custom_fields
                (tenant_id, contact_id, field_id, field_value)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                field_value = VALUES(field_value)
            """, (tenant_id, contact_id, field_id, value))

        connection.commit()
        return True

    except Exception as error:
        print("Custom field error:", error)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()
