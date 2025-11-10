
-- 创建数据库
CREATE DATABASE IF NOT EXISTS contacts_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE contacts_db;

-- 创建表
CREATE TABLE IF NOT EXISTS t_contact (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    phone_number VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100),
    address VARCHAR(255),
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 
INSERT IGNORE INTO t_contact (name, phone_number, email, address) 
VALUES ('ABC', '15808138210', 'ABC@email.com', '北京市');

SELECT DATABASE();

SHOW TABLES;

SELECT * FROM t_contact;