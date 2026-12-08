CREATE DATABASE contact;
USE contact;
SHOW TABLES;

CREATE TABLE tenants (
    tenant_id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    address VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
DESCRIBE tenants;
SELECT * FROM tenants;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('Admin', 'Member', 'Viewer') DEFAULT 'Member',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);
DESCRIBE users;

CREATE TABLE contacts (
    contact_id INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id INT NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(15),
    company VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);
DESCRIBE contacts;

CREATE TABLE tags (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id INT NOT NULL,
    tag_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);
DESCRIBE tags;

CREATE TABLE contact_tags (
    contact_tag_id INT AUTO_INCREMENT PRIMARY KEY,
    contact_id INT NOT NULL,
    tag_id INT NOT NULL,
    FOREIGN KEY (contact_id) REFERENCES contacts(contact_id),
    FOREIGN KEY (tag_id) REFERENCES tags(tag_id)
);
DESCRIBE contact_tags;

CREATE TABLE custom_fields (
    field_id INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id INT NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    field_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);
DESCRIBE custom_fields;

CREATE TABLE audit_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    contact_id INT NOT NULL,
    user_id INT NOT NULL,
    action VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (contact_id) REFERENCES contacts(contact_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
DESCRIBE audit_logs;
SHOW TABLES;

USE contact;
SHOW TABLES;

INSERT INTO tenants (company_name, email, phone, address)
VALUES ('ABC Technologies', 'abc@gmail.com', '9876543210', 'Pune');
SELECT * FROM tenants;
INSERT INTO users
(tenant_id, user_name, email, password, role)
VALUES
(1, 'Shruti', 'shruti@gmail.com', 'test123', 'Admin');
SELECT * FROM users;
SELECT * FROM users;

USE contact;
DESCRIBE users;
SHOW TABLES;

DESCRIBE users;
DESCRIBE contacts;
DESCRIBE companies;
DESCRIBE users;