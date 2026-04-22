USE `ecommerce_db`;
SET NAMES utf8mb4;
SET CHARSET utf8mb4;

INSERT INTO orders (
    order_id, user_id, order_status, payment_amount, shipping_company, shipping_no,
    shipping_location, shipping_address, created_at, paid_at, delivered_at
) VALUES
(
    'ORD202604220001', 'U10001', 'DELIVERED', 129.00, '顺丰速运', 'SF1234567890',
    '上海市', '上海市浦东新区张江路100号', '2026-04-18 10:20:00', '2026-04-18 10:25:00', '2026-04-20 14:30:00'
),
(
    'ORD202604220002', 'U10001', 'SHIPPED', 89.00, '中通快递', 'ZT0987654321',
    '杭州市', '浙江省杭州市西湖区文三路88号', '2026-04-21 09:15:00', '2026-04-21 09:18:00', NULL
),
(
    'ORD202604220003', 'U20001', 'PAID', 59.90, NULL, NULL,
    NULL, '广东省深圳市南山区科技园1号', '2026-04-22 08:10:00', '2026-04-22 08:11:00', NULL
)
ON DUPLICATE KEY UPDATE
    order_status=VALUES(order_status),
    payment_amount=VALUES(payment_amount),
    shipping_company=VALUES(shipping_company),
    shipping_no=VALUES(shipping_no),
    shipping_location=VALUES(shipping_location),
    shipping_address=VALUES(shipping_address),
    paid_at=VALUES(paid_at),
    delivered_at=VALUES(delivered_at);
