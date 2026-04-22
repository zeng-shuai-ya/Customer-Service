-- 使用数据库
USE `ecommerce_db`;

-- 删除旧表（如果存在）
DROP TABLE IF EXISTS products;

-- 创建商品表（使用英文表名）
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    product_id VARCHAR(20) NOT NULL UNIQUE COMMENT 'SPU编号',
    product_name VARCHAR(200) NOT NULL COMMENT '商品名称',
    category VARCHAR(50) COMMENT '类目',
    brand VARCHAR(50) COMMENT '品牌',
    specification VARCHAR(200) COMMENT '规格参数',
    price DECIMAL(10,2) COMMENT '售价（元）',
    market_price DECIMAL(10,2) COMMENT '市场价（元）',
    stock INT DEFAULT 0 COMMENT '库存数量',
    safety_stock INT DEFAULT 0 COMMENT '安全库存阈值',
    status VARCHAR(20) DEFAULT '上架' COMMENT '商品状态',
    shipping_location VARCHAR(100) COMMENT '发货地',
    weight INT COMMENT '重量（克）',
    barcode VARCHAR(50) COMMENT '条形码',
    listing_date DATE COMMENT '上架日期',
    return_days INT DEFAULT 7 COMMENT '退换货期限（天）',

    -- 索引优化
    INDEX idx_category (category),
    INDEX idx_brand (brand),
    INDEX idx_status (status),
    INDEX idx_listing_date (listing_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品信息表';

-- 创建统计视图
CREATE OR REPLACE VIEW product_stats AS
SELECT
    category,
    COUNT(*) as product_count,
    MIN(price) as min_price,
    MAX(price) as max_price,
    AVG(price) as avg_price,
    SUM(stock) as total_stock
FROM products
WHERE status = '上架'
GROUP BY category;

-- 创建库存告警视图
CREATE OR REPLACE VIEW stock_alerts AS
SELECT
    product_id,
    product_name,
    stock,
    safety_stock,
    CASE
        WHEN stock <= safety_stock THEN '低于安全库存'
        WHEN stock <= safety_stock * 1.5 THEN '接近安全库存'
        ELSE '充足'
    END as stock_status
FROM products
WHERE status = '上架';