CREATE DATABASE hospital_db;
USE hospital_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(50),
    role VARCHAR(20)
);

INSERT INTO users (username, password, role)
VALUES ('admin', 'admin123', 'admin');

CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    specialization VARCHAR(100),
    available BOOLEAN
);

INSERT INTO doctors (name, specialization, available) VALUES
('Dr. Sharma', 'Cardiologist', TRUE),
('Dr. Mehta', 'Neurologist', FALSE);

CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    disease VARCHAR(100)
);

INSERT INTO patients (name, age, disease) VALUES
('Rahul', 25, 'Fever'),
('Anita', 30, 'Diabetes');

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    doctor_id INT,
    date DATE
);

CREATE TABLE emergency (
    id INT AUTO_INCREMENT PRIMARY KEY,
    contact_number VARCHAR(15)
);

INSERT INTO emergency (contact_number) VALUES ('108');