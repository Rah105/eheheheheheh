CREATE TABLE IF NOT EXISTS medical_records (
  id SERIAL PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  visit_time TIMESTAMP NOT NULL,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS diagnoses (
  id SERIAL PRIMARY KEY,
  record_id INT NOT NULL REFERENCES medical_records(id) ON DELETE CASCADE,
  code VARCHAR(20),
  description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS treatments (
  id SERIAL PRIMARY KEY,
  record_id INT NOT NULL REFERENCES medical_records(id) ON DELETE CASCADE,
  description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prescriptions (
  id SERIAL PRIMARY KEY,
  record_id INT NOT NULL REFERENCES medical_records(id) ON DELETE CASCADE,
  drug_name VARCHAR(120) NOT NULL,
  dosage VARCHAR(120),
  instructions TEXT
);
