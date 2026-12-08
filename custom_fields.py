
from database import connect_database


# Add Custom Field
def add_custom_field(tenant_id, field_name, field_type):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO custom_fields
        (tenant_id, field_name, field_type)
        VALUES (%s, %s, %s)
        """

        values = (tenant_id, field_name, field_type)

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return True

    except Exception as error:
        print("Custom field error:", error)
        connection.rollback()
        connection.close()
        return False


# Get Custom Fields of One Tenant
def get_all_custom_fields(tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM custom_fields WHERE tenant_id = %s",
        (tenant_id,)
    )

    fields = cursor.fetchall()

    cursor.close()
    connection.close()

    return fields
