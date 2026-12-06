-- HIMATIKA ARCHIVE - skema database (MySQL 8 / MariaDB)
-- Dump berisi data: lihat README bagian "Membuat dump database".
CREATE TABLE IF NOT EXISTS users (
  id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
  username      VARCHAR(50)  NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS members (
  id                 BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  member_code        VARCHAR(30)  NOT NULL,
  nim_ciphertext     LONGTEXT     NOT NULL,
  name_ciphertext    LONGTEXT     NOT NULL,
  email_ciphertext   LONGTEXT     NOT NULL,
  encryption_nonce   VARCHAR(64)  NOT NULL,
  encryption_version VARCHAR(30)  NOT NULL,
  study_program      VARCHAR(100) NOT NULL DEFAULT 'Informatika',
  entry_year         SMALLINT     NOT NULL,
  status             ENUM('active','inactive') NOT NULL DEFAULT 'active',
  created_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_members_code (member_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
