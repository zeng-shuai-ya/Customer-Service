USE `ecommerce_db`;

CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL UNIQUE,
    user_id VARCHAR(32) NOT NULL,
    order_status VARCHAR(20) NOT NULL DEFAULT 'CREATED',
    payment_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
    shipping_company VARCHAR(64),
    shipping_no VARCHAR(64),
    shipping_location VARCHAR(100),
    shipping_address VARCHAR(255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    paid_at DATETIME NULL,
    delivered_at DATETIME NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_order_status (order_status),
    INDEX idx_updated_at (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS refund_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_no VARCHAR(32) NOT NULL UNIQUE,
    order_id VARCHAR(32) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    refund_reason VARCHAR(500),
    refund_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_refund_order_id (order_id),
    INDEX idx_refund_user_id (user_id),
    INDEX idx_refund_status (refund_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS handoff_tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_no VARCHAR(32) NOT NULL UNIQUE,
    user_id VARCHAR(32) NOT NULL,
    thread_id VARCHAR(64) NOT NULL,
    handoff_reason VARCHAR(255),
    conversation_summary TEXT,
    ticket_status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_handoff_user_id (user_id),
    INDEX idx_handoff_thread_id (thread_id),
    INDEX idx_handoff_status (ticket_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS conversation_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    thread_id VARCHAR(64) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    turn_no INT NOT NULL,
    user_message TEXT NOT NULL,
    assistant_message TEXT NOT NULL,
    intent VARCHAR(32) NOT NULL,
    action VARCHAR(32) NOT NULL,
    action_status VARCHAR(32) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conv_thread_turn (thread_id, turn_no),
    INDEX idx_conv_user_time (user_id, created_at),
    INDEX idx_conv_intent (intent)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS coupon_grants (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    coupon_no VARCHAR(32) NOT NULL UNIQUE,
    user_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NULL,
    scene VARCHAR(32) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    threshold_amount DECIMAL(10,2) NOT NULL,
    valid_days INT NOT NULL DEFAULT 7,
    coupon_status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    note VARCHAR(255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,
    INDEX idx_coupon_user_scene (user_id, scene),
    INDEX idx_coupon_order (order_id),
    INDEX idx_coupon_status_expire (coupon_status, expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS user_memory (
    user_id VARCHAR(32) PRIMARY KEY,
    preference_json TEXT,
    risk_level VARCHAR(20) NOT NULL DEFAULT 'LOW',
    total_refund_requests INT NOT NULL DEFAULT 0,
    total_handoffs INT NOT NULL DEFAULT 0,
    total_coupon_grants INT NOT NULL DEFAULT 0,
    last_intent VARCHAR(32),
    last_action VARCHAR(32),
    last_action_status VARCHAR(32),
    last_seen_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS risk_events (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(32) NOT NULL,
    event_type VARCHAR(32) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    risk_score INT NOT NULL DEFAULT 0,
    details VARCHAR(500),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_risk_user_time (user_id, created_at),
    INDEX idx_risk_severity_time (severity, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sla_reminders (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    reminder_no VARCHAR(32) NOT NULL UNIQUE,
    object_type VARCHAR(32) NOT NULL,
    object_id VARCHAR(32) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    reminder_level VARCHAR(20) NOT NULL DEFAULT 'NORMAL',
    reminder_status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    message VARCHAR(500) NOT NULL,
    remind_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sla_user_status (user_id, reminder_status),
    INDEX idx_sla_object_status (object_type, object_id, reminder_status),
    INDEX idx_sla_remind_at (remind_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS retention_experiments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    exp_name VARCHAR(64) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    variant VARCHAR(8) NOT NULL,
    exposed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_exp_user (exp_name, user_id),
    INDEX idx_exp_variant_time (exp_name, variant, exposed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS admin_users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL,
    display_name VARCHAR(64) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'admin',
    is_active TINYINT NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS admin_audit_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    admin_username VARCHAR(64) NOT NULL,
    action_type VARCHAR(64) NOT NULL,
    target_type VARCHAR(32) NOT NULL,
    target_id VARCHAR(64) NOT NULL,
    detail VARCHAR(500),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_admin_audit_time (admin_username, created_at),
    INDEX idx_admin_target (target_type, target_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
