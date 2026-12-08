import mysql.connector

def connect_database():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="ShRutiG@2901",
            database="contact"
        )

        if connection.is_connected():
            print("Database connected successfully!")

        return connection

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None

if __name__ == "__main__":
    connection = connect_database()

    if connection:
        connection.close()