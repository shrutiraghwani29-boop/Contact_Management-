
from database import connect_database


# Create Tag
def create_tag(tenant_id, tag_name):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO tags (tenant_id, tag_name)
        VALUES (%s, %s)
        """

        cursor.execute(query, (tenant_id, tag_name))
        connection.commit()

        cursor.close()
        connection.close()

        return True

    except Exception as error:
        print("Tag error:", error)
        connection.rollback()
        connection.close()
        return False


# Get All Tags of One Tenant
def get_all_tags(tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM tags WHERE tenant_id = %s",
        (tenant_id,)
    )

    tags = cursor.fetchall()

    cursor.close()
    connection.close()

    return tags


# Assign Tag to a Contact
def assign_tag(contact_id, tag_name, tenant_id):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        # Check that the contact belongs to this tenant
        cursor.execute(
            """
            SELECT contact_id FROM contacts
            WHERE contact_id = %s AND tenant_id = %s
            """,
            (contact_id, tenant_id)
        )

        contact = cursor.fetchone()

        if not contact:
            cursor.close()
            connection.close()
            return False

        # Check that the tag belongs to this tenant
        cursor.execute(
            """
            SELECT tag_id FROM tags
            WHERE tag_name = %s AND tenant_id = %s
            """,
            (tag_name, tenant_id)
        )

        tag = cursor.fetchone()

        if not tag:
            cursor.close()
            connection.close()
            return False

        tag_id = tag[0]

        cursor.execute(
            """
            INSERT INTO contact_tags (contact_id, tag_id)
            VALUES (%s, %s)
            """,
            (contact_id, tag_id)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return True

    except Exception as error:
        print("Assign tag error:", error)
        connection.rollback()
        connection.close()
        return False


# View Tags Assigned to a Contact
def view_tags(contact_id, tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT tags.tag_name
    FROM tags
    JOIN contact_tags
        ON tags.tag_id = contact_tags.tag_id
    JOIN contacts
        ON contacts.contact_id = contact_tags.contact_id
    WHERE contact_tags.contact_id = %s
    AND contacts.tenant_id = %s
    AND tags.tenant_id = %s
    """

    cursor.execute(query, (contact_id, tenant_id, tenant_id))

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result
