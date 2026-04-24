-- 厦门景点信息总表
CREATE TABLE IF NOT EXISTS `xiamen_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='厦门核心景点信息总表（含详细字段）';

INSERT INTO `xiamen_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('鼓浪屿', 'Gulangyu', '厦门市思明区鼓浪屿', '思明区', '全天开放，船票需预约', 35.00, '船票往返，景点联票另购', '海岛景区', '轮渡中心乘船', '世界文化遗产，钢琴之岛，万国建筑博览。【周边推荐美食】沙茶面、海蛎煎、麻糍、张三疯奶茶。'),
('厦门大学', 'Xiamen Daxue', '厦门市思明区思明南路422号', '思明区', '08:00-17:00，需预约', 0.00, '刷身份证进入', '高校景区', '地铁1号线镇海路站', '中国最美大学，临海而建，凤凰花、芙蓉隧道。【周边推荐美食】沙茶面、烤鱿鱼、四果汤、土笋冻。'),
('南普陀寺', 'Nanputuo Si', '厦门市思明区思明南路515号', '思明区', '06:00-18:00', 0.00, '免费，香火另购', '古寺', '地铁1号线镇海路站', '闽南名寺，素饼超有名，风景清幽。【周边推荐美食】素饼、沙茶面、四果汤。'),
('曾厝垵', 'Zengcuoan', '厦门市思明区环岛南路', '思明区', '全天开放', 0.00, '免费美食渔村', '美食街区', '公交29路曾厝垵站', '文艺小渔村，民宿、小吃超多。【周边推荐美食】沙茶面、海蛎煎、烤鱿鱼、酸梅汤。'),
('环岛路', 'HuanDao Lu', '厦门市思明区环岛路', '思明区', '全天开放', 0.00, '免费骑行海岸线', '海滨公路', '公交29路/751路', '最美海上公路，骑行看海超治愈。【周边推荐美食】海鲜、四果汤、冰粉、烧烤。');