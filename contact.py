
from database import connect_database
import csv
import io


# Add Contact

def add_contact(tenant_id, first_name, last_name, email, phone, company):

    connection = connect_database()
    if not connection:
        return None

    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO contacts
        (tenant_id, first_name, last_name, email, phone, company)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            tenant_id, first_name, last_name,
            email, phone, company
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.lastrowid

    except Exception as error:
        print("Add contact error:", error)
        connection.rollback()
        return None

    finally:
        cursor.close()
        connection.close()



# Get Contacts of One Tenant
def get_all_contacts(tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM contacts WHERE tenant_id = %s",
        (tenant_id,)
    )

    contacts = cursor.fetchall()

    cursor.close()
    connection.close()

    return contacts


# Update Contact
def update_contact(contact_id, tenant_id, first_name, last_name, email, phone, company):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        query = """
        UPDATE contacts
        SET first_name = %s,
            last_name = %s,
            email = %s,
            phone = %s,
            company = %s
        WHERE contact_id = %s AND tenant_id = %s
        """

        values = (
            first_name, last_name, email,
            phone, company, contact_id, tenant_id
        )

        cursor.execute(query, values)
        connection.commit()

        updated = cursor.rowcount > 0

        cursor.close()
        connection.close()

        return updated

    except Exception as error:
        print("Contact update error:", error)
        connection.rollback()
        connection.close()
        return False


# Delete Contact
def delete_contact(contact_id, tenant_id):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        query = """
        DELETE FROM contacts
        WHERE contact_id = %s AND tenant_id = %s
        """

        cursor.execute(query, (contact_id, tenant_id))
        connection.commit()

        deleted = cursor.rowcount > 0

        cursor.close()
        connection.close()

        return deleted

    except Exception as error:
        print("Contact delete error:", error)
        connection.rollback()
        connection.close()
        return False


# Search Contacts
def search_contacts(search, tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT * FROM contacts
    WHERE tenant_id = %s
    AND (
        first_name LIKE %s
        OR last_name LIKE %s
        OR email LIKE %s
        OR phone LIKE %s
        OR company LIKE %s
    )
    """

    value = "%" + search + "%"

    cursor.execute(
        query,
        (tenant_id, value, value, value, value, value)
    )

    contacts = cursor.fetchall()

    cursor.close()
    connection.close()

    return contacts


# Filter Contacts
def filter_contacts(company_name, tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT * FROM contacts
    WHERE tenant_id = %s
    AND company LIKE %s
    """

    cursor.execute(
        query,
        (tenant_id, "%" + company_name + "%")
    )

    contacts = cursor.fetchall()

    cursor.close()
    connection.close()

    return contacts


# Import Contacts from CSV
def import_contacts(file, tenant_id):

    connection = connect_database()

    if not connection:
        return False

    try:
        cursor = connection.cursor()

        content = file.read().decode('utf-8-sig')
        csv_reader = csv.DictReader(io.StringIO(content))

        required_columns = [
            'first_name',
            'last_name',
            'email',
            'phone',
            'company'
        ]

        if not csv_reader.fieldnames:
            raise ValueError("CSV file is empty or missing headers")

        if not all(column in csv_reader.fieldnames for column in required_columns):
            raise ValueError("CSV file has incorrect column names")

        for row in csv_reader:

            query = """
            INSERT INTO contacts
            (tenant_id, first_name, last_name, email, phone, company)
            VALUES (%s, %s, %s, %s, %s, %s)
            """

            values = (
                tenant_id,
                row['first_name'],
                row['last_name'],
                row['email'],
                row['phone'],
                row['company']
            )

            cursor.execute(query, values)

        connection.commit()

        cursor.close()
        connection.close()

        return True

    except Exception as error:
        print("CSV Import Error:", error)
        connection.rollback()
        cursor.close()
        connection.close()
        return False


# Export Contacts
def export_contacts(tenant_id):

    connection = connect_database()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT first_name, last_name, email, phone, company
    FROM contacts
    WHERE tenant_id = %s
    """

    cursor.execute(query, (tenant_id,))

    contacts = cursor.fetchall()

    cursor.close()
    connection.close()

    return contacts
