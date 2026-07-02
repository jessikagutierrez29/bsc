-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 24-06-2026 a las 01:46:33
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `bsc_platform`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `alerts`
--

CREATE TABLE `alerts` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `type` varchar(100) NOT NULL,
  `title` varchar(255) NOT NULL,
  `message` text DEFAULT NULL,
  `reference_type` varchar(100) DEFAULT NULL,
  `reference_id` bigint(20) DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `areas`
--

CREATE TABLE `areas` (
  `id` bigint(20) NOT NULL,
  `name` varchar(150) NOT NULL,
  `description` text DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT 1,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `audit_logs`
--

CREATE TABLE `audit_logs` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `entity_name` varchar(255) DEFAULT NULL,
  `entity_id` bigint(20) DEFAULT NULL,
  `action` varchar(100) DEFAULT NULL,
  `old_values` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`old_values`)),
  `new_values` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`new_values`)),
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `evidences`
--

CREATE TABLE `evidences` (
  `id` bigint(20) NOT NULL,
  `submission_id` bigint(20) NOT NULL,
  `file_name` varchar(500) DEFAULT NULL,
  `file_path` varchar(1000) DEFAULT NULL,
  `mime_type` varchar(255) DEFAULT NULL,
  `file_size` bigint(20) DEFAULT NULL,
  `uploaded_by` bigint(20) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `followup_submissions`
--

CREATE TABLE `followup_submissions` (
  `id` bigint(20) NOT NULL,
  `followup_period_id` bigint(20) NOT NULL,
  `submitted_by` bigint(20) NOT NULL,
  `version_number` int(11) NOT NULL DEFAULT 1,
  `calculated_result` decimal(18,4) DEFAULT NULL,
  `compliance_percentage` decimal(18,4) DEFAULT NULL,
  `status` enum('DRAFT','SUBMITTED','APPROVED','REJECTED') DEFAULT 'SUBMITTED',
  `comments` text DEFAULT NULL,
  `submitted_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `followup_variable_values`
--

CREATE TABLE `followup_variable_values` (
  `id` bigint(20) NOT NULL,
  `submission_id` bigint(20) NOT NULL,
  `indicator_variable_id` bigint(20) NOT NULL,
  `value_text` text DEFAULT NULL,
  `value_number` decimal(18,4) DEFAULT NULL,
  `value_date` date DEFAULT NULL,
  `value_boolean` tinyint(1) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `indicators`
--

CREATE TABLE `indicators` (
  `id` bigint(20) NOT NULL,
  `key_result_id` bigint(20) NOT NULL,
  `assigned_user_id` bigint(20) NOT NULL,
  `name` varchar(500) NOT NULL,
  `description` text DEFAULT NULL,
  `formula_expression` longtext NOT NULL,
  `target_value` decimal(18,4) DEFAULT NULL,
  `indicator_type_id` bigint(20) NOT NULL,
  `periodicity_id` bigint(20) NOT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT 1,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  `target_direction` enum('GREATER_IS_BETTER','LESS_IS_BETTER') DEFAULT 'GREATER_IS_BETTER',
  `allow_multiple_submissions` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `indicator_followup_periods`
--

CREATE TABLE `indicator_followup_periods` (
  `id` bigint(20) NOT NULL,
  `indicator_id` bigint(20) NOT NULL,
  `period_name` varchar(100) NOT NULL,
  `period_start` date NOT NULL,
  `period_end` date NOT NULL,
  `due_date` date NOT NULL,
  `status` enum('PENDING','IN_PROGRESS','COMPLETED','OVERDUE') DEFAULT 'PENDING',
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `indicator_results`
--

CREATE TABLE `indicator_results` (
  `id` bigint(20) NOT NULL,
  `indicator_id` bigint(20) NOT NULL,
  `followup_period_id` bigint(20) NOT NULL,
  `latest_submission_id` bigint(20) NOT NULL,
  `calculated_value` decimal(18,4) DEFAULT NULL,
  `compliance_percentage` decimal(18,4) DEFAULT NULL,
  `status` enum('SUCCESS','WARNING','DANGER') DEFAULT 'WARNING',
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `indicator_types`
--

CREATE TABLE `indicator_types` (
  `id` bigint(20) NOT NULL,
  `name` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `indicator_types`
--

INSERT INTO `indicator_types` (`id`, `name`) VALUES
(1, 'PERCENTAGE'),
(2, 'CURRENCY'),
(3, 'AVERAGE'),
(4, 'COUNT'),
(5, 'DAILY');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `indicator_variables`
--

CREATE TABLE `indicator_variables` (
  `id` bigint(20) NOT NULL,
  `indicator_id` bigint(20) NOT NULL,
  `code` varchar(100) NOT NULL,
  `name` varchar(255) NOT NULL,
  `description` text DEFAULT NULL,
  `variable_type_id` bigint(20) NOT NULL,
  `default_value` varchar(255) DEFAULT NULL,
  `is_required` tinyint(1) DEFAULT 1,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `key_results`
--

CREATE TABLE `key_results` (
  `id` bigint(20) NOT NULL,
  `objective_id` bigint(20) NOT NULL,
  `title` varchar(500) NOT NULL,
  `description` text DEFAULT NULL,
  `target_date` date DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `notifications`
--

CREATE TABLE `notifications` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `title` varchar(255) DEFAULT NULL,
  `message` text DEFAULT NULL,
  `read_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `objectives`
--

CREATE TABLE `objectives` (
  `id` bigint(20) NOT NULL,
  `perspective_id` bigint(20) NOT NULL,
  `title` varchar(500) NOT NULL,
  `description` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `periodicities`
--

CREATE TABLE `periodicities` (
  `id` bigint(20) NOT NULL,
  `name` varchar(100) NOT NULL,
  `days_interval` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `periodicities`
--

INSERT INTO `periodicities` (`id`, `name`, `days_interval`) VALUES
(1, 'DAILY', 1),
(2, 'WEEKLY', 7),
(3, 'MONTHLY', 30),
(4, 'BIMONTHLY', 60),
(5, 'QUARTERLY', 90),
(6, 'SEMIANNUAL', 180),
(7, 'ANNUAL', 365);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `perspectives`
--

CREATE TABLE `perspectives` (
  `id` bigint(20) NOT NULL,
  `strategic_period_id` bigint(20) NOT NULL,
  `name` varchar(255) NOT NULL,
  `description` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `resources`
--

CREATE TABLE `resources` (
  `id` bigint(20) NOT NULL,
  `key_result_id` bigint(20) NOT NULL,
  `title` varchar(255) NOT NULL,
  `description` text DEFAULT NULL,
  `status` enum('AVAILABLE','PARTIAL','MISSING') DEFAULT 'AVAILABLE',
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `resource_gaps`
--

CREATE TABLE `resource_gaps` (
  `id` bigint(20) NOT NULL,
  `resource_id` bigint(20) NOT NULL,
  `title` varchar(255) NOT NULL,
  `description` text DEFAULT NULL,
  `status` enum('OPEN','IN_PROGRESS','CLOSED') DEFAULT 'OPEN',
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `strategic_actions`
--

CREATE TABLE `strategic_actions` (
  `id` bigint(20) NOT NULL,
  `key_result_id` bigint(20) NOT NULL,
  `resource_gap_id` bigint(20) DEFAULT NULL,
  `responsible_user_id` bigint(20) NOT NULL,
  `title` varchar(255) NOT NULL,
  `description` text DEFAULT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `progress_percentage` decimal(5,2) DEFAULT 0.00,
  `status` enum('PENDING','IN_PROGRESS','COMPLETED','CANCELLED') DEFAULT 'PENDING',
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `strategic_action_updates`
--

CREATE TABLE `strategic_action_updates` (
  `id` bigint(20) NOT NULL,
  `strategic_action_id` bigint(20) NOT NULL,
  `status` enum('PENDING','IN_PROGRESS','COMPLETED','CANCELLED') DEFAULT NULL,
  `progress_percentage` decimal(5,2) DEFAULT NULL,
  `comments` text DEFAULT NULL,
  `created_by` bigint(20) NOT NULL,
  `created_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `strategic_periods`
--

CREATE TABLE `strategic_periods` (
  `id` bigint(20) NOT NULL,
  `name` varchar(100) NOT NULL,
  `year` int(11) NOT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `status` enum('DRAFT','ACTIVE','CLOSED') DEFAULT 'DRAFT',
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `users`
--

CREATE TABLE `users` (
  `id` bigint(20) NOT NULL,
  `area_id` bigint(20) DEFAULT NULL,
  `name` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('QUALITY','LEADER','MANAGEMENT') NOT NULL,
  `is_active` tinyint(1) DEFAULT 1,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `variable_types`
--

CREATE TABLE `variable_types` (
  `id` bigint(20) NOT NULL,
  `name` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `variable_types`
--

INSERT INTO `variable_types` (`id`, `name`) VALUES
(1, 'INTEGER'),
(2, 'DECIMAL'),
(3, 'MONEY'),
(4, 'TEXT'),
(5, 'DATE'),
(6, 'BOOLEAN');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `alerts`
--
ALTER TABLE `alerts`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_alert_user` (`user_id`);

--
-- Indices de la tabla `areas`
--
ALTER TABLE `areas`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `audit_logs`
--
ALTER TABLE `audit_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_audit_user` (`user_id`),
  ADD KEY `idx_audit_entity` (`entity_name`,`entity_id`);

--
-- Indices de la tabla `evidences`
--
ALTER TABLE `evidences`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_evidence_submission` (`submission_id`),
  ADD KEY `fk_evidence_user` (`uploaded_by`);

--
-- Indices de la tabla `followup_submissions`
--
ALTER TABLE `followup_submissions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_submission_user` (`submitted_by`),
  ADD KEY `idx_followup_period` (`followup_period_id`);

--
-- Indices de la tabla `followup_variable_values`
--
ALTER TABLE `followup_variable_values`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_value_submission` (`submission_id`),
  ADD KEY `fk_value_variable` (`indicator_variable_id`);

--
-- Indices de la tabla `indicators`
--
ALTER TABLE `indicators`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_indicator_type` (`indicator_type_id`),
  ADD KEY `fk_indicator_periodicity` (`periodicity_id`),
  ADD KEY `idx_indicator_user` (`assigned_user_id`),
  ADD KEY `idx_indicator_kr` (`key_result_id`);

--
-- Indices de la tabla `indicator_followup_periods`
--
ALTER TABLE `indicator_followup_periods`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_followup_period_indicator` (`indicator_id`);

--
-- Indices de la tabla `indicator_results`
--
ALTER TABLE `indicator_results`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_result_indicator` (`indicator_id`),
  ADD KEY `fk_result_period` (`followup_period_id`),
  ADD KEY `fk_result_submission` (`latest_submission_id`);

--
-- Indices de la tabla `indicator_types`
--
ALTER TABLE `indicator_types`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `indicator_variables`
--
ALTER TABLE `indicator_variables`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_variable_indicator` (`indicator_id`),
  ADD KEY `fk_variable_type` (`variable_type_id`);

--
-- Indices de la tabla `key_results`
--
ALTER TABLE `key_results`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_kr_objective` (`objective_id`);

--
-- Indices de la tabla `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_notification_user` (`user_id`);

--
-- Indices de la tabla `objectives`
--
ALTER TABLE `objectives`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_objective_perspective` (`perspective_id`);

--
-- Indices de la tabla `periodicities`
--
ALTER TABLE `periodicities`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `perspectives`
--
ALTER TABLE `perspectives`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_perspective_period` (`strategic_period_id`);

--
-- Indices de la tabla `resources`
--
ALTER TABLE `resources`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_resource_kr` (`key_result_id`);

--
-- Indices de la tabla `resource_gaps`
--
ALTER TABLE `resource_gaps`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_gap_resource` (`resource_id`);

--
-- Indices de la tabla `strategic_actions`
--
ALTER TABLE `strategic_actions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_action_kr` (`key_result_id`),
  ADD KEY `fk_action_gap` (`resource_gap_id`),
  ADD KEY `fk_action_user` (`responsible_user_id`);

--
-- Indices de la tabla `strategic_action_updates`
--
ALTER TABLE `strategic_action_updates`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_action_update` (`strategic_action_id`),
  ADD KEY `fk_action_update_user` (`created_by`);

--
-- Indices de la tabla `strategic_periods`
--
ALTER TABLE `strategic_periods`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `fk_users_area` (`area_id`);

--
-- Indices de la tabla `variable_types`
--
ALTER TABLE `variable_types`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `alerts`
--
ALTER TABLE `alerts`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `areas`
--
ALTER TABLE `areas`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `audit_logs`
--
ALTER TABLE `audit_logs`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `evidences`
--
ALTER TABLE `evidences`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `followup_submissions`
--
ALTER TABLE `followup_submissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `followup_variable_values`
--
ALTER TABLE `followup_variable_values`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `indicators`
--
ALTER TABLE `indicators`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `indicator_followup_periods`
--
ALTER TABLE `indicator_followup_periods`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `indicator_results`
--
ALTER TABLE `indicator_results`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `indicator_types`
--
ALTER TABLE `indicator_types`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `indicator_variables`
--
ALTER TABLE `indicator_variables`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `key_results`
--
ALTER TABLE `key_results`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `objectives`
--
ALTER TABLE `objectives`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `periodicities`
--
ALTER TABLE `periodicities`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `perspectives`
--
ALTER TABLE `perspectives`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `resources`
--
ALTER TABLE `resources`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `resource_gaps`
--
ALTER TABLE `resource_gaps`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `strategic_actions`
--
ALTER TABLE `strategic_actions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `strategic_action_updates`
--
ALTER TABLE `strategic_action_updates`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `strategic_periods`
--
ALTER TABLE `strategic_periods`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `users`
--
ALTER TABLE `users`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `variable_types`
--
ALTER TABLE `variable_types`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `alerts`
--
ALTER TABLE `alerts`
  ADD CONSTRAINT `fk_alert_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `audit_logs`
--
ALTER TABLE `audit_logs`
  ADD CONSTRAINT `fk_audit_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `evidences`
--
ALTER TABLE `evidences`
  ADD CONSTRAINT `fk_evidence_submission` FOREIGN KEY (`submission_id`) REFERENCES `followup_submissions` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_evidence_user` FOREIGN KEY (`uploaded_by`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `followup_submissions`
--
ALTER TABLE `followup_submissions`
  ADD CONSTRAINT `fk_submission_period` FOREIGN KEY (`followup_period_id`) REFERENCES `indicator_followup_periods` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_submission_user` FOREIGN KEY (`submitted_by`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `followup_variable_values`
--
ALTER TABLE `followup_variable_values`
  ADD CONSTRAINT `fk_value_submission` FOREIGN KEY (`submission_id`) REFERENCES `followup_submissions` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_value_variable` FOREIGN KEY (`indicator_variable_id`) REFERENCES `indicator_variables` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `indicators`
--
ALTER TABLE `indicators`
  ADD CONSTRAINT `fk_indicator_kr` FOREIGN KEY (`key_result_id`) REFERENCES `key_results` (`id`),
  ADD CONSTRAINT `fk_indicator_periodicity` FOREIGN KEY (`periodicity_id`) REFERENCES `periodicities` (`id`),
  ADD CONSTRAINT `fk_indicator_type` FOREIGN KEY (`indicator_type_id`) REFERENCES `indicator_types` (`id`),
  ADD CONSTRAINT `fk_indicator_user` FOREIGN KEY (`assigned_user_id`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `indicator_followup_periods`
--
ALTER TABLE `indicator_followup_periods`
  ADD CONSTRAINT `fk_followup_period_indicator` FOREIGN KEY (`indicator_id`) REFERENCES `indicators` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `indicator_results`
--
ALTER TABLE `indicator_results`
  ADD CONSTRAINT `fk_result_indicator` FOREIGN KEY (`indicator_id`) REFERENCES `indicators` (`id`),
  ADD CONSTRAINT `fk_result_period` FOREIGN KEY (`followup_period_id`) REFERENCES `indicator_followup_periods` (`id`),
  ADD CONSTRAINT `fk_result_submission` FOREIGN KEY (`latest_submission_id`) REFERENCES `followup_submissions` (`id`);

--
-- Filtros para la tabla `indicator_variables`
--
ALTER TABLE `indicator_variables`
  ADD CONSTRAINT `fk_variable_indicator` FOREIGN KEY (`indicator_id`) REFERENCES `indicators` (`id`),
  ADD CONSTRAINT `fk_variable_type` FOREIGN KEY (`variable_type_id`) REFERENCES `variable_types` (`id`);

--
-- Filtros para la tabla `key_results`
--
ALTER TABLE `key_results`
  ADD CONSTRAINT `fk_kr_objective` FOREIGN KEY (`objective_id`) REFERENCES `objectives` (`id`);

--
-- Filtros para la tabla `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `fk_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `objectives`
--
ALTER TABLE `objectives`
  ADD CONSTRAINT `fk_objective_perspective` FOREIGN KEY (`perspective_id`) REFERENCES `perspectives` (`id`);

--
-- Filtros para la tabla `perspectives`
--
ALTER TABLE `perspectives`
  ADD CONSTRAINT `fk_perspective_period` FOREIGN KEY (`strategic_period_id`) REFERENCES `strategic_periods` (`id`);

--
-- Filtros para la tabla `resources`
--
ALTER TABLE `resources`
  ADD CONSTRAINT `fk_resource_kr` FOREIGN KEY (`key_result_id`) REFERENCES `key_results` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `resource_gaps`
--
ALTER TABLE `resource_gaps`
  ADD CONSTRAINT `fk_gap_resource` FOREIGN KEY (`resource_id`) REFERENCES `resources` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `strategic_actions`
--
ALTER TABLE `strategic_actions`
  ADD CONSTRAINT `fk_action_gap` FOREIGN KEY (`resource_gap_id`) REFERENCES `resource_gaps` (`id`),
  ADD CONSTRAINT `fk_action_kr` FOREIGN KEY (`key_result_id`) REFERENCES `key_results` (`id`),
  ADD CONSTRAINT `fk_action_user` FOREIGN KEY (`responsible_user_id`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `strategic_action_updates`
--
ALTER TABLE `strategic_action_updates`
  ADD CONSTRAINT `fk_action_update` FOREIGN KEY (`strategic_action_id`) REFERENCES `strategic_actions` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_action_update_user` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`);

--
-- Filtros para la tabla `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `fk_users_area` FOREIGN KEY (`area_id`) REFERENCES `areas` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
