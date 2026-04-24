-- 济南景点信息总表
CREATE TABLE IF NOT EXISTS `jinan_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式',
    `description` TEXT COMMENT '景点简介（含周边美食）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='济南核心景点信息总表';

INSERT INTO `jinan_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('趵突泉', 'Baotu Quan', '济南市历下区趵突泉南路1号', '历下区', '07:00-18:00', 40.00, '天下第一泉', '泉水景区', '地铁1号线趵突泉站', '济南三大名胜之首，三股水喷涌奇观。【周边推荐美食】油旋、甜沫、把子肉、九转大肠。'),
('大明湖', 'Daming Hu', '济南市历下区大明湖路', '历下区', '全天开放', 0.00, '免费，超然楼另收费', '湖泊景区', '地铁1号线大明湖站', '泉城明珠，夏雨荷传说地，夜景超然楼绝美。【周边推荐美食】荷花酥、把子肉、甜沫。'),
('千佛山', 'Qianfo Shan', '济南市历下区经十一路18号', '历下区', '06:00-18:00', 30.00, '登山拜佛', '山岳景区', '公交K301千佛山站', '佛教名山，俯瞰济南全城。【周边推荐美食】素斋、煎饼、鲁菜小炒。'),
('芙蓉街', 'Furong Jie', '济南市历下区芙蓉街', '历下区', '全天开放', 0.00, '免费美食街', '美食街区', '地铁1号线芙蓉街站', '济南老牌小吃街，烟火气十足。【周边推荐美食】烤冷面、臭豆腐、油旋、奶茶。'),
('黑虎泉', 'Heihu Quan', '济南市历下区黑虎泉西路', '历下区', '全天开放', 0.00, '免费接泉水', '泉水景观', '公交K5路黑虎泉站', '免费观泉，市民打水胜地，气势磅礴。【周边推荐美食】甜沫、油旋、济南菜。');