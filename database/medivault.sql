CREATE DATABASE IF NOT EXISTS medivault
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE medivault;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('patient','doctor') NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patient_profiles (
  user_id INT PRIMARY KEY,
  patient_code VARCHAR(20) NOT NULL UNIQUE,
  date_of_birth DATE,
  gender VARCHAR(20),
  phone VARCHAR(20),
  address VARCHAR(255),
  emergency_contact VARCHAR(100),
  blood_group VARCHAR(5),
  height_cm DECIMAL(5,2),
  weight_kg DECIMAL(5,2),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS doctor_profiles (
  user_id INT PRIMARY KEY,
  specialization VARCHAR(100),
  license_number VARCHAR(50),
  hospital VARCHAR(150),
  phone VARCHAR(20),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medical_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  condition_name VARCHAR(150) NOT NULL,
  diagnosed_on DATE,
  status VARCHAR(30),
  notes TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS allergies (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  allergen VARCHAR(100) NOT NULL,
  reaction VARCHAR(255),
  severity ENUM('mild','moderate','severe') DEFAULT 'mild',
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS vaccinations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  vaccine_name VARCHAR(100) NOT NULL,
  dose VARCHAR(30),
  given_on DATE,
  provider VARCHAR(150),
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS prescriptions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT,
  medicine_name VARCHAR(150) NOT NULL,
  dosage VARCHAR(100),
  instructions TEXT,
  prescribed_on DATE NOT NULL,
  stored_filename VARCHAR(255),
  original_filename VARCHAR(255),
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE,
  FOREIGN KEY (doctor_id) REFERENCES doctor_profiles(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS lab_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,
  category VARCHAR(50) NOT NULL DEFAULT 'Other',
  report_date DATE NOT NULL,
  stored_filename VARCHAR(255) NOT NULL,
  original_filename VARCHAR(255) NOT NULL,
  extracted_text MEDIUMTEXT,
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS access_permissions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  status ENUM('granted','revoked') NOT NULL DEFAULT 'granted',
  granted_at DATETIME,
  revoked_at DATETIME,
  UNIQUE KEY one_per_pair (patient_id, doctor_id),
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE,
  FOREIGN KEY (doctor_id) REFERENCES doctor_profiles(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS consultation_notes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT,
  visit_date DATE NOT NULL,
  notes TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE,
  FOREIGN KEY (doctor_id) REFERENCES doctor_profiles(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS health_readings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  report_id INT,
  test_name VARCHAR(100) NOT NULL,
  test_value DECIMAL(10,2) NOT NULL,
  unit VARCHAR(30),
  reading_date DATE NOT NULL,
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE,
  FOREIGN KEY (report_id) REFERENCES lab_reports(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS activity_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  actor_id INT,
  patient_id INT,
  action VARCHAR(100) NOT NULL,
  details VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (actor_id) REFERENCES users(id) ON DELETE SET NULL,
  FOREIGN KEY (patient_id) REFERENCES patient_profiles(user_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS stored_files (name VARCHAR(255) PRIMARY KEY, data MEDIUMBLOB NOT NULL);
