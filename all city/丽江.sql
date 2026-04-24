-- 丽江景点信息总表
CREATE TABLE IF NOT EXISTS `lijiang_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址（精确到街道/门牌号）',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区（如东城区、海淀区）',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间（区分旺季/淡季/特殊闭馆）',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格（元，0表示免费）',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注（如优惠政策、预约要求）',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别（皇家宫殿/长城/园林等）',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式（地铁/公交）',
    `description` TEXT COMMENT '景点简介（详细版）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '数据创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '数据更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='丽江核心景点信息总表（含详细字段）';

INSERT INTO `lijiang_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('丽江古城', 'Lijiang Gucheng', '丽江市古城区', '古城区', '全天开放', 0.00, '需交古城维护费', '古城古镇', '丽江三义机场打车', '世界文化遗产，纳西古城，小桥流水，夜景绝美。【周边推荐美食】腊排骨、土鸡米线、鲜花饼、纳西烤肉。'),
('玉龙雪山', 'Yulong Xueshan', '丽江市玉龙县', '玉龙县', '07:00-16:00', 130.00, '索道另收费', '雪山景区', '古城拼车/旅游专线', '北半球最近赤道雪山，风景绝美，氧气瓶必备。【周边推荐美食】牦牛肉、酥油茶、青稞饼、农家菜。'),
('束河古镇', 'Shuhe Guzhen', '丽江市古城区束河街道', '古城区', '全天开放', 0.00, '比大古城安静', '古镇', '古城打车10分钟', '安静古朴的纳西古镇，人少景美。【周边推荐美食】土鸡米线、腊排骨、鲜花饼。'),
('蓝月谷', 'Lanyue Gu', '丽江市玉龙雪山景区内', '玉龙县', '07:00-16:00', 含在雪山门票', '无需单独购票', '自然景观', '玉龙雪山景区内', '湖水湛蓝如玉，雪山脚下仙境。【周边推荐美食】酥油茶、牦牛肉串。'),
('黑龙潭公园', 'Heilongtan', '丽江市古城区民主路', '古城区', '07:00-19:00', 0.00, '凭古城维护票进入', '公园', '古城步行可达', '拍摄雪山倒影最佳地点，清幽绝美。【周边推荐美食】米线、纳西特色小吃。');