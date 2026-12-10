from models.medical_records import run


def log(actor_id, patient_id, action, details=""):
    run("INSERT INTO activity_logs (actor_id, patient_id, action, details) VALUES (%s, %s, %s, %s)",
        (actor_id, patient_id, action, details[:255]))


def has_access(doctor_id, patient_id):
    return bool(run("SELECT id FROM access_permissions WHERE doctor_id = %s AND patient_id = %s "
                    "AND status = 'granted'", (doctor_id, patient_id), True))
