-- 南京景点信息总表
CREATE TABLE IF NOT EXISTS `nanjing_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='南京核心景点信息总表（含详细字段）';

INSERT INTO `nanjing_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('中山陵', 'Zhongshan Ling', '南京市玄武区石象路7号', '玄武区', '08:30-17:00，周一闭馆', 0.00, '免费需预约', '历史纪念', '地铁2号线苜蓿园站', '孙中山先生陵墓，建筑气势恢宏，梧桐大道绝美。【周边推荐美食】鸭血粉丝汤、盐水鸭、美龄宫奶茶、金陵汤包。'),
('夫子庙-秦淮河', 'Fuzimiao Qinhuai He', '南京市秦淮区贡院街', '秦淮区', '全天开放，夜景18:00-22:00', 0.00, '游船另收费', '古街水乡', '地铁3号线夫子庙站', '金陵第一景，夜景绝美，江南贡院、乌衣巷都在此。【周边推荐美食】秦淮八绝、鸡汁汤包、赤豆元宵、桂花糖芋苗。'),
('南京博物院', 'Nanjing Bowuyuan', '南京市玄武区中山东路321号', '玄武区', '09:00-17:00，周一闭馆', 0.00, '需提前预约', '博物馆', '地铁2号线明故宫站', '中国三大博物馆之一，文物超多，历史沉浸式体验。【周边推荐美食】鸡鸣汤包、鸭血粉丝、盐水鸭。'),
('玄武湖', 'Xuanwu Hu', '南京市玄武区玄武巷1号', '玄武区', '全天开放', 0.00, '免费开放式公园', '城市湖泊', '地铁1号线玄武门站', '江南三大名湖之一，湖光山色，适合散步骑行。【周边推荐美食】湖南路小吃、鸭血粉丝、金陵汤包。'),
('鸡鸣寺', 'Jiming Si', '南京市玄武区鸡鸣寺路1号', '玄武区', '07:30-17:00', 10.00, '香火另购', '古寺', '地铁3号线鸡鸣寺站', '南京最古老寺庙，春天樱花绝美。【周边推荐美食】素面、鸡鸣汤包、糖芋苗。');