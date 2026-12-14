-- v2.1：用户表（JWT 认证）
-- 前置：库 knowflow 已建
-- 用法：mysql -u knowflow -p knowflow < sql/04_users.sql

CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL COMMENT '登录名，唯一',
  password_hash VARCHAR(200) NOT NULL COMMENT 'pbkdf2_sha256 摘要，绝不存明文',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
