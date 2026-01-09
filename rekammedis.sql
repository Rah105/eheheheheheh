-- Reworked SQL for Medical Record system
-- Compatible with MySQL 8+ / MariaDB
-- Creates database `medical_record_db` and required tables
-- Adjust database name if needed

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";

CREATE DATABASE IF NOT EXISTS `medical_record_db` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE `medical_record_db`;

-- Drop old tables if exist (safe cleanup)
DROP TABLE IF EXISTS `doctor_notes`;
DROP TABLE IF EXISTS `prescriptions`;
DROP TABLE IF EXISTS `treatments`;
DROP TABLE IF EXISTS `diagnoses`;
DROP TABLE IF EXISTS `medical_records`;
DROP TABLE IF EXISTS `doctors`;
DROP TABLE IF EXISTS `users`;

-- Users table (with role and password_hash)
CREATE TABLE `users` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `email` VARCHAR(150) NOT NULL,
  `phone` VARCHAR(30) DEFAULT NULL,
  `password_hash` VARCHAR(255) NOT NULL,
  `role` ENUM('DOCTOR','ADMIN','USER') NOT NULL DEFAULT 'USER',
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Doctors table (separate service data; kept for convenience)
CREATE TABLE `doctors` (
  `id` VARCHAR(64) NOT NULL,
  `full_name` VARCHAR(150) NOT NULL,
  `specialization` VARCHAR(120) NOT NULL,
  `contact_number` VARCHAR(30) DEFAULT NULL,
  `active` TINYINT(1) NOT NULL DEFAULT 1,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_doctors_active` (`active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Medical records main table
CREATE TABLE `medical_records` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `appointment_id` VARCHAR(100) NOT NULL,
  `patient_id` VARCHAR(100) NOT NULL,
  `doctor_id` VARCHAR(64) NOT NULL,
  `visit_date` DATE NOT NULL,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_medrec_doctor` (`doctor_id`),
  KEY `idx_medrec_appointment` (`appointment_id`),
  CONSTRAINT `fk_medrec_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Diagnoses (one-to-many to medical_records)
CREATE TABLE `diagnoses` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `medical_record_id` INT UNSIGNED NOT NULL,
  `diagnosis` TEXT NOT NULL,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_diag_medrec` (`medical_record_id`),
  CONSTRAINT `fk_diag_medrec` FOREIGN KEY (`medical_record_id`) REFERENCES `medical_records` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Treatments (one-to-many to medical_records)
CREATE TABLE `treatments` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `medical_record_id` INT UNSIGNED NOT NULL,
  `treatment` TEXT NOT NULL,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_treat_medrec` (`medical_record_id`),
  CONSTRAINT `fk_treat_medrec` FOREIGN KEY (`medical_record_id`) REFERENCES `medical_records` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Prescriptions (one-to-many to medical_records)
CREATE TABLE `prescriptions` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `medical_record_id` INT UNSIGNED NOT NULL,
  `medicine_name` VARCHAR(255) NOT NULL,
  `dosage` VARCHAR(100) DEFAULT NULL,
  `instructions` TEXT DEFAULT NULL,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_rx_medrec` (`medical_record_id`),
  CONSTRAINT `fk_rx_medrec` FOREIGN KEY (`medical_record_id`) REFERENCES `medical_records` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Doctor notes (one-to-many to medical_records)
CREATE TABLE `doctor_notes` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `medical_record_id` INT UNSIGNED NOT NULL,
  `notes` TEXT NOT NULL,
  `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_notes_medrec` (`medical_record_id`),
  CONSTRAINT `fk_notes_medrec` FOREIGN KEY (`medical_record_id`) REFERENCES `medical_records` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

COMMIT;
