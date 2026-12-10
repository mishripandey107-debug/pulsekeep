from utils.database import get_connection

SECTIONS = {
    "history": {"table": "medical_history", "title": "Medical history", "fields": [
        ("condition_name", "Condition", "text", True), ("diagnosed_on", "Diagnosed on", "date", False),
        ("status", "Status", "text", False), ("notes", "Notes", "text", False)]},
    "allergies": {"table": "allergies", "title": "Allergies", "fields": [
        ("allergen", "Allergic to", "text", True), ("reaction", "Reaction", "text", False),
        ("severity", "Severity", "select", True)]},
    "vaccinations": {"table": "vaccinations", "title": "Vaccinations", "fields": [
        ("vaccine_name", "Vaccine", "text", True), ("dose", "Dose", "text", False),
        ("given_on", "Given on", "date", False), ("provider", "Given by", "text", False)]},
}


def run(sql, values=(), fetch=False):
    db = get_connection()
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(sql, values)
        if fetch:
            return cursor.fetchall()
        db.commit()
    finally:
        db.close()
