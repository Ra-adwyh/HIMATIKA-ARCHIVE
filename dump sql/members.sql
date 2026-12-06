-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: mysql-himatika-archive-byh.alwaysdata.net
-- Generation Time: Dec 06, 2026 at 04:21 PM
-- Server version: 11.8.9-MariaDB
-- PHP Version: 8.4.28

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `himatika-archive-byh_kdst1`
--

-- --------------------------------------------------------

--
-- Table structure for table `members`
--

CREATE TABLE `members` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `member_code` varchar(30) NOT NULL,
  `nim_ciphertext` longtext NOT NULL,
  `name_ciphertext` longtext NOT NULL,
  `email_ciphertext` longtext NOT NULL,
  `encryption_nonce` varchar(64) NOT NULL,
  `encryption_version` varchar(30) NOT NULL,
  `study_program` varchar(100) NOT NULL DEFAULT 'Informatika',
  `entry_year` smallint(6) NOT NULL,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

--
-- Dumping data for table `members`
--

INSERT INTO `members` (`id`, `member_code`, `nim_ciphertext`, `name_ciphertext`, `email_ciphertext`, `encryption_nonce`, `encryption_version`, `study_program`, `entry_year`, `status`, `created_at`, `updated_at`) VALUES
(7, 'HMA-0007', '2ea1d476c1eefa29a9dd87e1', '46c71fbffa1b5443c8f07bbf7b078817ea7b', '14bd9e15c25de0c0738c982ebf58788ec0ab08c952766209b6b1', '276b06026af73ef0db4a63dc0c0805b2', 'SXOR-HMAC256-v1', 'Informatika', 2024, 'active', '2026-12-06 15:54:03', '2026-12-06 15:54:03'),
(8, 'HMA-0008', 'a76b15822d788fcf45d88c4d', '016e1b0db787933a21ecf052a4', '598b46ea4be03cf5c8ea9bb5953e0b6f', 'aa1659f9b56cccedbbb277fb936f8b57', 'SXOR-HMAC256-v1', 'Informatika', 2025, 'active', '2026-12-06 15:59:28', '2026-12-06 15:59:28'),
(9, 'HMA-0009', '4d97b4e00f8e0ae2a018af27', '6518a7fc16f742c39cb0535564cf1b', 'd43e58a1c8cbe15e5f7f1782a713cc', '34f887dcb90514fe37d69ad4977bbf81', 'SXOR-HMAC256-v1', 'Informatika', 2024, 'active', '2026-12-06 16:01:40', '2026-12-06 16:05:43'),
(10, 'HMA-0010', '3551b9aff1f24358617c', '21686fb088f848a089ec', '01e4689a88c976a9f7ccf23b9db4028e', '0f3e75d4c6e0538f6d2808da1f287674', 'SXOR-HMAC256-v1', 'Informatika', 2023, 'active', '2026-12-06 16:03:03', '2026-12-06 16:03:03'),
(12, 'HMA-0012', '2de247820b75fc6d7c7413', '164ccb1c641407ee6ddff615', '159c0c96bbe3bf3173bf437e60a65054', 'c86ac1e88a574f66e2b00d637d59a239', 'SXOR-HMAC256-v1', 'Informatika', 2021, 'inactive', '2026-12-06 16:09:05', '2026-12-06 16:09:05');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `members`
--
ALTER TABLE `members`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_members_code` (`member_code`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `members`
--
ALTER TABLE `members`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
