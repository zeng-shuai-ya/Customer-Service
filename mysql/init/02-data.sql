USE `ecommerce_db`;

SET NAMES utf8mb4;

SET CHARSET utf8mb4;



-- 清空表数据（保留表结构）

TRUNCATE TABLE products;



INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0001',
        '无线蓝牙耳机入耳式',
        '数码影音',
        '星河',
        '黑色含充电盒',
        129.0,
        199.0,
        320,
        30,
        '上架',
        '广东深圳',
        85,
        '6900000000001',
        '2026-04-01',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0002',
        '65W氮化镓快充充电器',
        '手机配件',
        '闪速',
        '单口TypeC',
        79.9,
        119.0,
        500,
        50,
        '上架',
        '广东东莞',
        120,
        '6900000000002',
        '2026-03-28',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0003',
        'TypeC数据线1米编织款',
        '手机配件',
        '闪速',
        '白色',
        19.9,
        29.9,
        1800,
        200,
        '上架',
        '广东东莞',
        45,
        '6900000000003',
        '2026-03-28',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0004',
        '便携充电宝10000mAh',
        '手机配件',
        '星河',
        '22.5W黑色',
        89.0,
        129.0,
        620,
        60,
        '上架',
        '浙江宁波',
        230,
        '6900000000004',
        '2026-04-03',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0005',
        '智能体脂秤蓝牙款',
        '家用电器',
        '悠家',
        '白色',
        59.0,
        99.0,
        410,
        40,
        '上架',
        '江苏苏州',
        1250,
        '6900000000005',
        '2026-04-02',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0006',
        '玻璃保鲜盒三件套',
        '家居日用',
        '悠家',
        '400ml700ml1000ml',
        49.9,
        79.9,
        860,
        80,
        '上架',
        '安徽合肥',
        1650,
        '6900000000006',
        '2026-04-04',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0007',
        '不锈钢保温杯500ml',
        '家居日用',
        '暖途',
        '316黑色',
        69.0,
        109.0,
        520,
        50,
        '上架',
        '浙江永康',
        420,
        '6900000000007',
        '2026-04-05',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0008',
        '厨房一次性洗碗布60片',
        '家居清洁',
        '洁净方',
        '加厚款',
        12.9,
        19.9,
        2400,
        300,
        '上架',
        '山东青岛',
        180,
        '6900000000008',
        '2026-04-06',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0009',
        '洗衣凝珠52颗清新香',
        '家居清洁',
        '洁净方',
        '袋装',
        29.9,
        49.9,
        980,
        100,
        '上架',
        '湖北武汉',
        520,
        '6900000000009',
        '2026-04-07',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0010',
        '抽纸4层24包原生木浆',
        '家居清洁',
        '纸语',
        '整箱',
        39.9,
        59.9,
        1300,
        120,
        '上架',
        '四川成都',
        3200,
        '6900000000010',
        '2026-04-08',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0011',
        '氨基酸洁面乳120g',
        '美妆个护',
        '伊人',
        '温和清洁',
        39.0,
        69.0,
        740,
        70,
        '上架',
        '广东广州',
        160,
        '6900000000011',
        '2026-04-02',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0012',
        '玻尿酸补水面膜10片',
        '美妆个护',
        '伊人',
        '保湿修护',
        49.0,
        89.0,
        690,
        60,
        '上架',
        '广东广州',
        350,
        '6900000000012',
        '2026-04-02',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0013',
        '防晒霜SPF50+50ml',
        '美妆个护',
        '伊人',
        '清爽型',
        79.0,
        129.0,
        420,
        40,
        '上架',
        '上海',
        90,
        '6900000000013',
        '2026-04-09',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0014',
        '声波电动牙刷含2刷头',
        '美妆个护',
        '清风口腔',
        '白色',
        99.0,
        159.0,
        360,
        35,
        '上架',
        '广东珠海',
        260,
        '6900000000014',
        '2026-04-01',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0015',
        '牙线棒200支独立装',
        '美妆个护',
        '清风口腔',
        '薄荷味',
        16.9,
        26.9,
        2100,
        200,
        '上架',
        '福建厦门',
        220,
        '6900000000015',
        '2026-04-01',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0016',
        '纯棉短袖T恤中性款黑色L',
        '服饰内衣',
        '简衣',
        '黑色L',
        49.0,
        79.0,
        260,
        25,
        '上架',
        '浙江杭州',
        220,
        '6900000000016',
        '2026-04-10',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0017',
        '速干运动短裤男款深灰2XL',
        '运动户外',
        '跃动',
        '深灰2XL',
        69.0,
        109.0,
        180,
        20,
        '上架',
        '福建泉州',
        180,
        '6900000000017',
        '2026-04-11',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0018',
        '瑜伽垫6mm防滑紫色',
        '运动户外',
        '跃动',
        '紫色',
        59.9,
        99.0,
        340,
        30,
        '上架',
        '江苏南通',
        1200,
        '6900000000018',
        '2026-04-12',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0019',
        '跑步鞋男款黑白42码',
        '运动户外',
        '跃动',
        '42码',
        199.0,
        299.0,
        95,
        10,
        '上架',
        '福建泉州',
        980,
        '6900000000019',
        '2026-04-12',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0020',
        '折叠雨伞十骨加固深蓝',
        '出行用品',
        '行者',
        '深蓝',
        39.9,
        69.9,
        520,
        50,
        '上架',
        '浙江绍兴',
        380,
        '6900000000020',
        '2026-04-03',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0021',
        '车载手机支架出风口款',
        '出行用品',
        '行者',
        '黑色',
        25.9,
        39.9,
        780,
        80,
        '上架',
        '广东深圳',
        140,
        '6900000000021',
        '2026-04-03',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0022',
        '婴儿湿巾80抽3包无香',
        '母婴用品',
        '小芽',
        '无香型',
        29.9,
        45.9,
        1100,
        100,
        '上架',
        '湖北襄阳',
        1100,
        '6900000000022',
        '2026-04-13',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0023',
        '婴儿纸尿裤M码52片',
        '母婴用品',
        '小芽',
        '透气干爽',
        119.0,
        169.0,
        260,
        25,
        '上架',
        '浙江嘉兴',
        1800,
        '6900000000023',
        '2026-04-13',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0024',
        '儿童保温杯吸管款420ml粉',
        '母婴用品',
        '小芽',
        '粉色',
        79.0,
        119.0,
        230,
        20,
        '上架',
        '浙江永康',
        360,
        '6900000000024',
        '2026-04-14',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0025',
        '东北大米5kg当季新米',
        '食品生鲜',
        '谷仓',
        '5kg',
        69.9,
        89.9,
        420,
        40,
        '上架',
        '辽宁沈阳',
        5200,
        '6900000000025',
        '2026-04-15',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0026',
        '即食燕麦片1000g原味',
        '食品生鲜',
        '谷仓',
        '1kg',
        29.9,
        39.9,
        650,
        60,
        '上架',
        '河北石家庄',
        1050,
        '6900000000026',
        '2026-04-15',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0027',
        '冻干咖啡50杯份中度烘焙',
        '食品生鲜',
        '晨焙',
        '瓶装',
        59.0,
        79.0,
        380,
        35,
        '上架',
        '上海',
        320,
        '6900000000027',
        '2026-04-16',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0028',
        '速溶奶茶粉20条原味',
        '食品生鲜',
        '晨焙',
        '20条',
        39.0,
        59.0,
        540,
        50,
        '上架',
        '江苏无锡',
        520,
        '6900000000028',
        '2026-04-16',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0029',
        'A4复印纸70g500张5包',
        '办公用品',
        '文匠',
        '整箱',
        99.0,
        129.0,
        210,
        20,
        '上架',
        '河南郑州',
        12500,
        '6900000000029',
        '2026-04-17',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0030',
        '中性笔0.5mm12支黑色',
        '办公用品',
        '文匠',
        '12支',
        15.9,
        25.9,
        1600,
        150,
        '上架',
        '浙江温州',
        160,
        '6900000000030',
        '2026-04-17',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0031',
        '无线鼠标静音办公款',
        '电脑办公',
        '云鼠',
        '黑色',
        39.9,
        59.9,
        900,
        80,
        '上架',
        '广东深圳',
        95,
        '6900000000031',
        '2026-04-18',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0032',
        '机械键盘87键青轴',
        '电脑办公',
        '云鼠',
        '白灰',
        199.0,
        299.0,
        140,
        15,
        '上架',
        '广东深圳',
        950,
        '6900000000032',
        '2026-04-18',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0033',
        '电脑支架铝合金可调节',
        '电脑办公',
        '稳客邦',
        '银色',
        69.0,
        99.0,
        380,
        40,
        '上架',
        '江苏苏州',
        680,
        '6900000000033',
        '2026-04-18',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0034',
        'USB分线器四口USB3.0',
        '电脑办公',
        '稳客邦',
        '深空灰',
        39.0,
        59.0,
        620,
        60,
        '上架',
        '广东东莞',
        70,
        '6900000000034',
        '2026-04-18',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0035',
        '高清摄像头1080P带麦',
        '电脑办公',
        '视界',
        '黑色',
        89.0,
        129.0,
        260,
        25,
        '上架',
        '广东深圳',
        140,
        '6900000000035',
        '2026-04-18',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0036',
        '颈椎按摩仪便携热敷',
        '家用电器',
        '舒颈',
        '灰色',
        159.0,
        229.0,
        170,
        20,
        '上架',
        '福建厦门',
        520,
        '6900000000036',
        '2026-04-19',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0037',
        '电吹风大风力负离子',
        '家用电器',
        '风语',
        '白色',
        129.0,
        199.0,
        240,
        25,
        '上架',
        '广东中山',
        680,
        '6900000000037',
        '2026-04-19',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0038',
        '迷你电饭煲1.2L',
        '家用电器',
        '悠家',
        '白色',
        169.0,
        239.0,
        150,
        15,
        '上架',
        '浙江宁波',
        2200,
        '6900000000038',
        '2026-04-19',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0039',
        '电热水壶1.7L食品级',
        '家用电器',
        '悠家',
        '黑色',
        89.0,
        129.0,
        310,
        30,
        '上架',
        '江苏苏州',
        980,
        '6900000000039',
        '2026-04-19',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0040',
        '手持挂烫机便携款',
        '家用电器',
        '衣管家',
        '白色',
        139.0,
        199.0,
        200,
        20,
        '上架',
        '浙江杭州',
        760,
        '6900000000040',
        '2026-04-19',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0041',
        '羽绒枕芯一对装',
        '家居日用',
        '暖途',
        '48x74cm',
        99.0,
        149.0,
        320,
        30,
        '上架',
        '江苏南通',
        1800,
        '6900000000041',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0042',
        '夏凉被可水洗200x230',
        '家居日用',
        '暖途',
        '灰色',
        139.0,
        199.0,
        180,
        20,
        '上架',
        '江苏南通',
        2100,
        '6900000000042',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0043',
        '香薰蜡烛木质香200g',
        '家居日用',
        '森语',
        '琥珀瓶',
        39.9,
        59.9,
        420,
        40,
        '上架',
        '上海',
        420,
        '6900000000043',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0044',
        '壁挂无痕置物架两只装',
        '家居日用',
        '悠家',
        '透明',
        19.9,
        29.9,
        1500,
        150,
        '上架',
        '安徽合肥',
        260,
        '6900000000044',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0045',
        '一次性手套加厚100只',
        '家居清洁',
        '洁净方',
        '中号',
        15.9,
        25.9,
        2000,
        200,
        '上架',
        '山东青岛',
        380,
        '6900000000045',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0046',
        '地板清洁剂柠檬香2L',
        '家居清洁',
        '洁净方',
        '2L',
        22.9,
        32.9,
        860,
        80,
        '上架',
        '湖北武汉',
        2200,
        '6900000000046',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0047',
        '马桶清洁泡腾片30颗',
        '家居清洁',
        '洁净方',
        '盒装',
        19.9,
        29.9,
        1200,
        120,
        '上架',
        '湖北武汉',
        300,
        '6900000000047',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0048',
        '可重复使用粘毛器',
        '家居清洁',
        '纸语',
        '蓝色',
        9.9,
        15.9,
        2600,
        300,
        '上架',
        '浙江绍兴',
        120,
        '6900000000048',
        '2026-04-20',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0049',
        '洗发水控油去屑500ml',
        '美妆个护',
        '伊人',
        '清爽型',
        49.0,
        79.0,
        520,
        50,
        '上架',
        '广东广州',
        560,
        '6900000000049',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0050',
        '护发素柔顺修护500ml',
        '美妆个护',
        '伊人',
        '修护型',
        49.0,
        79.0,
        510,
        50,
        '上架',
        '广东广州',
        560,
        '6900000000050',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0051',
        '沐浴露清新香700ml',
        '美妆个护',
        '伊人',
        '家庭装',
        39.0,
        59.0,
        680,
        70,
        '上架',
        '广东广州',
        780,
        '6900000000051',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0052',
        '润唇膏无香保湿',
        '美妆个护',
        '伊人',
        '4g',
        19.9,
        29.9,
        1500,
        150,
        '上架',
        '上海',
        20,
        '6900000000052',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0053',
        '男士棉袜五双装',
        '服饰内衣',
        '简衣',
        '均码混色',
        29.9,
        49.9,
        900,
        90,
        '上架',
        '浙江杭州',
        260,
        '6900000000053',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0054',
        '女士打底裤黑色M码',
        '服饰内衣',
        '简衣',
        '黑色M',
        49.0,
        79.0,
        420,
        40,
        '上架',
        '浙江杭州',
        210,
        '6900000000054',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0055',
        '男士休闲衬衫浅蓝XL',
        '服饰内衣',
        '简衣',
        '浅蓝XL',
        99.0,
        159.0,
        160,
        18,
        '上架',
        '江苏苏州',
        320,
        '6900000000055',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0056',
        '女士连帽卫衣米白S',
        '服饰内衣',
        '简衣',
        '米白S',
        129.0,
        199.0,
        140,
        15,
        '上架',
        '江苏苏州',
        520,
        '6900000000056',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0057',
        '户外速干长袖防晒',
        '运动户外',
        '跃动',
        '浅灰L',
        79.0,
        119.0,
        260,
        25,
        '上架',
        '福建泉州',
        200,
        '6900000000057',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0058',
        '登山背包30L轻量款',
        '运动户外',
        '跃动',
        '黑色30L',
        159.0,
        229.0,
        120,
        12,
        '上架',
        '福建泉州',
        880,
        '6900000000058',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0059',
        '运动水壶1000ml',
        '运动户外',
        '跃动',
        '透明',
        29.9,
        49.9,
        700,
        70,
        '上架',
        '浙江宁波',
        160,
        '6900000000059',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0060',
        '跳绳计数轴承款',
        '运动户外',
        '跃动',
        '黑色',
        19.9,
        29.9,
        980,
        100,
        '上架',
        '江苏南通',
        180,
        '6900000000060',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0061',
        '车载应急启动电源',
        '出行用品',
        '行者',
        '12000mAh',
        299.0,
        399.0,
        90,
        10,
        '上架',
        '广东深圳',
        980,
        '6900000000061',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0062',
        '汽车玻璃水0度2L',
        '出行用品',
        '行者',
        '2L',
        12.9,
        19.9,
        1300,
        150,
        '上架',
        '山东青岛',
        2200,
        '6900000000062',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0063',
        '行车记录仪前后双录',
        '出行用品',
        '视界',
        '64G套装',
        299.0,
        399.0,
        110,
        12,
        '上架',
        '广东深圳',
        420,
        '6900000000063',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0064',
        '旅行收纳袋七件套',
        '出行用品',
        '行者',
        '灰色',
        49.9,
        79.9,
        480,
        50,
        '上架',
        '浙江绍兴',
        320,
        '6900000000064',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0065',
        '婴儿奶瓶PPSU240ml',
        '母婴用品',
        '小芽',
        '宽口',
        69.0,
        99.0,
        360,
        35,
        '上架',
        '浙江嘉兴',
        210,
        '6900000000065',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0066',
        '婴儿辅食碗勺套装',
        '母婴用品',
        '小芽',
        '硅胶绿色',
        39.9,
        59.9,
        520,
        50,
        '上架',
        '浙江嘉兴',
        260,
        '6900000000066',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0067',
        '儿童牙膏草莓味50g',
        '母婴用品',
        '小芽',
        '低氟',
        19.9,
        29.9,
        900,
        90,
        '上架',
        '福建厦门',
        80,
        '6900000000067',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0068',
        '产后收腹带透气款',
        '母婴用品',
        '小芽',
        '均码',
        79.0,
        119.0,
        260,
        25,
        '上架',
        '湖北襄阳',
        320,
        '6900000000068',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0069',
        '混合坚果每日装30包',
        '食品生鲜',
        '谷仓',
        '750g',
        79.0,
        109.0,
        420,
        40,
        '上架',
        '河北石家庄',
        820,
        '6900000000069',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0070',
        '西梅干500g',
        '食品生鲜',
        '谷仓',
        '500g',
        29.9,
        39.9,
        680,
        60,
        '上架',
        '新疆乌鲁木齐',
        520,
        '6900000000070',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0071',
        '红茶袋泡茶100包',
        '食品生鲜',
        '晨焙',
        '100包',
        39.0,
        59.0,
        520,
        50,
        '上架',
        '福建厦门',
        260,
        '6900000000071',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0072',
        '黑巧克力72%100g三块',
        '食品生鲜',
        '晨焙',
        '300g',
        49.0,
        69.0,
        360,
        35,
        '上架',
        '上海',
        340,
        '6900000000072',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0073',
        '文件夹A4透明20个',
        '办公用品',
        '文匠',
        '20个装',
        12.9,
        19.9,
        2400,
        250,
        '上架',
        '浙江温州',
        520,
        '6900000000073',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0074',
        '桌面收纳盒三格',
        '办公用品',
        '文匠',
        '黑色',
        19.9,
        29.9,
        860,
        80,
        '上架',
        '河南郑州',
        380,
        '6900000000074',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0075',
        '笔记本A5硬壳200页',
        '办公用品',
        '文匠',
        '深蓝',
        15.9,
        25.9,
        1200,
        120,
        '上架',
        '河南郑州',
        320,
        '6900000000075',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0076',
        '不干胶标签纸50张',
        '办公用品',
        '文匠',
        'A4',
        19.9,
        29.9,
        900,
        90,
        '上架',
        '浙江温州',
        260,
        '6900000000076',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0077',
        '猫砂豆腐砂2.5kg',
        '宠物用品',
        '喵星',
        '原味',
        29.9,
        39.9,
        520,
        50,
        '上架',
        '山东青岛',
        2600,
        '6900000000077',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0078',
        '猫粮成猫鸡肉味1.5kg',
        '宠物用品',
        '喵星',
        '1.5kg',
        59.0,
        79.0,
        380,
        35,
        '上架',
        '河南郑州',
        1550,
        '6900000000078',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0079',
        '狗粮全价牛肉味2kg',
        '宠物用品',
        '汪汪',
        '2kg',
        79.0,
        99.0,
        260,
        25,
        '上架',
        '河北石家庄',
        2050,
        '6900000000079',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0080',
        '宠物拾便袋15卷',
        '宠物用品',
        '汪汪',
        '加厚',
        12.9,
        19.9,
        1800,
        180,
        '上架',
        '浙江绍兴',
        220,
        '6900000000080',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0081',
        '儿童绘本启蒙故事10册',
        '图书文娱',
        '童读',
        '彩绘',
        49.0,
        69.0,
        240,
        25,
        '上架',
        '北京',
        1200,
        '6900000000081',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0082',
        '成人益智拼图1000片',
        '图书文娱',
        '趣玩',
        '风景款',
        39.9,
        59.9,
        360,
        35,
        '上架',
        '上海',
        860,
        '6900000000082',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0083',
        '无线K歌麦克风',
        '数码影音',
        '视界',
        '玫瑰金',
        169.0,
        239.0,
        180,
        18,
        '上架',
        '广东深圳',
        420,
        '6900000000083',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0084',
        '蓝牙音箱便携防水',
        '数码影音',
        '视界',
        '黑色',
        99.0,
        149.0,
        260,
        25,
        '上架',
        '广东深圳',
        520,
        '6900000000084',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0085',
        '手机钢化膜两片装',
        '手机配件',
        '闪速',
        '适配6.1寸',
        12.9,
        19.9,
        3200,
        300,
        '上架',
        '广东东莞',
        80,
        '6900000000085',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0086',
        '手机壳液态硅胶',
        '手机配件',
        '闪速',
        '黑色',
        19.9,
        29.9,
        1600,
        160,
        '上架',
        '广东东莞',
        60,
        '6900000000086',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0087',
        '电蚊拍可充电',
        '家用电器',
        '风语',
        '白色',
        39.9,
        59.9,
        520,
        50,
        '上架',
        '广东中山',
        360,
        '6900000000087',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0088',
        '台灯护眼三档调光',
        '家用电器',
        '悠家',
        '白色',
        79.0,
        109.0,
        340,
        30,
        '上架',
        '江苏苏州',
        680,
        '6900000000088',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0089',
        '菜板小麦秸秆双面',
        '厨房用品',
        '悠家',
        '中号',
        19.9,
        29.9,
        860,
        80,
        '上架',
        '安徽合肥',
        520,
        '6900000000089',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0090',
        '厨师刀不锈钢',
        '厨房用品',
        '悠家',
        '8寸',
        39.9,
        59.9,
        420,
        40,
        '上架',
        '安徽合肥',
        260,
        '6900000000090',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0091',
        '炒锅不粘锅32cm',
        '厨房用品',
        '暖途',
        '32cm',
        129.0,
        199.0,
        180,
        18,
        '上架',
        '浙江永康',
        1850,
        '6900000000091',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0092',
        '一次性保鲜膜30cm200m',
        '厨房用品',
        '纸语',
        '200m',
        19.9,
        29.9,
        1200,
        120,
        '上架',
        '四川成都',
        420,
        '6900000000092',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0093',
        '空气炸锅4.5L',
        '家用电器',
        '悠家',
        '黑色',
        299.0,
        399.0,
        90,
        10,
        '上架',
        '浙江宁波',
        5200,
        '6900000000093',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0094',
        '电动剃须刀三刀头',
        '美妆个护',
        '清风口腔',
        '黑色',
        129.0,
        189.0,
        210,
        20,
        '上架',
        '广东珠海',
        360,
        '6900000000094',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0095',
        '护手霜滋润型75ml',
        '美妆个护',
        '伊人',
        '无香',
        19.9,
        29.9,
        1200,
        120,
        '上架',
        '上海',
        95,
        '6900000000095',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0096',
        '男士皮带自动扣',
        '服饰内衣',
        '简衣',
        '黑色',
        59.0,
        89.0,
        260,
        25,
        '上架',
        '浙江杭州',
        220,
        '6900000000096',
        '2026-04-21',
        15
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0097',
        '女士遮阳帽可折叠',
        '出行用品',
        '行者',
        '米色',
        29.9,
        49.9,
        420,
        40,
        '上架',
        '浙江绍兴',
        120,
        '6900000000097',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0098',
        '一次性口罩50只',
        '家居清洁',
        '洁净方',
        '三层防护',
        19.9,
        29.9,
        2600,
        260,
        '上架',
        '湖北武汉',
        260,
        '6900000000098',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0099',
        '即食紫菜汤12包',
        '食品生鲜',
        '谷仓',
        '12包',
        19.9,
        29.9,
        720,
        70,
        '上架',
        '福建厦门',
        260,
        '6900000000099',
        '2026-04-21',
        7
    );

INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        'SPU0100',
        '儿童积木拼装300颗粒',
        '图书文娱',
        '趣玩',
        '基础套装',
        59.0,
        89.0,
        240,
        25,
        '上架',
        '北京',
        850,
        '6900000000100',
        '2026-04-21',
        7
    );