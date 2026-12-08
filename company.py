from database import connect_database

def add_company():
    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        company_name = input("Enter company name: ")
        email = input("Enter company email: ")
        phone = input("Enter phone number: ")
        address = input("Enter company address: ")

        query = """
        INSERT INTO companies
        (company_name, email, phone, address)
        VALUES (%s, %s, %s, %s)
        """

        values = (company_name, email, phone, address)

        cursor.execute(query, values)
        connection.commit()

        print("Company registered successfully!")

        cursor.close()
        connection.close()


add_company()