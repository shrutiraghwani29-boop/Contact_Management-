import mysql.connector

def get_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="ShRutiG@2901",
            database="contact_management"
        )

        if conn.is_connected():
            print("Database connected successfully!")

        return conn

    except mysql.connector.Error as e:
        print("Database connection failed:", e)
        return None