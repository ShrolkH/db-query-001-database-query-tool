-- ============================================================================
-- Database Query Tool - 测试数据库初始化脚本
-- ============================================================================
-- 使用方法:
--   psql -h localhost -U postgres -f fixtures/init-test-db.sql
-- 或者连接到 PostgreSQL 后执行:
--   \i fixtures/init-test-db.sql
-- ============================================================================

-- 创建测试数据库 (如果不存在)
-- 注意: CREATE DATABASE 不能在事务中执行，需要单独执行
-- 如果数据库已存在，请先连接到 testdb: \c testdb

-- ============================================================================
-- 创建 Schema
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS app;
CREATE SCHEMA IF NOT EXISTS audit;

-- ============================================================================
-- 用户表
-- ============================================================================

DROP TABLE IF EXISTS app.order_items CASCADE;
DROP TABLE IF EXISTS app.orders CASCADE;
DROP TABLE IF EXISTS app.products CASCADE;
DROP TABLE IF EXISTS app.users CASCADE;
DROP TABLE IF EXISTS audit.login_logs CASCADE;

CREATE TABLE app.users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    avatar_url TEXT,
    is_active BOOLEAN DEFAULT true,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE app.users IS '用户表';
COMMENT ON COLUMN app.users.id IS '用户ID';
COMMENT ON COLUMN app.users.username IS '用户名';
COMMENT ON COLUMN app.users.email IS '邮箱地址';
COMMENT ON COLUMN app.users.is_active IS '是否激活';

-- ============================================================================
-- 产品表
-- ============================================================================

CREATE TABLE app.products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    category VARCHAR(50),
    is_available BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE app.products IS '产品表';

-- ============================================================================
-- 订单表
-- ============================================================================

CREATE TABLE app.orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES app.users(id),
    order_number VARCHAR(50) NOT NULL UNIQUE,
    status VARCHAR(20) DEFAULT 'pending',
    total_amount DECIMAL(12, 2) NOT NULL,
    shipping_address TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE app.orders IS '订单表';

-- ============================================================================
-- 订单项表
-- ============================================================================

CREATE TABLE app.order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES app.orders(id),
    product_id INTEGER NOT NULL REFERENCES app.products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE app.order_items IS '订单项表';

-- ============================================================================
-- 登录日志表 (审计 Schema)
-- ============================================================================

CREATE TABLE audit.login_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES app.users(id),
    ip_address VARCHAR(45),
    user_agent TEXT,
    login_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN DEFAULT true
);

COMMENT ON TABLE audit.login_logs IS '登录日志表';

-- ============================================================================
-- 创建视图
-- ============================================================================

CREATE OR REPLACE VIEW app.active_users AS
SELECT id, username, email, full_name, created_at
FROM app.users
WHERE is_active = true;

CREATE OR REPLACE VIEW app.order_summary AS
SELECT
    o.id AS order_id,
    o.order_number,
    u.username,
    u.email,
    o.status,
    o.total_amount,
    o.created_at AS order_date,
    COUNT(oi.id) AS item_count
FROM app.orders o
JOIN app.users u ON o.user_id = u.id
LEFT JOIN app.order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.order_number, u.username, u.email, o.status, o.total_amount, o.created_at;

CREATE OR REPLACE VIEW app.product_inventory AS
SELECT
    id,
    name,
    category,
    price,
    stock_quantity,
    CASE
        WHEN stock_quantity = 0 THEN '缺货'
        WHEN stock_quantity < 10 THEN '库存不足'
        ELSE '库存充足'
    END AS stock_status
FROM app.products
WHERE is_available = true;

-- ============================================================================
-- 插入测试数据 - 用户
-- ============================================================================

INSERT INTO app.users (username, email, password_hash, full_name, is_active, is_admin) VALUES
('admin', 'admin@example.com', '$2b$12$hash1', '系统管理员', true, true),
('zhangsan', 'zhangsan@example.com', '$2b$12$hash2', '张三', true, false),
('lisi', 'lisi@example.com', '$2b$12$hash3', '李四', true, false),
('wangwu', 'wangwu@example.com', '$2b$12$hash4', '王五', true, false),
('zhaoliu', 'zhaoliu@example.com', '$2b$12$hash5', '赵六', false, false),
('sunqi', 'sunqi@example.com', '$2b$12$hash6', '孙七', true, false),
('zhouba', 'zhouba@example.com', '$2b$12$hash7', '周八', true, false),
('wujiu', 'wujiu@example.com', '$2b$12$hash8', '吴九', true, false),
('zhengshi', 'zhengshi@example.com', '$2b$12$hash9', '郑十', true, false),
('test_user', 'test@example.com', '$2b$12$hash10', '测试用户', true, false);

-- ============================================================================
-- 插入测试数据 - 产品
-- ============================================================================

INSERT INTO app.products (name, description, price, stock_quantity, category, is_available) VALUES
('iPhone 15 Pro', '苹果最新旗舰手机，A17 Pro芯片', 8999.00, 50, '手机', true),
('MacBook Pro 14', 'M3 Pro芯片，14英寸Liquid Retina XDR显示屏', 16999.00, 20, '电脑', true),
('AirPods Pro 2', '主动降噪，自适应音频', 1899.00, 100, '配件', true),
('iPad Air', 'M1芯片，10.9英寸显示屏', 4799.00, 35, '平板', true),
('Apple Watch Ultra 2', '钛金属表壳，双频GPS', 6499.00, 15, '手表', true),
('Samsung Galaxy S24 Ultra', '高通骁龙8 Gen 3，2亿像素相机', 9999.00, 30, '手机', true),
('Sony WH-1000XM5', '行业领先降噪耳机', 2999.00, 45, '配件', true),
('Nintendo Switch OLED', 'OLED屏幕，增强音效', 2599.00, 25, '游戏机', true),
('Kindle Paperwhite', '6.8英寸电子墨水屏', 1199.00, 60, '阅读器', true),
('DJI Mini 4 Pro', '4K/60fps HDR视频，全向避障', 6188.00, 10, '无人机', true),
('小米14 Ultra', '徕卡光学，骁龙8 Gen 3', 6499.00, 40, '手机', true),
('华为MatePad Pro', '麒麟9000芯片，OLED屏幕', 5499.00, 18, '平板', true),
('Bose QuietComfort Ultra', '沉浸式音频，世界级降噪', 3299.00, 22, '配件', true),
('Steam Deck OLED', 'OLED屏幕，掌上PC游戏', 4599.00, 8, '游戏机', true),
('GoPro Hero 12', '5.3K视频，HyperSmooth 6.0', 3398.00, 28, '相机', true),
('缺货产品示例', '这是一个缺货的产品', 999.00, 0, '其他', true),
('下架产品示例', '这是一个下架的产品', 199.00, 100, '其他', false);

-- ============================================================================
-- 插入测试数据 - 订单
-- ============================================================================

INSERT INTO app.orders (user_id, order_number, status, total_amount, shipping_address, notes) VALUES
(2, 'ORD-2024-0001', 'completed', 10898.00, '北京市朝阳区xxx街道', '请尽快发货'),
(2, 'ORD-2024-0002', 'shipped', 16999.00, '北京市朝阳区xxx街道', NULL),
(3, 'ORD-2024-0003', 'pending', 1899.00, '上海市浦东新区xxx路', '包装要好'),
(4, 'ORD-2024-0004', 'processing', 8999.00, '广州市天河区xxx号', NULL),
(6, 'ORD-2024-0005', 'completed', 11797.00, '深圳市南山区xxx大厦', '发票抬头：xxx公司'),
(7, 'ORD-2024-0006', 'pending', 2599.00, '杭州市西湖区xxx小区', NULL),
(8, 'ORD-2024-0007', 'cancelled', 6499.00, '成都市高新区xxx园区', '取消原因：不想要了'),
(9, 'ORD-2024-0008', 'shipped', 4799.00, '武汉市洪山区xxx街', NULL),
(10, 'ORD-2024-0009', 'completed', 5997.00, '南京市鼓楼区xxx巷', '周末送货'),
(2, 'ORD-2024-0010', 'pending', 15497.00, '北京市朝阳区xxx街道', NULL);

-- ============================================================================
-- 插入测试数据 - 订单项
-- ============================================================================

INSERT INTO app.order_items (order_id, product_id, quantity, unit_price) VALUES
-- 订单1: iPhone + AirPods
(1, 1, 1, 8999.00),
(1, 3, 1, 1899.00),
-- 订单2: MacBook Pro
(2, 2, 1, 16999.00),
-- 订单3: AirPods
(3, 3, 1, 1899.00),
-- 订单4: iPhone
(4, 1, 1, 8999.00),
-- 订单5: Samsung + Sony耳机
(5, 6, 1, 9999.00),
(5, 7, 1, 2999.00),
-- 订单6: Switch
(6, 8, 1, 2599.00),
-- 订单7: Apple Watch (已取消)
(7, 5, 1, 6499.00),
-- 订单8: iPad Air
(8, 4, 1, 4799.00),
-- 订单9: Sony耳机 + Bose耳机
(9, 7, 1, 2999.00),
(9, 13, 1, 3299.00),
-- 订单10: MacBook + AirPods
(10, 2, 1, 16999.00),
(10, 3, 1, 1899.00);

-- ============================================================================
-- 插入测试数据 - 登录日志
-- ============================================================================

INSERT INTO audit.login_logs (user_id, ip_address, user_agent, login_at, success) VALUES
(1, '192.168.1.100', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0', '2024-12-01 09:00:00', true),
(2, '192.168.1.101', 'Mozilla/5.0 (Macintosh; Intel Mac OS X) Safari/17.0', '2024-12-01 09:30:00', true),
(3, '192.168.1.102', 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) Mobile Safari', '2024-12-01 10:00:00', true),
(2, '192.168.1.101', 'Mozilla/5.0 (Macintosh; Intel Mac OS X) Safari/17.0', '2024-12-02 08:00:00', true),
(4, '10.0.0.50', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edge/120.0', '2024-12-02 14:00:00', true),
(NULL, '192.168.1.200', 'curl/8.0', '2024-12-02 15:00:00', false),
(5, '192.168.1.103', 'Mozilla/5.0 (Android 14) Chrome/120.0 Mobile', '2024-12-03 11:00:00', false),
(1, '192.168.1.100', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0', '2024-12-03 09:00:00', true),
(6, '172.16.0.10', 'Mozilla/5.0 (Linux; Android 14) Chrome/120.0', '2024-12-04 16:00:00', true),
(7, '172.16.0.11', 'Mozilla/5.0 (iPad; CPU OS 17_0) Safari/17.0', '2024-12-05 10:30:00', true);

-- ============================================================================
-- 创建索引
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_users_email ON app.users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON app.users(is_active);
CREATE INDEX IF NOT EXISTS idx_products_category ON app.products(category);
CREATE INDEX IF NOT EXISTS idx_products_is_available ON app.products(is_available);
CREATE INDEX IF NOT EXISTS idx_orders_user_id ON app.orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON app.orders(status);
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON app.order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_login_logs_user_id ON audit.login_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_login_logs_login_at ON audit.login_logs(login_at);

-- ============================================================================
-- 验证数据
-- ============================================================================

SELECT '=== 数据库初始化完成 ===' AS status;

SELECT 'app.users' AS table_name, COUNT(*) AS row_count FROM app.users
UNION ALL
SELECT 'app.products', COUNT(*) FROM app.products
UNION ALL
SELECT 'app.orders', COUNT(*) FROM app.orders
UNION ALL
SELECT 'app.order_items', COUNT(*) FROM app.order_items
UNION ALL
SELECT 'audit.login_logs', COUNT(*) FROM audit.login_logs;

SELECT '=== 视图列表 ===' AS status;
SELECT table_schema, table_name FROM information_schema.views
WHERE table_schema IN ('app', 'audit')
ORDER BY table_schema, table_name;
