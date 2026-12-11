import os

import certifi
import mysql.connector

from config import Config


def get_connection():
    options = {}
    if os.getenv("MYSQL_SSL") == "1":
        options = {"ssl_ca": certifi.where(), "ssl_verify_cert": True, "ssl_verify_identity": True}
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        **options,
    )
