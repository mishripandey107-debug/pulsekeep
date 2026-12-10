import secrets

from werkzeug.security import generate_password_hash

from utils.database import get_connection


def find_by_email(email):
    db = get_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    db.close()
    return user


def get_patient_code(user_id):
    db = get_connection()
    cursor = db.cursor()
    cursor.execute("SELECT patient_code FROM patient_profiles WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    db.close()
    return row[0] if row else None


def create_user(data):
    db = get_connection()
    try:
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (data["full_name"], data["email"], generate_password_hash(data["password"]), data["role"]),
        )
        user_id = cursor.lastrowid
        if data["role"] == "patient":
            cursor.execute(
                "INSERT INTO patient_profiles (user_id, patient_code) VALUES (%s, %s)",
                (user_id, "PK-" + secrets.token_hex(4).upper()),
            )
        else:
            cursor.execute(
                "INSERT INTO doctor_profiles (user_id, specialization, license_number, hospital) VALUES (%s, %s, %s, %s)",
                (user_id, data["specialization"], data["license_number"], data["hospital"]),
            )
        db.commit()
    finally:
        db.close()
