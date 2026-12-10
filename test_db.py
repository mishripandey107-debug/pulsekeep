import mysql.connector

from utils.database import get_connection

try:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print("SUCCESS! Connected. Tables found:", len(tables))
    cursor.close()
    connection.close()
except mysql.connector.Error as error:
    print("CONNECTION FAILED:", error)
